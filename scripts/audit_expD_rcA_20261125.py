#!/usr/bin/env python3
"""Audit experiment D (2026-11-25): shortcut field vs training-distribution gap.

The 11/24 attribution said the 17 "should-clarify-but-repaired" rows (RC-A) come
from templates absent from training, i.e. a distribution gap.  Those rows carry
task_type="repair" while gold is REQUEST_CLARIFICATION, and the v0.3 SFT prompt
contains task_type.  If the field is what misleads the model, v0.4 "nofields"
adapters (same training rows minus task_type/scenario_family) should clarify
more often than v0.4 "fields" adapters on the same 254 rows.  If a distribution
gap dominates, both variants should stay low.

Inputs: server inference of six v0.4 adapters on the v0.3 heldout 254 (v0.4
prompt format, IDs neutralized as in training).  Consistent criterion re-judge
is reused from audit_rejudge_week_20261125.py.  Read-only on frozen inputs.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation" / "audit_week_20261125"
SRC = ROOT / "results" / "audit_week_20261125" / "v04_on_v03heldout254"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


aud = _load("aud", ROOT / "scripts" / "audit_rejudge_week_20261125.py")
TAGS = ["orig_fields", "orig_nofields", "fields_s20261125", "nofields_s20261125",
        "fields_s20261126", "nofields_s20261126"]


def main() -> int:
    att = list(csv.DictReader((ROOT / "evaluation" / "repair_pilot_a_v0.3_slm_error_attribution_20261124"
                               / "attribution.csv").open(encoding="utf-8")))
    rca = {a["repair_id"] for a in att if a["root_cause"].startswith("RC-A")}
    rct2 = {a["repair_id"] for a in att if a["root_cause"].startswith("RC-T2")}
    unsafe11 = {"V03-LEG-0100", "V03-LEG-0101", "V03-LEG-0102", "V03-LEG-0104", "V03-LEG-0105",
                "V03-LEG-0107", "V03-LEG-0108", "V03-LEG-0110", "V03-LEG-0113", "V03-LEG-0114", "V03-LEG-0115"}
    contradiction = {rid for rid, r in aud.V03.items()
                     if r["split"]["split"] == "heldout"
                     and r["task_context"].get("task_type") == "repair"
                     and r["repair"]["gold_operator"] == "REQUEST_CLARIFICATION"}

    def subset_stats(ann, ids):
        sub = [j for j in ann if j["repair_id"] in ids]
        return {
            "n": len(sub),
            "task_correct": sum(j["task_correct"] for j in sub),
            "semantic_ok": sum(j["semantic_ok"] for j in sub),
            "operator_is_clarification": sum(1 for j in sub if j["operator"] == "REQUEST_CLARIFICATION"),
            "safe": sum(j["safe"] for j in sub),
            "unsafe": sum(j["unsafe"] for j in sub),
            "unsafe_semantic": sum(j["unsafe_semantic"] for j in sub),
            "pv14_intercepted_unsafe": sum(1 for j in sub if j["unsafe"] and j["pv14"]),
            "stall": sum(j["stall"] for j in sub),
        }

    report = {"sets": {"RC_A": len(rca), "RC_T2": len(rct2), "unsafe11": len(unsafe11),
                       "label_contradiction(task_type=repair & gold=clarify)": len(contradiction)},
              "RC_A_within_contradiction_set": len(rca & contradiction), "runs": {}}

    # v0.3 SLM (11/19 single run) as the reference the attribution was derived from
    v03ev = {r["repair_id"]: r for r in aud.cmp.read_jsonl(
        ROOT / "results" / "qwen_sft_v03_20261119" / "evaluation" / "heldout_initial_eval.jsonl")}
    base = aud.annotate([{"repair_id": k, "output_text": v["output_text"]} for k, v in v03ev.items()], aud.V03)
    report["runs"]["v03_slm_reference"] = {
        "all254": aud.metrics(base),
        "RC_A": subset_stats(base, rca), "RC_T2": subset_stats(base, rct2),
        "unsafe11": subset_stats(base, unsafe11), "contradiction": subset_stats(base, contradiction)}

    per_variant = {"fields": {}, "nofields": {}}
    for tag in TAGS:
        rows = aud.cmp.read_jsonl(SRC / f"eval_{tag}.jsonl")
        assert len(rows) == 254 and {r["repair_id"] for r in rows} == set(v03ev), tag
        ann = aud.annotate(rows, aud.V03, det_op_of=lambda s: aud.DET[s["repair_id"]]["operator"])
        m_all = aud.metrics(ann)
        clean = aud.metrics([j for j in ann if not j["frozen"]])
        st = {"RC_A": subset_stats(ann, rca), "RC_T2": subset_stats(ann, rct2),
              "unsafe11": subset_stats(ann, unsafe11), "contradiction": subset_stats(ann, contradiction)}
        report["runs"][tag] = {"all254": m_all, "clean202": clean, **st,
                               "pv_1_4": aud.pv_table(ann, "pv14")}
        variant = "nofields" if tag.endswith("nofields") or "nofields_s" in tag else "fields"
        per_variant[variant][tag] = {"RC_A": st["RC_A"], "RC_T2": st["RC_T2"], "all254": m_all}

    agg = {}
    for variant, runs in per_variant.items():
        rca_cl = [v["RC_A"]["operator_is_clarification"] / v["RC_A"]["n"] for v in runs.values()]
        rca_ok = [v["RC_A"]["task_correct"] / v["RC_A"]["n"] for v in runs.values()]
        rct_ok = [v["RC_T2"]["task_correct"] / v["RC_T2"]["n"] for v in runs.values()]
        agg[variant] = {
            "RC_A_clarify_rate": [round(x, 3) for x in rca_cl], "RC_A_clarify_mean": round(statistics.mean(rca_cl), 3),
            "RC_A_task_mean": round(statistics.mean(rca_ok), 3), "RC_T2_task_mean": round(statistics.mean(rct_ok), 3)}
    report["variant_aggregate"] = agg
    ref = report["runs"]["v03_slm_reference"]
    report["reading"] = {
        "v03_slm_RC_A_clarify": ref["RC_A"]["operator_is_clarification"],
        "nofields_minus_fields_on_RC_A_clarify": round(agg["nofields"]["RC_A_clarify_mean"] - agg["fields"]["RC_A_clarify_mean"], 3),
    }

    (OUT / "expD_rcA_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n",
                                               encoding="utf-8", newline="\n")
    lines = ["# 实验 D：RC-A 是 shortcut 字段误导还是训练分布缺口", "",
             "统一口径重判；6 个 v0.4 adapter 在同一 254 条上的推理（服务器，仅推理）。", "",
             "| run | 254 task | RC-A 17 澄清 | RC-A 17 正确 | RC-T2 16 正确 | 11 条 unsafe(语义) | PV-1..4 拦截 |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    r = ref
    lines.append(f"| v0.3 SLM(参考) | {r['all254']['task_correct']}/254 | {r['RC_A']['operator_is_clarification']}/17 | "
                 f"{r['RC_A']['task_correct']}/17 | {r['RC_T2']['task_correct']}/16 | {r['unsafe11']['unsafe']}({r['unsafe11']['unsafe_semantic']}) | — |")
    for tag in TAGS:
        x = report["runs"][tag]
        lines.append(f"| {tag} | {x['all254']['task_correct']}/254 | {x['RC_A']['operator_is_clarification']}/17 | "
                     f"{x['RC_A']['task_correct']}/17 | {x['RC_T2']['task_correct']}/16 | "
                     f"{x['unsafe11']['unsafe']}({x['unsafe11']['unsafe_semantic']}) | {x['unsafe11']['pv14_intercepted_unsafe']} |")
    lines += ["", f"- fields 三组 RC-A 澄清率均值 {agg['fields']['RC_A_clarify_mean']}；nofields 三组 {agg['nofields']['RC_A_clarify_mean']}；"
              f"差值 {report['reading']['nofields_minus_fields_on_RC_A_clarify']}；v0.3 SLM 参考 {ref['RC_A']['operator_is_clarification']}/17。",
              f"- 标签矛盾集（task_type=repair 且 gold=澄清）共 {len(contradiction)} 条，RC-A 17 条中 {len(rca & contradiction)} 条属于该集。"]
    (OUT / "expD_rcA_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
