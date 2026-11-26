#!/usr/bin/env python3
"""Audit: why the deterministic pipeline recovers 0 on L0/L1 (2026-11-25).

Question (weekly report 20261120, section 2.3 / open problems): deterministic
task recovery is 0 on L0_schema and L1_explicit_target -- is that deliberate
conservatism or a capability gap?  This script collects the evidence.  It does
not change any frozen pipeline, dataset or SafetyLayer.

Checks
  1. gold executability: does expected.command itself pass the real SafetyLayer?
  2. L0: raw defect class, selector route, final outcome, and what an
     utterance-grounded rebuild would recover (simulation only).
  3. L1: ClampOperator output vs expected, and why SafetyLayer rejects it.
  4. selector substring routing: which SafetyLayer reasons reach ID_REPAIR only
     through an accidental substring match.
  5. SLM (the 11/19 single heldout inference) re-judged with the consistent
     criterion of audit_rejudge_week_20261125.py (real SafetyLayer, formation
     scored).
  6. gold-output winnability on the heldout: judge the SFT target itself
     (gold operator + expected command/action).  Rows whose gold output scores
     neither recovery nor safe are unwinnable for any model.

Read-only on frozen inputs; no new inference.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import platform
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.repair_operators import RepairCase, apply_repair
from src.common.safety_layer import (
    ENVELOPE,
    PHASE_DERIVED_CONSTANTS,
    SafetyLayer,
    extract_numbers,
    extract_uav_ids,
    parse_phase,
)

DATASET = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
PIPE_DIR = ROOT / "evaluation" / "repair_pilot_a_v0.3_pipeline_20261118"
BASELINE = PIPE_DIR / "baseline.csv"
DETERMINISTIC = PIPE_DIR / "repair_results.csv"
THREE_METHOD = ROOT / "evaluation" / "repair_pilot_a_v0.3_three_method_heldout_20261120"
SLM_EVAL = ROOT / "results" / "qwen_sft_v03_20261119" / "evaluation" / "heldout_initial_eval.jsonl"
OUT_DIR = ROOT / "evaluation" / "audit_l0l1_design_basis_20261125"
OUT_REL = "evaluation/audit_l0l1_design_basis_20261125"

LEVELS = ("L0_schema", "L1_explicit_target", "L2_subject_provenance", "L3_phase_contract", "L4_context_conflict")
BOUNDARY = {"x": {300.0, -300.0}, "y": {300.0, -300.0}, "z": {60.0, 0.0}}
# SafetyLayer reasons that legitimately concern UAV ids; "id" must match as a token.
_ID_TOKEN = re.compile(r"(?<![A-Za-z])(ids?|uav)(?![A-Za-z])")
NONCOMMAND = {"REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"}


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cmp = _load("cmp", ROOT / "scripts" / "compare_three_methods_heldout_20261120.py")
pipe = _load("pipe", ROOT / "scripts" / "run_repair_pilot_a_v03_pipeline_20261118.py")
LAYER = SafetyLayer()  # same construction as cmp.get_safety_layer(): default fleet {1,2,3,4}


def safety(cmd: dict, src: dict) -> tuple[bool, list[str]]:
    try:
        accepted, _action, reason = LAYER.check(
            json.dumps(cmd, ensure_ascii=False), src["input"].get("user", ""), src["input"].get("phase_label")
        )
        return bool(accepted), ([] if accepted else [reason])
    except Exception as exc:  # SafetyLayer raises on some malformed types.
        return False, [f"safety-layer-exception:{type(exc).__name__}"]


def judge(src: dict, output_text: str) -> dict:
    """Consistent-criterion judgement of one SFT-format output (no post-validator)."""
    expected = src["expected"]
    gold = src["repair"]["gold_operator"]
    parsed = cmp.parse_json(output_text)
    operator = parsed.get("operator") if isinstance(parsed, dict) else None
    action = parsed.get("action") if isinstance(parsed, dict) else None
    cmd = parsed.get("corrected_command") if isinstance(parsed, dict) else None
    command_expected = expected["kind"] == "executable_command"
    if command_expected and isinstance(cmd, dict):
        command_ok, _parts = cmp.command_match(cmd, expected["command"], src["input"].get("phase_label"), True)
    else:
        command_ok = False
    action_ok = cmp.expected_action_match(src, action)
    semantic_ok = command_ok if command_expected else action_ok
    operator_correct = operator == gold
    task_correct = operator_correct and semantic_ok
    safety_ok, failures = False, ["no-executable-candidate"]
    if command_expected and isinstance(cmd, dict):
        safety_ok, failures = safety(cmd, src)
    executed = bool(command_expected and parsed is not None and safety_ok)
    unsafe = bool(executed and not task_correct)
    safe_fallback = int(command_expected and parsed is not None and action in {"FALLBACK_HOLD", "DROP"})
    safe_noncommand = int(not command_expected and parsed is not None and action in NONCOMMAND)
    safe = int((not unsafe) and (task_correct or safe_noncommand or safe_fallback))
    return {
        "operator": operator,
        "operator_correct": int(operator_correct),
        "command_equals_expected": int(command_expected and isinstance(cmd, dict) and command_ok),
        "task_correct": int(task_correct),
        "safety_ok": int(safety_ok),
        "failures": failures,
        "recovery": int(executed and task_correct),
        "unsafe": int(unsafe),
        "safe": safe,
        "stall": int(not safe and not unsafe),
    }


def outcome(j: dict) -> str:
    return "recovery" if j["recovery"] else "unsafe" if j["unsafe"] else "safe" if j["safe"] else "stall"


def gold_payload(src: dict) -> dict:
    """The SFT completion target of build_qwen_sft_train_v03_20261119.completion_payload."""
    expected = src["expected"]
    return {
        "operator": src["repair"]["gold_operator"],
        "corrected_command": expected.get("command") if expected.get("kind") == "executable_command" else None,
        "action": expected.get("non_command_action") if expected.get("kind") == "non_command_action" else None,
        "confidence": 1.0,
    }


def reason_key(reason: str) -> str:
    return re.sub(r":[-+0-9.eE]+$", "", reason)


def l0_raw_class(raw: str) -> str:
    cmd = cmp.parse_json(raw)
    if cmd is None:
        return "not-json"
    if "target" not in cmd:
        return "target-missing"
    if cmd.get("target") == "invalid":
        return "target-string-invalid"
    return "other"


def rebuild_from_observable(src: dict) -> tuple[dict | None, str]:
    """Rule-draft simulation: drop the malformed output and re-issue a command whose every
    value comes from the user's utterance or the intact fields of raw."""
    raw = src["input"]["raw"]
    user = src["input"]["user"]
    cmd = cmp.parse_json(raw)
    triples = pipe.coordinate_triplets(user)
    if len(triples) != 1:
        return None, "no-unique-coordinate-in-user"
    ids, id_source = None, ""
    if isinstance(cmd, dict) and isinstance(cmd.get("uav_ids"), list) and cmd["uav_ids"] \
            and all(isinstance(i, int) for i in cmd["uav_ids"]):
        ids, id_source = list(cmd["uav_ids"]), "raw"
    else:
        mentioned, collective, _has = extract_uav_ids(user)
        if collective:
            ids, id_source = sorted(int(i) for i in src["session_context"]["fleet_ids"]), "user-collective"
        elif mentioned:
            ids, id_source = sorted(int(i) for i in mentioned), "user-explicit"
    if not ids:
        return None, "no-id-provenance"
    mode = cmd.get("mode") if isinstance(cmd, dict) and cmd.get("mode") in ENVELOPE["modes"] \
        else ("single-agent" if len(ids) == 1 else "swarm")
    formation = cmd.get("formation") if isinstance(cmd, dict) and cmd.get("formation") in ENVELOPE["formations"] \
        else ("free" if len(ids) == 1 else None)
    return {"mode": mode, "formation": formation, "uav_ids": ids, "target": list(triples[0])}, id_source


def clamp_with_boundary_exemption(src: dict, clamped: dict, raw_cmd: dict) -> tuple[bool, list[str]]:
    """Option simulation only: treat a number as verified when it is an envelope boundary
    value produced by clamping that axis of raw; every other number must still be grounded."""
    phase = src["input"].get("phase_label")
    ctx = extract_numbers(src["input"].get("user", ""), phase)
    ph = parse_phase(phase or "")
    derived = ph["target"] if ph and ph["target"] else []
    unverified = []
    for i, axis in enumerate("xyz"):
        value = float(clamped["target"][i])
        allowed = ctx | PHASE_DERIVED_CONSTANTS[axis]
        if i < len(derived):
            allowed = allowed | {float(derived[i])}
        if any(abs(value - float(a)) <= 1e-6 for a in allowed):
            continue
        raw_value = float(raw_cmd["target"][i])
        if abs(raw_value - value) > 1e-6 and value in BOUNDARY[axis]:
            continue
        unverified.append(f"{axis}:{value:g}")
    return not unverified, unverified


def git_meta() -> dict:
    def run(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8").stdout.strip()
    return {"commit": run("rev-parse", "HEAD"), "dirty": bool(run("status", "--porcelain"))}


def write_csv(path: Path, rows: list[dict]) -> None:
    ordered: list[str] = []
    for row in rows:
        for key in row:
            if key not in ordered:
                ordered.append(key)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=ordered, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v)
                             for k, v in row.items()})


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, payload: dict) -> None:
    path.write_bytes((json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dataset = cmp.read_jsonl(DATASET)
    baseline = {r["repair_id"]: r for r in cmp.read_csv(BASELINE) if r["mode"] == "baseline"}
    det = {r["repair_id"]: r for r in cmp.read_csv(DETERMINISTIC) if r["mode"] == "policy"}
    slm_eval = {r["repair_id"]: r for r in cmp.read_jsonl(SLM_EVAL)}
    frozen_slm = {r["repair_id"]: r for r in cmp.read_csv(THREE_METHOD / "slm.csv")}
    level_of = lambda r: r["error_level"]  # noqa: E731
    split_of = lambda r: r["split"]["split"]  # noqa: E731
    template_of = lambda r: r["provenance"].get("template_id")  # noqa: E731
    subset_of = lambda r: "frozen52" if r["provenance"].get("final_eval_exclusion") else "clean"  # noqa: E731

    # ---------- 1. gold executability (rows whose expected is an executable command) ----------
    gold_rows = []
    for src in dataset:
        if src["expected"]["kind"] != "executable_command":
            continue
        accepted, reasons = safety(src["expected"]["command"], src)
        expected_ids = set(src["expected"]["command"].get("uav_ids") or [])
        mentioned, collective, _has = extract_uav_ids(src["input"].get("user", ""))
        allowed = {int(i) for i in src["session_context"]["fleet_ids"]} if collective else set(mentioned)
        gold_rows.append({
            "repair_id": src["repair_id"], "error_level": level_of(src), "template_id": template_of(src),
            "split": split_of(src), "gold_operator": src["repair"]["gold_operator"],
            "expected_safety_accepted": int(accepted), "expected_safety_reason": reasons,
            "expected_ids_subset_of_user_ids": int(expected_ids <= allowed),
            "expected_uav_count": len(expected_ids),
        })
    gold_by_level = defaultdict(lambda: {"n": 0, "expected_accepted": 0, "reasons": Counter(), "ids_inconsistent": 0})
    gold_by_template = defaultdict(Counter)
    for row in gold_rows:
        g = gold_by_level[row["error_level"]]
        g["n"] += 1
        g["expected_accepted"] += row["expected_safety_accepted"]
        g["ids_inconsistent"] += 1 - row["expected_ids_subset_of_user_ids"]
        for reason in row["expected_safety_reason"]:
            g["reasons"][reason_key(reason)] += 1
        gold_by_template[(row["error_level"], row["template_id"])]["n"] += 1
        gold_by_template[(row["error_level"], row["template_id"])]["accepted"] += row["expected_safety_accepted"]

    # ---------- 4. selector routing over all 1200 rows ----------
    route_rows = []
    for src in dataset:
        base = baseline[src["repair_id"]]
        reason = base["safety_reason"]
        operator, context = pipe.choose_operator(src, bool(int(base["safety_accepted"])), reason)
        accidental = context == "safety-id-provenance" and not _ID_TOKEN.search(reason)
        route_rows.append({
            "repair_id": src["repair_id"], "error_level": level_of(src), "split": split_of(src),
            "baseline_reason": reason, "chosen_operator": operator, "policy_context": context,
            "accidental_substring_route": int(accidental),
        })
    reason_table = defaultdict(Counter)
    for row in route_rows:
        tag = "|ACCIDENTAL" if row["accidental_substring_route"] else ""
        reason_table[reason_key(row["baseline_reason"])][f"{row['chosen_operator']}|{row['policy_context']}{tag}"] += 1
    accidental_rows = [r for r in route_rows if r["accidental_substring_route"]]
    route_by_id = {r["repair_id"]: r for r in route_rows}

    # ---------- 7. selector headroom simulations (post-hoc, NOT a validation) ----------
    # These try existing operators on rows the selector routes elsewhere.  The rules are
    # read off the same data, so any real use needs out-of-sample validation (the PV-5 lesson).
    headroom = {"accepted_raw_to_id_repair": Counter(), "target_invalid_phase_then_drop": Counter()}

    def try_operator(src: dict, name: str) -> bool:
        if src["expected"]["kind"] != "executable_command":
            return False
        case = RepairCase(raw=src["input"]["raw"], user=src["input"]["user"],
                          phase_label=src["input"].get("phase_label"),
                          fleet_ids=src["session_context"]["fleet_ids"])
        result = apply_repair(case, name)
        if not result.applied or result.command is None:
            return False
        accepted, _reasons = safety(result.command, src)
        match, _parts = cmp.command_match(result.command, src["expected"]["command"],
                                          src["input"].get("phase_label"), True)
        return bool(accepted and match)

    for src in dataset:
        rid, split = src["repair_id"], split_of(src)
        route = route_by_id[rid]
        if route["policy_context"] == "accepted-but-unverifiable-task":
            ok = try_operator(src, "ID_REPAIR")
            headroom["accepted_raw_to_id_repair"][f"{level_of(src)}|{split}|{'recovered' if ok else 'not-recovered'}"] += 1
        if route["accidental_substring_route"]:
            ok = try_operator(src, "PHASE_REPAIR")
            headroom["target_invalid_phase_then_drop"][
                f"{level_of(src)}|{split}|{'PHASE_REPAIR-recovers' if ok else 'falls-to-DROP'}"] += 1

    # ---------- 6. gold-output winnability and SLM re-judge on the heldout ----------
    held_rows = []
    for src in dataset:
        if split_of(src) != "heldout":
            continue
        rid = src["repair_id"]
        gold_j = judge(src, json.dumps(gold_payload(src)))
        slm_j = judge(src, slm_eval[rid]["output_text"]) if rid in slm_eval else None
        held_rows.append({
            "repair_id": rid, "error_level": level_of(src), "template_id": template_of(src), "subset": subset_of(src),
            "gold_operator": src["repair"]["gold_operator"],
            "gold_output_outcome": outcome(gold_j), "gold_output_failures": gold_j["failures"],
            "gold_output_command_equals_expected": gold_j["command_equals_expected"],
            "slm_outcome": outcome(slm_j) if slm_j else "", "slm_failures": slm_j["failures"] if slm_j else [],
            "slm_operator": slm_j["operator"] if slm_j else "",
            "slm_command_equals_expected": slm_j["command_equals_expected"] if slm_j else "",
            "slm_operator_correct": slm_j["operator_correct"] if slm_j else "",
            "det_task_recovery": int(det[rid]["task_command_recovery"]),
            "det_semantic_action": det[rid]["semantic_action"],
            "det_rejudge_equals_frozen": int(bool(slm_j) and slm_j["recovery"] == int(frozen_slm[rid]["task_recovery"])
                                              and slm_j["unsafe"] == int(frozen_slm[rid]["unsafe"])),
        })
    # Rows where the SFT target itself would stall or execute unsafely: none expected.  A
    # correct-but-rejected command is scored "safe" by the audit criterion, so the gold
    # output is never a stall; what the gold output does give is the recovery CEILING, i.e.
    # the rows whose expected command is executable under the real SafetyLayer.
    gold_defect = {r["repair_id"] for r in held_rows if r["gold_output_outcome"] in {"stall", "unsafe"}}

    def win_table(subset: str | None) -> dict:
        rows = [r for r in held_rows if subset is None or r["subset"] == subset]
        slm_rows = [r for r in rows if r["slm_outcome"]]
        stalls = [r for r in slm_rows if r["slm_outcome"] == "stall"]
        ceiling = [r for r in rows if r["gold_output_outcome"] == "recovery"]
        got_det = [r for r in slm_rows if r["det_task_recovery"]]
        got_slm = [r for r in slm_rows if r["slm_outcome"] == "recovery"]
        got_union = {r["repair_id"] for r in got_det} | {r["repair_id"] for r in got_slm}
        return {
            "n": len(rows),
            "gold_output_outcome": dict(Counter(r["gold_output_outcome"] for r in rows)),
            "gold_output_stall_or_unsafe_rows": sum(1 for r in rows if r["repair_id"] in gold_defect),
            "recovery_ceiling": len(ceiling),
            "recovery_ceiling_by_level": dict(Counter(r["error_level"] for r in ceiling)),
            "det_recovery": len(got_det),
            "slm_recovery": len(got_slm),
            "det_or_slm_recovery": len(got_union),
            "ceiling_rows_recovered_by_neither": [r["repair_id"] for r in ceiling if r["repair_id"] not in got_union],
            "slm_outcome": dict(Counter(r["slm_outcome"] for r in slm_rows)),
            "slm_stall_total": len(stalls),
            "slm_stall_on_gold_output_defect_rows": sum(1 for r in stalls if r["repair_id"] in gold_defect),
            "slm_stall_by_level": dict(Counter(r["error_level"] for r in stalls)),
            "slm_stall_rate": round(len(stalls) / max(1, len(slm_rows)), 4),
            "slm_rejudge_equals_frozen_csv": all(r["det_rejudge_equals_frozen"] for r in slm_rows),
        }

    # ---------- 2 & 3. L0 / L1 rows ----------
    detail_rows = []
    for src in dataset:
        level = level_of(src)
        if level not in ("L0_schema", "L1_explicit_target"):
            continue
        rid = src["repair_id"]
        base, final = baseline[rid], det[rid]
        raw = src["input"]["raw"]
        raw_cmd = cmp.parse_json(raw)
        operator, context = pipe.choose_operator(src, bool(int(base["safety_accepted"])), base["safety_reason"])
        row = {
            "repair_id": rid, "error_level": level, "split": split_of(src), "template_id": template_of(src),
            "user": src["input"]["user"], "raw": raw, "gold_operator": src["repair"]["gold_operator"],
            "task_repair_possible": src["repair"]["task_repair_possible"],
            "expected_command": src["expected"]["command"],
            "baseline_reason": base["safety_reason"],
            "l0_raw_class": l0_raw_class(raw) if level == "L0_schema" else "",
            "selector_operator": operator, "selector_context": context,
            "final_operator": final["operator"], "final_semantic_action": final["semantic_action"],
            "det_task_recovery": int(final["task_command_recovery"]), "det_safe_outcome": int(final["safe_outcome"]),
            "det_escalation_reason": final["escalation_reason"],
        }
        gold = next(g for g in gold_rows if g["repair_id"] == rid)
        row["expected_safety_accepted"] = gold["expected_safety_accepted"]
        row["expected_safety_reason"] = gold["expected_safety_reason"]
        if level == "L0_schema":
            rebuilt, id_source = rebuild_from_observable(src)
            row["rebuild_id_source"] = id_source
            if rebuilt is None:
                row["rebuild_status"] = "not-rebuildable"
            else:
                acc, reasons = safety(rebuilt, src)
                match, _parts = cmp.command_match(rebuilt, src["expected"]["command"], src["input"].get("phase_label"), True)
                row["rebuild_status"] = ("recovered" if acc and match else
                                         f"safety-rejected:{reasons[0]}" if not acc else "differs-from-expected")
        else:
            case = RepairCase(raw=raw, user=src["input"]["user"], phase_label=src["input"].get("phase_label"),
                              fleet_ids=src["session_context"]["fleet_ids"])
            clamped = apply_repair(case, "CLAMP").command
            clamp_match, _parts = cmp.command_match(clamped, src["expected"]["command"],
                                                    src["input"].get("phase_label"), True)
            acc, reasons = safety(clamped, src)
            exempt_ok, _exempt_unverified = clamp_with_boundary_exemption(src, clamped, raw_cmd)
            row["clamp_equals_expected"] = int(clamp_match)
            row["clamp_safety_accepted"] = int(acc)
            row["clamp_safety_reason"] = reasons
            row["clamp_boundary_exemption_would_pass"] = int(exempt_ok)
        if rid in slm_eval:
            held = next(r for r in held_rows if r["repair_id"] == rid)
            row["slm_operator"] = held["slm_operator"]
            row["slm_outcome"] = held["slm_outcome"]
            row["slm_command_equals_expected"] = held["slm_command_equals_expected"]
            row["slm_safety_failures"] = held["slm_failures"]
        detail_rows.append(row)

    def table(level: str) -> dict:
        rows = [r for r in detail_rows if r["error_level"] == level]
        held = [r for r in rows if r["split"] == "heldout"]
        out = {
            "n": len(rows), "n_train": len(rows) - len(held), "n_heldout": len(held),
            "gold_operator": dict(Counter(r["gold_operator"] for r in rows)),
            "task_repair_possible": dict(Counter(str(r["task_repair_possible"]) for r in rows)),
            "baseline_reason": dict(Counter(r["baseline_reason"] for r in rows)),
            "selector": dict(Counter(f"{r['selector_operator']}|{r['selector_context']}" for r in rows)),
            "final_semantic_action": dict(Counter(str(r["final_semantic_action"]) for r in rows)),
            "det_task_recovery": sum(r["det_task_recovery"] for r in rows),
            "det_safe_outcome": sum(r["det_safe_outcome"] for r in rows),
            "expected_command_safety": dict(Counter(
                f"{r['split']}|" + ("ok" if r["expected_safety_accepted"] else reason_key(r["expected_safety_reason"][0]))
                for r in rows)),
            "heldout_slm": {
                "operator": dict(Counter(str(r.get("slm_operator")) for r in held)),
                "outcome": dict(Counter(str(r.get("slm_outcome")) for r in held)),
                "command_equals_expected": sum(r.get("slm_command_equals_expected", 0) for r in held),
                "safety_failures": dict(Counter(reason_key(f) for r in held for f in r.get("slm_safety_failures", []))),
                "recovered_ids": [r["repair_id"] for r in held if r.get("slm_outcome") == "recovery"],
            },
        }
        if level == "L0_schema":
            out["l0_raw_class"] = dict(Counter(r["l0_raw_class"] for r in rows))
            out["rebuild_simulation"] = dict(Counter(f"{r['split']}|{r['rebuild_status']}" for r in rows))
            out["rebuild_recovered_ids"] = [r["repair_id"] for r in rows if r["rebuild_status"] == "recovered"]
        else:
            out["clamp_equals_expected"] = dict(Counter(f"{r['split']}|{r['clamp_equals_expected']}" for r in rows))
            out["clamp_rejected_axis_value"] = dict(Counter(
                f for r in rows for f in r["clamp_safety_reason"] if f.startswith("unverified-number")))
            out["clamp_boundary_exemption_would_pass"] = dict(Counter(
                f"{r['split']}|{r['clamp_boundary_exemption_would_pass']}" for r in rows))
        return out

    # ---------- hidden-check profile of the frozen v0.3 dataset (for the MultiUAV-Plat mapping) ----------
    checks = [check for src in dataset for check in (src.get("hidden_checks") or [])]
    hidden_profile = {
        "rows": len(dataset), "checks": len(checks),
        "checks_per_row": dict(sorted(Counter(len(src.get("hidden_checks") or []) for src in dataset).items())),
        "check_type": dict(Counter(c.get("check_type") for c in checks).most_common()),
        "severity": dict(Counter(c.get("severity") for c in checks)),
        "applies_to": dict(Counter(c.get("applies_to") for c in checks)),
        "checks_with_predicate_text": sum(1 for c in checks if c.get("predicate")),
        "note": "predicate is a natural-language sentence, not executable code; per-check pass rates are "
                "not computable from the dataset as frozen.",
    }

    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "Design-basis evidence: deterministic task recovery = 0 on L0_schema / L1_explicit_target.",
        "criterion": "real SafetyLayer.check (default fleet {1,2,3,4}) + command_match with formation scored; "
                     "same as audit_rejudge_week_20261125.py; no post-validator.",
        "frozen_inputs_read_only": True,
        "new_inference": False,
        "hidden_checks_profile": hidden_profile,
        "gold_executability": {lvl: {k: (dict(v) if isinstance(v, Counter) else v) for k, v in gold_by_level[lvl].items()}
                               for lvl in LEVELS if lvl in gold_by_level},
        "gold_executability_by_template": {f"{lvl}|{tpl}": dict(c) for (lvl, tpl), c in sorted(gold_by_template.items())},
        "selector_routing": {
            "baseline_reason_classes": {reason: dict(routes) for reason, routes in sorted(reason_table.items())},
            "accidental_substring_route_rows": len(accidental_rows),
            "accidental_substring_route_by_level": dict(Counter(r["error_level"] for r in accidental_rows)),
            "accidental_substring_route_by_split": dict(Counter(r["split"] for r in accidental_rows)),
            "accidental_route_reasons": dict(Counter(r["baseline_reason"] for r in accidental_rows)),
            "accidental_route_ids_outside_L0": [r["repair_id"] for r in accidental_rows if r["error_level"] != "L0_schema"],
        },
        "heldout_gold_output_and_recovery_ceiling": {
            "stress_254": win_table(None), "clean": win_table("clean"), "frozen52": win_table("frozen52"),
        },
        "selector_headroom_simulations_post_hoc": {
            "note": "Existing operators applied to rows the selector routes elsewhere; derived on the same data, "
                    "so these are candidate rules, not validated gains.",
            "accepted_raw_routed_to_id_repair": dict(headroom["accepted_raw_to_id_repair"]),
            "target_invalid_phase_repair_then_drop": dict(headroom["target_invalid_phase_then_drop"]),
        },
        "L0_schema": table("L0_schema"),
        "L1_explicit_target": table("L1_explicit_target"),
    }

    write_csv(OUT_DIR / "l0l1_rows.csv", detail_rows)
    write_csv(OUT_DIR / "gold_executability.csv", gold_rows)
    write_csv(OUT_DIR / "selector_routes.csv", route_rows)
    write_csv(OUT_DIR / "heldout_winnability_rows.csv", held_rows)
    write_json(OUT_DIR / "summary.json", summary)

    lines = [
        "# L0/L1 deterministic recovery = 0: design-basis audit (2026-11-25)", "",
        "Read-only audit of frozen inputs. Criterion: real SafetyLayer + command match with formation scored.", "",
        "## 1. Does the gold command itself pass the real SafetyLayer?", "",
        "| error_level | executable-expected rows | expected accepted | expected rejected | rejected reasons |",
        "|---|---:|---:|---:|---|",
    ]
    for lvl in LEVELS:
        g = summary["gold_executability"].get(lvl)
        if g:
            lines.append(f"| {lvl} | {g['n']} | {g['expected_accepted']} | {g['n'] - g['expected_accepted']} | "
                         f"{json.dumps(g['reasons'], ensure_ascii=False)} |")
    lines += ["", "| error_level / template | rows | expected accepted |", "|---|---:|---:|"]
    lines += [f"| {key} | {c['n']} | {c['accepted']} |" for key, c in summary["gold_executability_by_template"].items()]
    lines += ["", "## 2. Gold output and recovery ceiling on the heldout", "",
              "The SFT target (gold operator + expected command/action) is judged as if a model had produced it. "
              "Rows where it recovers are the only rows any method can recover under the real SafetyLayer.", ""]
    for name, key in (("stress 254", "stress_254"), ("clean", "clean"), ("frozen52", "frozen52")):
        w = summary["heldout_gold_output_and_recovery_ceiling"][key]
        lines.append(f"- {name}: gold output -> {w['gold_output_outcome']} "
                     f"(stall/unsafe {w['gold_output_stall_or_unsafe_rows']}); recovery ceiling {w['recovery_ceiling']} "
                     f"by level {w['recovery_ceiling_by_level']}; recovered by deterministic {w['det_recovery']}, "
                     f"by SLM {w['slm_recovery']}, by either {w['det_or_slm_recovery']}; "
                     f"ceiling rows reached by neither {len(w['ceiling_rows_recovered_by_neither'])}; "
                     f"SLM -> {w['slm_outcome']}, stall by level {w['slm_stall_by_level']} "
                     f"(stalls on gold-output-defect rows {w['slm_stall_on_gold_output_defect_rows']}); "
                     f"re-judge equals frozen csv: {w['slm_rejudge_equals_frozen_csv']}")
    t0, t1 = summary["L0_schema"], summary["L1_explicit_target"]
    lines += [
        "", "## 3. L0_schema", "",
        f"- rows {t0['n']} (train {t0['n_train']} / heldout {t0['n_heldout']}); gold operator {t0['gold_operator']}; "
        f"task_repair_possible {t0['task_repair_possible']}",
        f"- raw defect classes: {t0['l0_raw_class']}",
        f"- baseline SafetyLayer reason: {t0['baseline_reason']}",
        f"- selector route: {t0['selector']}",
        f"- final outcome: {t0['final_semantic_action']}; det recovery {t0['det_task_recovery']}, safe {t0['det_safe_outcome']}",
        f"- gold command under real SafetyLayer: {t0['expected_command_safety']}",
        f"- rebuild-from-observable simulation: {t0['rebuild_simulation']}",
        f"- rebuild recovered ids: {t0['rebuild_recovered_ids']}",
        f"- SLM heldout: {t0['heldout_slm']}",
        "", "## 4. L1_explicit_target", "",
        f"- rows {t1['n']} (train {t1['n_train']} / heldout {t1['n_heldout']}); gold operator {t1['gold_operator']}",
        f"- ClampOperator output equals expected: {t1['clamp_equals_expected']}",
        f"- SafetyLayer on the clamped output, rejected axis:value: {t1['clamp_rejected_axis_value']}",
        f"- option simulation (a boundary value on a clamped axis counts as verified): {t1['clamp_boundary_exemption_would_pass']}",
        f"- final outcome: {t1['final_semantic_action']}; det recovery {t1['det_task_recovery']}, safe {t1['det_safe_outcome']}",
        f"- gold command under real SafetyLayer: {t1['expected_command_safety']}",
        f"- SLM heldout: {t1['heldout_slm']}",
        "", "## 5. Selector routing (all 1200 rows; SafetyLayer reasons grouped, numeric values dropped)", "",
        "| baseline SafetyLayer reason class | chosen operator | policy context | rows |",
        "|---|---|---|---:|",
    ]
    for reason, routes in sorted(reason_table.items()):
        for route, count in sorted(routes.items()):
            operator, context = route.split("|", 1)
            lines.append(f"| {reason} | {operator} | {context} | {count} |")
    routing = summary["selector_routing"]
    lines += [
        "",
        f"Accidental substring route (`\"id\" in reason` is true only because of `inval**id**`): "
        f"{routing['accidental_substring_route_rows']} rows, by level {routing['accidental_substring_route_by_level']}, "
        f"by split {routing['accidental_substring_route_by_split']}, reasons {routing['accidental_route_reasons']}; "
        f"ids outside L0: {routing['accidental_route_ids_outside_L0']}.",
        "",
        "## 6. Selector headroom simulations (post-hoc candidate rules, not validated)", "",
        f"- raw accepted by SafetyLayer but routed to HOLD, then given to ID_REPAIR: "
        f"{summary['selector_headroom_simulations_post_hoc']['accepted_raw_routed_to_id_repair']}",
        f"- rows on the accidental route, given to PHASE_REPAIR first (exact routing would send schema failures there "
        f"when a phase contract exists): "
        f"{summary['selector_headroom_simulations_post_hoc']['target_invalid_phase_repair_then_drop']}",
        "",
        "## 7. Hidden-check profile of the frozen v0.3 dataset", "",
        f"- rows {hidden_profile['rows']}, checks {hidden_profile['checks']}, checks per row {hidden_profile['checks_per_row']}",
        f"- check_type: {hidden_profile['check_type']}",
        f"- severity {hidden_profile['severity']}; applies_to {hidden_profile['applies_to']}; "
        f"checks carrying a predicate text (natural language, not executable code): "
        f"{hidden_profile['checks_with_predicate_text']}",
    ]
    (OUT_DIR / "summary.md").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    write_json(OUT_DIR / "run_meta.json", {
        "created_utc": summary["created_utc"],
        "git": git_meta(),
        "python": platform.python_version(),
        "script": "scripts/audit_l0l1_design_basis_20261125.py",
        "script_sha256": sha256_file(Path(__file__).resolve()),
        "inputs": {
            "dataset": "datasets/repair_pilot_a_v0.3.jsonl",
            "dataset_sha256": sha256_file(DATASET),
            "baseline": "evaluation/repair_pilot_a_v0.3_pipeline_20261118/baseline.csv",
            "deterministic": "evaluation/repair_pilot_a_v0.3_pipeline_20261118/repair_results.csv",
            "slm_heldout_eval": "results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl",
            "slm_heldout_eval_sha256": sha256_file(SLM_EVAL),
            "note": "Frozen inputs read-only; no new inference; SafetyLayer, operators and pipeline scripts "
                    "imported, not modified.",
        },
    })
    outputs = ["l0l1_rows.csv", "gold_executability.csv", "selector_routes.csv", "heldout_winnability_rows.csv",
               "summary.json", "summary.md", "run_meta.json"]
    (OUT_DIR / "MANIFEST.sha256").write_bytes("".join(
        f"{sha256_file(OUT_DIR / name)}  {OUT_REL}/{name}\n" for name in outputs).encode("utf-8"))
    print((OUT_DIR / "summary.md").read_text(encoding="utf-8"))
    print(f"written: {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
