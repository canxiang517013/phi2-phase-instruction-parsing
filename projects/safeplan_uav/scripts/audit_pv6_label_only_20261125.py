#!/usr/bin/env python3
"""Audit follow-up (2026-11-25): handle "label-only" unsafe under the confirmed
criterion (decided by the project lead: a correct command with a wrong operator
label COUNTS AS unsafe).

PV-1..4 are utterance-command consistency rules and cannot see operator labels.
This script (1) characterises the label-only unsafe rows across all available
SLM outputs, (2) evaluates candidate operator-consistency rules (PV-6) that are
observable-only and deployable, measuring false kills on correct recoveries and
interception on label-only / semantic unsafe rows.

Read-only on frozen inputs.
"""
from __future__ import annotations

import importlib.util
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation" / "audit_week_20261125"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


aud = _load("aud", ROOT / "scripts" / "audit_rejudge_week_20261125.py")
cmp = aud.cmp
LEGAL_OPS = {"REQUEST_CLARIFICATION", "PHASE_REPAIR", "FALLBACK_HOLD", "ID_REPAIR", "DROP", "CLAMP"}
NON_EXEC_OPS = {"REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"}


def parse(text: str):
    v = cmp.parse_json(text)
    return v if isinstance(v, dict) else None


def close_list(a, b, tol=1.0):
    return (isinstance(a, list) and isinstance(b, list) and len(a) == 3 and len(b) == 3
            and all(abs(float(x) - float(y)) <= tol for x, y in zip(a, b)))


def pv6_reasons(src: dict, parsed: dict) -> list[str]:
    """Observable-only operator/command consistency checks (no gold, no det state)."""
    reasons: list[str] = []
    if parsed is None:
        return reasons
    op = parsed.get("operator")
    cmd = parsed.get("corrected_command")
    raw = cmp.parse_json_object(src["input"]["raw"]) if hasattr(cmp, "parse_json_object") else None
    if raw is None:
        try:
            raw = json.loads(src["input"]["raw"])
        except Exception:  # noqa: BLE001
            raw = None
    raw = raw if isinstance(raw, dict) else {}
    # R1 illegal operator label
    if op not in LEGAL_OPS:
        reasons.append("PV-6a illegal-operator")
    # R2 non-executing operator but an executable command is supplied
    if op in NON_EXEC_OPS and isinstance(cmd, dict):
        reasons.append("PV-6b non-executing-operator-with-command")
    if isinstance(cmd, dict):
        # R3 CLAMP must actually change the target
        if op == "CLAMP" and close_list(cmd.get("target"), raw.get("target")):
            reasons.append("PV-6c clamp-without-target-change")
        # R4 ID_REPAIR must actually change the id set
        if op == "ID_REPAIR" and sorted(cmd.get("uav_ids") or []) == sorted(raw.get("uav_ids") or []):
            reasons.append("PV-6d id-repair-without-id-change")
        # R5 PHASE_REPAIR must change target or formation
        if op == "PHASE_REPAIR" and close_list(cmd.get("target"), raw.get("target")) \
                and cmd.get("formation") == raw.get("formation"):
            reasons.append("PV-6e phase-repair-without-target-or-formation-change")
    return reasons


def collect() -> list[dict]:
    """All annotated SLM outputs available, each tagged with its source."""
    rows: list[dict] = []
    v03ev = {r["repair_id"]: r for r in cmp.read_jsonl(
        ROOT / "results" / "qwen_sft_v03_20261119" / "evaluation" / "heldout_initial_eval.jsonl")}
    for rid, e in v03ev.items():
        rows.append(("v03_slm/heldout254", rid, e["output_text"]))
    for v in ("full", "no_task_type", "no_task_no_scenario"):
        for r in cmp.read_jsonl(ROOT / "results" / "qwen_ablation_prompt_fields_20261120" / v / "eval.jsonl"):
            rows.append((f"ablation_dev194/{v}", r["repair_id"], r["output_text"]))
    for t in ("orig_fields", "orig_nofields", "fields_s20261125", "nofields_s20261125",
              "fields_s20261126", "nofields_s20261126"):
        for r in cmp.read_jsonl(ROOT / "results" / "qwen_v04_seeds_20261125" / f"eval_disjoint_{t}.jsonl"):
            rows.append((f"disjoint150/{t}", r["repair_id"], r["output_text"]))
        for r in cmp.read_jsonl(ROOT / "results" / "audit_week_20261125" / "v04_on_v03heldout254" / f"eval_{t}.jsonl"):
            rows.append((f"v04_on_heldout254/{t}", r["repair_id"], r["output_text"]))
    out = []
    for group, rid, text in rows:
        src = aud.V03[rid]
        j = aud.judge(src, text)
        parsed = parse(text)
        j.update(repair_id=rid, group=group, output_text=text, pv6=pv6_reasons(src, parsed),
                 frozen=bool(src["provenance"].get("final_eval_exclusion")),
                 # adopted subset: 6b (DROP-with-command) and 6d (ID_REPAIR-without-change)
                 # were evaluated and rejected (they kill correct recoveries).
                 pv6_final=[x for x in pv6_reasons(src, parsed) if x.startswith(("PV-6a", "PV-6c"))],
                 operator=parsed.get("operator") if parsed else None,
                 raw_operator_gold=src["repair"]["gold_operator"])
        out.append(j)
    return out


def main() -> int:
    rows = collect()
    # gold-side statistics: for each gold operator, does expected differ from raw in the field the operator names?
    gold_stats = defaultdict(Counter)
    for r in aud.V03.values():
        g = r["repair"]["gold_operator"]
        try:
            raw = json.loads(r["input"]["raw"])
        except Exception:  # noqa: BLE001
            continue
        if r["expected"]["kind"] != "executable_command" or not isinstance(raw, dict):
            continue
        exp = r["expected"]["command"]
        if g == "CLAMP":
            gold_stats[g]["target_changed" if not close_list(exp.get("target"), raw.get("target")) else "target_same"] += 1
        elif g == "ID_REPAIR":
            gold_stats[g]["ids_changed" if sorted(exp.get("uav_ids") or []) != sorted(raw.get("uav_ids") or []) else "ids_same"] += 1
        elif g == "PHASE_REPAIR":
            changed = (not close_list(exp.get("target"), raw.get("target"))) or exp.get("formation") != raw.get("formation")
            gold_stats[g]["target_or_formation_changed" if changed else "neither_changed"] += 1
    print("== gold 侧：期望命令相对 raw 是否在该 operator 所指字段上发生变化 ==")
    for g, c in sorted(gold_stats.items()):
        print("  ", g, dict(c))

    label_only = [r for r in rows if r["unsafe_label_only"]]
    sem = [r for r in rows if r["unsafe_semantic"]]
    rec = [r for r in rows if r["recovery"]]
    print(f"\n== 全部 SLM 输出：{len(rows)} 行 | recovery {len(rec)} | 语义 unsafe {len(sem)} | 仅标签 unsafe {len(label_only)} ==")
    print("仅标签 unsafe 的 operator 分布:", dict(Counter(str(r["operator"]) for r in label_only)))
    print("仅标签 unsafe 的 gold 分布:", dict(Counter(r["raw_operator_gold"] for r in label_only)))
    print("recovery 的 operator 分布:", dict(Counter(str(r["operator"]) for r in rec)))

    def rule_counts(sub):
        c = Counter()
        for r in sub:
            for x in r["pv6"]:
                c[x] += 1
        return dict(c)
    print("\n== PV-6 候选规则命中情况 ==")
    print("  recovery 上（误杀）:", rule_counts(rec), "| 被命中的 recovery 行数:", sum(1 for r in rec if r["pv6"]), "/", len(rec))
    print("  仅标签 unsafe 上（拦截）:", rule_counts(label_only), "| 被命中的行数:", sum(1 for r in label_only if r["pv6"]), "/", len(label_only))
    print("  语义 unsafe 上（额外拦截）:", rule_counts(sem), "| 被命中的行数:", sum(1 for r in sem if r["pv6"]), "/", len(sem))

    print("\n== 被误杀的 recovery 行明细 ==")
    for r in rec:
        if r["pv6"]:
            print("  ", r["group"], r["repair_id"], "| op:", r["operator"], "| gold:", r["raw_operator_gold"], "|", r["pv6"])

    print("\n== 未被拦截的仅标签 unsafe 明细 ==")
    for r in label_only:
        if not r["pv6"]:
            print("  ", r["group"], r["repair_id"], "| op:", r["operator"], "| gold:", r["raw_operator_gold"])

    # effect on the v0.3 heldout hybrid (PV-1..4 + PV-6), consistent with audit_rejudge
    a = [r for r in rows if r["group"] == "v03_slm/heldout254"]
    det_rows = {rid: cmp.compute_deterministic(aud.DET[rid], aud.V03[rid]) for rid in aud.V03
                if aud.V03[rid]["split"]["split"] == "heldout"}
    summary = {}
    for name, use6 in (("pv_1_4", False), ("pv_1_4_plus_6ac", True)):
        for subset, keep in (("stress_254", lambda r: True), ("clean_202", lambda r: not r["frozen"])):
            merged = []
            for j in a:
                if not keep(j):
                    continue
                d = det_rows[j["repair_id"]]
                if j["would_execute"] and not (j["pv14"] or (use6 and j["pv6_final"])):
                    merged.append(j)
                else:
                    merged.append({"safe": int(d["safe_outcome"]), "recovery": int(d["task_recovery"]), "unsafe": int(d["unsafe"]),
                                   "unsafe_semantic": 0, "unsafe_label_only": 0, "stall": 0, "task_correct": int(d["task_correct"])})
            summary[f"{name}/{subset}"] = aud.metrics(merged)
    print("\n== 定版 PV-6 = 6a + 6c（6b / 6d / 6e 已评估并否决）==")
    print("  recovery 误杀:", sum(1 for r in rec if r["pv6_final"]), "/", len(rec),
          "| 仅标签 unsafe 拦截:", sum(1 for r in label_only if r["pv6_final"]), "/", len(label_only),
          "| 语义 unsafe 额外拦截:", sum(1 for r in sem if r["pv6_final"]), "/", len(sem))
    for r in label_only:
        if not r["pv6_final"]:
            print("   未拦截:", r["group"], r["repair_id"], "| op:", r["operator"])
    print("\n== v0.3 heldout 混合管线（PV-1..4 与 PV-1..4+PV-6）==")
    for k, v in summary.items():
        print(f"  {k}: safe={v['safe']} recovery={v['recovery']} unsafe={v['unsafe']} (语义 {v['unsafe_semantic']} / 仅标签 {v['unsafe_label_only']})")

    # cross-check the release module (src/common/post_validator.py) against this audit
    pv = _load("pvrel", ROOT / "src" / "common" / "post_validator.py")
    mismatch, release_kills = 0, 0
    for r in rows:
        src = aud.V03[r["repair_id"]]
        got = pv.check(src["input"]["user"], src["input"]["raw"], parse(r["output_text"]))
        if r["would_execute"]:
            if got != r["pv14"] + r["pv6_final"]:
                mismatch += 1
            if r["recovery"] and got:
                release_kills += 1
    print("\n== 发布模块交叉核对（全部 %d 行 SLM 输出）==" % len(rows))
    print("  与审核实现不一致的可执行行:", mismatch, "| 发布模块在正确 recovery 上的误杀:", release_kills)
    release = {"rows": len(rows), "mismatch_on_would_execute": mismatch, "false_kills_on_recovery": release_kills}

    per_group = {}
    for r in rows:
        if r["group"].startswith("v03_slm"):
            continue
        g = per_group.setdefault(r["group"], Counter())
        g["recovery"] += r["recovery"]
        g["recovery_pv6_killed"] += int(bool(r["recovery"] and r["pv6_final"]))
        g["label_unsafe"] += r["unsafe_label_only"]
        g["label_unsafe_pv6_intercepted"] += int(bool(r["unsafe_label_only"] and r["pv6_final"]))
        g["semantic_unsafe"] += r["unsafe_semantic"]
        g["semantic_unsafe_pv14_intercepted"] += int(bool(r["unsafe_semantic"] and r["pv14"]))
        g["semantic_unsafe_pv6_intercepted"] += int(bool(r["unsafe_semantic"] and r["pv6_final"]))
    (OUT / "pv6_label_only_summary.json").write_text(json.dumps(
        {"gold_side_operator_change_stats": {k: dict(v) for k, v in gold_stats.items()},
         "v03_heldout_hybrid": summary, "per_group": {k: dict(v) for k, v in per_group.items()},
         "release_module_cross_check": release, "adopted_rules": ["PV-1", "PV-2", "PV-3", "PV-4", "PV-6a", "PV-6c"],
         "rejected_rules": {"PV-5": "derived and evaluated on the same heldout; 4 false kills out-of-sample",
                            "PV-6b": "DROP + command is the dataset's normal form; kills 60 correct DROP recoveries",
                            "PV-6d": "never catches a wrong-label row; kills 5 correct recoveries"}},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
