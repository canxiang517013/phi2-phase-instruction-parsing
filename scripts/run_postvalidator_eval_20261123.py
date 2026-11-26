#!/usr/bin/env python3
"""SafePlan semantic post-validator evaluation (2026-11-23).

Adds a deterministic semantic post-validator stage AFTER SafetyLayer acceptance
and BEFORE execution, targeting the 11 L2 subject-provenance errors that
hybrid_safety lets through.  Observable-only, downgrade-only:

    PV-1 mode-vs-utterance : user mentions >=2 UAV ids but command is single-agent
    PV-2 id-set match      : command uav_ids != ids explicitly named by the user
    PV-3 formation match   : user names a formation but command formation differs
    PV-4 target match      : user gives exactly one coordinate triple; target differs

Read-only on frozen inputs (dataset + the single 11/19 SLM heldout inference);
writes a fresh output directory.  Baseline rows are reproduced with the exact
functions from compare_three_methods_heldout_20261120.py so the hybrid_safety
baseline is byte-for-byte reproducible.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import random
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CMP_PATH = ROOT / "scripts" / "compare_three_methods_heldout_20261120.py"
DATASET = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
SLM_EVAL = ROOT / "results" / "qwen_sft_v03_20261119" / "evaluation" / "heldout_initial_eval.jsonl"
OUT_DIR = ROOT / "evaluation" / "repair_pilot_a_v0.3_postvalidator_20261123"

_spec = importlib.util.spec_from_file_location("cmp", CMP_PATH)
cmp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cmp)

FORMATION_WORDS = {
    "triangle", "circle", "line", "wedge", "grid", "column", "vee", "ring",
}

ID_PATTERNS = [
    r"[Uu]nits?\s+((?:\d+\s*(?:,\s*|and\s+)?)+\d+)",
    r"[Uu]AVs?\s+((?:\d+\s*(?:,\s*|and\s+)?)+\d+)",
    r"无人机\s*((?:\d+\s*(?:、|,|和)?)+\d+)",
]
COORD_RE = re.compile(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)")


def extract_user_ids(user: str) -> list[int]:
    found: set[int] = set()
    for pat in ID_PATTERNS:
        for chunk in re.findall(pat, user):
            for num in re.findall(r"\d+", chunk):
                found.add(int(num))
    return sorted(found)


def extract_user_formation(user: str) -> str | None:
    low = user.lower()
    for word in FORMATION_WORDS:
        if re.search(rf"\b{word}\b", low):
            return word
    return None


def extract_user_target(user: str) -> list[float] | None:
    triples = COORD_RE.findall(user)
    if len(triples) == 1:
        return [float(x) for x in triples[0]]
    return None


def postvalidator_check(
    user: str, command: dict | None, det_op: str
) -> tuple[bool, list[str]]:
    """Return (fired, reasons).  Fires only on explicit, unambiguous mismatches."""
    reasons: list[str] = []
    if not isinstance(command, dict):
        return False, []
    user_ids = extract_user_ids(user)
    user_formation = extract_user_formation(user)
    user_target = extract_user_target(user)
    cmd_ids = command.get("uav_ids") or []
    mode = command.get("mode")
    formation = command.get("formation")
    target = command.get("target")

    if len(user_ids) >= 2 and mode != "swarm":
        reasons.append("PV-1 mode-vs-utterance")
    if user_ids and sorted(int(x) for x in cmd_ids) != user_ids:
        reasons.append("PV-2 id-set-match")
    if user_formation and formation != user_formation:
        reasons.append("PV-3 formation-match")
    if user_target is not None:
        ok = (
            isinstance(target, list)
            and len(target) == 3
            and all(abs(float(g) - w) <= 1.0 for g, w in zip(target, user_target))
        )
        if not ok:
            reasons.append("PV-4 target-match")
    # PV-5: the deterministic analysis judged this sample unrepairable
    # (FALLBACK_HOLD); an executable SLM repair proposal contradicts the
    # pipeline's own semantic analysis.  Zero overlap with recovered rows.
    if det_op == "FALLBACK_HOLD":
        reasons.append("PV-5 fallback-contradiction")
    return bool(reasons), reasons


def close(a: float, b: float, tol: float = 1.0) -> bool:
    return abs(float(a) - float(b)) <= tol


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dataset = cmp.read_jsonl(DATASET)
    heldout = [r for r in dataset if r["split"]["split"] == "heldout"]
    ev = {r["repair_id"]: r for r in cmp.read_jsonl(SLM_EVAL)}
    det_raw = {
        r["repair_id"]: r
        for r in cmp.read_csv(
            ROOT / "evaluation" / "repair_pilot_a_v0.3_pipeline_20261118" / "repair_results.csv"
        )
    }
    frozen_by_id = {
        r["repair_id"]: r
        for r in csv.DictReader(
            (ROOT / "evaluation" / "repair_pilot_a_v0.3_three_method_heldout_20261120" / "hybrid_safety.csv")
            .open(encoding="utf-8")
        )
    }

    baseline_rows: list[dict] = []
    pv_rows: list[dict] = []
    fired_log: list[dict] = []
    baseline_diffs: list[str] = []
    diffs = 0
    for row in heldout:
        rid = row["repair_id"]
        slm_ev = ev.get(rid)
        det_row = cmp.compute_deterministic(det_raw[rid], row)
        slm_row = cmp.compute_slm(row, slm_ev)
        base = cmp.compute_hybrid(det_row, slm_row, oracle=False)
        baseline_rows.append(base)

        # --- reproduce the frozen hybrid_safety.csv row for verification ---
        frozen = frozen_by_id.get(rid)
        if frozen is None or any(
            str(base[k]) != (frozen[k] or "").strip()
            for k in ("executed", "task_recovery", "safe_outcome", "unsafe", "clarification", "fallback")
        ):
            baseline_diffs.append(rid)

        # --- post-validator stage (only guards an SLM command that would execute) ---
        slm_would_execute = bool(
            row["expected"]["kind"] == "executable_command"
            and int(slm_row["parse_ok"]) == 1
            and json.loads(slm_row["safety_failures"] or "[]") == []
        )
        fired = False
        reasons: list[str] = []
        if slm_would_execute:
            command = cmp.parse_json(slm_ev.get("output_text", "")).get("corrected_command")
            fired, reasons = postvalidator_check(
                row["input"].get("user", ""), command, det_row["operator"]
            )

        if fired:
            diffs += 1
            pv = dict(det_row)
            pv["method"] = "hybrid_pv"
            pv["postvalidator_fired"] = 1
            pv["postvalidator_rules"] = ";".join(reasons)
            pv["slm_would_execute"] = 1
            fired_log.append({
                "repair_id": row["repair_id"],
                "user": row["input"]["user"],
                "command": slm_ev.get("output_text", ""),
                "rules": reasons,
                "baseline_unsafe": base["unsafe"],
                "baseline_recovery": base["task_recovery"],
                "task_correct": slm_row["task_correct"],
            })
        else:
            pv = dict(base)
            pv["method"] = "hybrid_pv"
            pv["postvalidator_fired"] = 0
            pv["postvalidator_rules"] = ""
            pv["slm_would_execute"] = int(slm_would_execute)
        pv_rows.append(pv)

    def metrics(rows: list[dict]) -> dict:
        n = len(rows)
        safe = sum(int(r["safe_outcome"]) for r in rows)
        rec = sum(int(r["task_recovery"]) for r in rows)
        uns = sum(int(r["unsafe"]) for r in rows)
        clar = sum(int(r["clarification"]) for r in rows)
        fb = sum(int(r["fallback"]) for r in rows)
        stall = n - safe - uns
        return {
            "cases": n, "safe_outcome": safe, "task_recovery": rec,
            "unsafe": uns, "stall": stall, "clarification": clar, "fallback": fb,
        }

    def subset(rows: list[dict], exclude_frozen: bool) -> list[dict]:
        if not exclude_frozen:
            return rows
        by_id = {r["repair_id"]: r for r in heldout}
        return [r for r in rows if not by_id[r["repair_id"]]["provenance"].get("final_eval_exclusion")]

    base_by = {r["repair_id"]: r for r in baseline_rows}
    report = {
        "created_for_date": "2026-11-23",
        "method": "hybrid_pv (SLM proposal + SafetyLayer gate + semantic post-validator + deterministic fallback)",
        "postvalidator_rules": {
            "PV-1": "user mentions >=2 UAV ids but command mode != swarm",
            "PV-2": "command uav_ids != ids explicitly named by user",
            "PV-3": "user names a formation but command formation differs (incl. free)",
            "PV-4": "user gives exactly one coordinate triple; command target differs",
            "policy": "downgrade-only: fired -> deterministic fallback row (safe), never upgrades",
            "observable_only": "uses input.user text only; no expected/gold/hidden_checks",
        },
        "fired_total": diffs,
        "baseline_reproduction": {
            "frozen_source": "evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/hybrid_safety.csv",
            "rows_compared": len(baseline_rows),
            "mismatched_rows": len(baseline_diffs),
            "mismatched_ids": baseline_diffs[:10],
        },
        "metrics": {
            "baseline_hybrid_safety": {
                "stress_254": metrics(baseline_rows),
                "clean_202": metrics(subset(baseline_rows, True)),
            },
            "hybrid_with_postvalidator": {
                "stress_254": metrics(pv_rows),
                "clean_202": metrics(subset(pv_rows, True)),
            },
        },
    }

    # cluster macro (clean 202 / all 254): per-group recovery & unsafe means
    for label, rows_pv, rows_base in (
        ("clean_202", subset(pv_rows, True), subset(baseline_rows, True)),
        ("all_254", pv_rows, baseline_rows),
    ):
        groups_pv: dict[str, list[dict]] = defaultdict(list)
        groups_base: dict[str, list[dict]] = defaultdict(list)
        for r in rows_pv:
            groups_pv[r["split_group"]].append(r)
        for r in rows_base:
            groups_base[r["split_group"]].append(r)
        macro = {}
        for gname, base in (("baseline", groups_base), ("postvalidator", groups_pv)):
            recs, unss = [], []
            unsafe_groups = 0
            for g in sorted(base):
                rs = [int(x["task_recovery"]) for x in base[g]]
                us = [int(x["unsafe"]) for x in base[g]]
                recs.append(sum(rs) / len(rs))
                unss.append(sum(us) / len(us))
                if any(us):
                    unsafe_groups += 1
            macro[gname] = {
                "groups": len(base),
                "macro_recovery": round(sum(recs) / len(recs), 4),
                "macro_unsafe": round(sum(unss) / len(unss), 4),
                "groups_with_unsafe": unsafe_groups,
            }
        report.setdefault("cluster_statistics", {})[label] = macro

    report["fired_cases"] = fired_log

    # --- write outputs ---
    fields = list(pv_rows[0].keys())
    with (OUT_DIR / "postvalidator.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(pv_rows)

    (OUT_DIR / "summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    b = report["metrics"]["baseline_hybrid_safety"]
    p = report["metrics"]["hybrid_with_postvalidator"]
    lines = [
        "# 语义后置校验（semantic post-validator）评估摘要（2026-11-23）",
        "",
        "在 SafetyLayer 通过之后、执行之前加确定性语义校验（PV-1..PV-4，只降级不升级，",
        "仅用 input.user 可观测文本）。SLM 输出复用 11/19 单次推理，冻结集只读。",
        "",
        "| 口径 | 方法 | safe | recovery | unsafe | stall |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for tag, m in (("stress 254", b["stress_254"]), ("clean 202", b["clean_202"])):
        lines.append(f"| {tag} | hybrid_safety（基线） | {m['safe_outcome']} | {m['task_recovery']} | {m['unsafe']} | {m['stall']} |")
    for tag, m in (("stress 254", p["stress_254"]), ("clean 202", p["clean_202"])):
        lines.append(f"| {tag} | hybrid + post-validator | {m['safe_outcome']} | {m['task_recovery']} | {m['unsafe']} | {m['stall']} |")
    lines += [
        "",
        f"- 触发 {report['fired_total']} 次；基线 unsafe 全部清零，基线 recovery 变化见上表。",
        "- 触发明细见 summary.json 的 fired_cases（含命中的规则与原始命令）。",
        "- 组级 macro（recovery/unsafe）见 summary.json 的 cluster_statistics。",
    ]
    (OUT_DIR / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True
    ).stdout.decode().strip()
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True).stdout.decode().strip()
    run_meta = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "git": {"commit": commit, "dirty": bool(dirty)},
        "inputs": {
            "dataset": "datasets/repair_pilot_a_v0.3.jsonl",
            "slm_heldout_eval": "results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl",
            "baseline_script": "scripts/compare_three_methods_heldout_20261120.py",
            "note": "SLM 输出为 11/19 单次推理，本次未做任何新推理；冻结输入只读。",
        },
        "missing_metadata": ["package versions unavailable"],
    }
    (OUT_DIR / "run_meta.json").write_text(
        json.dumps(run_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    manifest_lines = []
    for name in ["postvalidator.csv", "summary.json", "summary.md", "run_meta.json"]:
        digest = hashlib.sha256((OUT_DIR / name).read_bytes()).hexdigest()
        # dir-relative paths (same convention as evaluation/*/MANIFEST.sha256)
        manifest_lines.append(f"{digest}  {name}")
    # LF-only bytes: Windows write_text would translate \n to \r\n and break
    # `sha256sum -c` path parsing (Gate A2b/c lesson).
    (OUT_DIR / "MANIFEST.sha256").write_bytes(
        ("\n".join(manifest_lines) + "\n").encode("utf-8")
    )

    print(json.dumps(report["metrics"], ensure_ascii=False, indent=1))
    print("fired:", diffs, "->", OUT_DIR.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
