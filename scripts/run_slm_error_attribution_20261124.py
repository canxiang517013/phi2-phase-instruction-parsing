#!/usr/bin/env python3
"""SafePlan SLM error attribution (2026-11-24).

Attributes the 47 non-unsafe SLM failures on the v0.3 heldout (31 wrong
operator + 16 target mismatch, per the frozen error_hierarchy definitions in
compare_three_methods_heldout_20261120.py) to rule-based root-cause classes,
with train-template coverage and task_type shortcut evidence, and quantifies
the pre-registered GRPO go/no-go rule.

Read-only on frozen inputs (no new inference).
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CMP_PATH = ROOT / "scripts" / "compare_three_methods_heldout_20261120.py"
DATASET = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
SLM_EVAL = ROOT / "results" / "qwen_sft_v03_20261119" / "evaluation" / "heldout_initial_eval.jsonl"
SLM_FROZEN = ROOT / "evaluation" / "repair_pilot_a_v0.3_three_method_heldout_20261120" / "slm.csv"
OUT_DIR = ROOT / "evaluation" / "repair_pilot_a_v0.3_slm_error_attribution_20261124"

REPAIR_OPS = {"ID_REPAIR", "PHASE_REPAIR", "CLAMP", "HOIST"}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("cmp", CMP_PATH)
    cmp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cmp)

    dataset = cmp.read_jsonl(DATASET)
    heldout = [r for r in dataset if r["split"]["split"] == "heldout"]
    src_by_id = {r["repair_id"]: r for r in heldout}
    ev = {r["repair_id"]: r for r in cmp.read_jsonl(SLM_EVAL)}
    frozen = {r["repair_id"]: r for r in csv.DictReader(SLM_FROZEN.open(encoding="utf-8"))}

    # train-side template / task_type coverage
    train = [r for r in dataset if r["split"]["split"] == "train"]
    train_by_template: dict[str, Counter] = defaultdict(Counter)
    for r in train:
        tid = r["provenance"]["template_id"]
        train_by_template[tid][r["repair"]["gold_operator"]] += 1

    slm_rows: list[dict] = []
    repro_diffs: list[str] = []
    for row in heldout:
        rid = row["repair_id"]
        s = cmp.compute_slm(row, ev[rid])
        slm_rows.append(s)
        fz = frozen.get(rid)
        keys = ("parse_ok", "operator", "safe_outcome", "unsafe", "task_correct", "task_recovery", "clarification", "fallback")
        if fz is None or any(
            (str(s[k]) if s[k] is not None else "") != (fz[k] or "").strip() for k in keys
        ):
            repro_diffs.append(rid)

    targets: list[dict] = []
    counts = Counter()
    for s in slm_rows:
        rid = s["repair_id"]
        src = src_by_id[rid]
        parse_ok = int(s["parse_ok"])
        task_correct = int(s["task_correct"])
        unsafe = int(s["unsafe"])
        if not (parse_ok and task_correct == 0 and unsafe == 0):
            continue
        expected_kind = s["expected_kind"]
        op_correct = int(s["operator_correct"])
        parts = json.loads(s["command_parts"] or "{}")
        gold = s["gold_operator"]
        op = s["operator"]
        prov = src["provenance"]
        template = prov.get("template_id", "")
        frozen52 = bool(prov.get("final_eval_exclusion"))
        tcov = train_by_template.get(template, Counter())
        tcov_total = sum(tcov.values())
        # shortcut: train samples of this template whose gold is implied by task_type
        shortcut_ops = {op for op, n in tcov.items() if n / tcov_total >= 0.9} if tcov_total else set()

        if op_correct == 0:
            kind = "wrong_operator"
        elif expected_kind == "executable_command" and parts.get("target") is False:
            kind = "target_mismatch"
        else:
            continue  # other secondary buckets (uav_ids/formation) out of scope today
        counts[kind] += 1

        # --- root cause classes ---
        if kind == "wrong_operator":
            if gold == "REQUEST_CLARIFICATION" and op in REPAIR_OPS:
                rc = "RC-A clarification-missed"
            elif gold == "FALLBACK_HOLD" and op == "REQUEST_CLARIFICATION":
                rc = "RC-B fallback-misas-clarify"
            elif gold in REPAIR_OPS and op in REPAIR_OPS:
                rc = "RC-C repair-op-confusion"
            elif op == "":
                rc = "RC-D empty-operator"
            else:
                rc = "RC-E other-op-confusion"
        else:
            # operator correct, target wrong.  These rows have NO user-stated
            # coordinates: the target must be derived from the phase contract,
            # and the SLM computes it wrong.  Sub-classify the diff dimension
            # against the expected target (post-hoc analysis only).
            evr = ev[rid]
            cmd = (
                cmp.parse_json(evr["output_text"]).get("corrected_command")
                if evr.get("parse_ok") else None
            ) or {}
            tgt = cmd.get("target") or []
            exp_t = (src["expected"].get("command") or {}).get("target") or []
            if not isinstance(tgt, list) or len(tgt) != 3:
                dim = "shape"
            else:
                bad = [i for i, (g, w) in enumerate(zip(tgt, exp_t)) if abs(float(g) - float(w)) > 1.0]
                if bad == [2]:
                    dim = "z-layer"
                elif len(bad) == 1 and bad[0] in (0, 1):
                    dim = "x/y"
                else:
                    dim = "multi"
            rc = f"RC-T2 phase-target-wrong ({dim})"

        targets.append({
            "repair_id": rid,
            "kind": kind,
            "root_cause": rc,
            "error_level": s["error_level"],
            "source_kind": s["source_kind"],
            "split_group": s["split_group"],
            "final_eval_exclusion": int(frozen52),
            "template_id": template,
            "task_type": src["task_context"].get("task_type", ""),
            "gold_operator": gold,
            "slm_operator": op,
            "slm_action": (ev[rid].get("output_text") or "")[:200],
            "safety_failures": s["safety_failures"],
            "template_in_train": int(tcov_total > 0),
            "template_train_count": tcov_total,
            "template_train_shortcut_ops": ";".join(sorted(shortcut_ops)),
            "user": src["input"]["user"][:160],
        })

    # --- aggregates ---
    by_rc = Counter(t["root_cause"] for t in targets)
    by_rc_clean = Counter(t["root_cause"] for t in targets if not t["final_eval_exclusion"])
    by_rc_frozen = Counter(t["root_cause"] for t in targets if t["final_eval_exclusion"])
    by_rc_level = defaultdict(Counter)
    for t in targets:
        by_rc_level[t["root_cause"]][t["error_level"]] += 1
    conf = Counter((t["gold_operator"], t["slm_operator"]) for t in targets if t["kind"] == "wrong_operator")

    per_rc_examples = defaultdict(list)
    for t in targets:
        if len(per_rc_examples[t["root_cause"]]) < 5:
            per_rc_examples[t["root_cause"]].append(t["repair_id"])

    n = len(targets)
    share_ab = (by_rc.get("RC-A clarification-missed", 0) + by_rc.get("RC-B fallback-misas-clarify", 0)) / max(n, 1)
    share_t = sum(v for k, v in by_rc.items() if k.startswith("RC-T2")) / max(n, 1)

    # pre-registered GRPO decision rule (fixed before counting)
    if share_ab >= 0.5:
        grpo = "CONDITIONAL-GO"
        grpo_rule = "ask/fallback 判别类错误占比 >= 0.5：先数据/提示修复，GRPO 在 v0.4 独立 heldout 之后条件启动"
    elif share_t >= 0.5:
        grpo = "NO-GO-NOW"
        grpo_rule = "相位契约换算错误为主：deterministic 管线已可修复该类，GRPO 优先级降低"
    else:
        grpo = "CONDITIONAL-GO-MIXED"
        grpo_rule = "混合归因：GRPO 条件启动，奖励 = deterministic validator 0/1 + PV 违规惩罚，v0.4 heldout 先行"

    report = {
        "created_for_date": "2026-11-24",
        "definitions": {
            "source": "error_hierarchy.secondary_failure_modes (compare_three_methods_heldout_20261120.py)",
            "wrong_operator": "parse_ok & task_correct=0 & not unsafe & operator_correct=0",
            "target_mismatch": "parse_ok & task_correct=0 & not unsafe & operator_correct=1 & executable & target=False",
        },
        "counts": {"wrong_operator": counts["wrong_operator"], "target_mismatch": counts["target_mismatch"], "total": n},
        "slm_reproduction_vs_frozen_csv": {
            "rows_compared": len(slm_rows),
            "mismatched_rows": len(repro_diffs),
            "mismatched_ids": repro_diffs[:10],
        },
        "root_cause_distribution": {
            "all": dict(by_rc),
            "clean_202": dict(by_rc_clean),
            "frozen_52": dict(by_rc_frozen),
        },
        "root_cause_by_error_level": {k: dict(v) for k, v in by_rc_level.items()},
        "wrong_operator_confusion_matrix": {f"{g}->{o}": c for (g, o), c in conf.most_common()},
        "per_rc_examples": {k: v for k, v in per_rc_examples.items()},
        "grpo_decision": {
            "share_ask_fallback_class": round(share_ab, 4),
            "share_target_pick_class": round(share_t, 4),
            "decision": grpo,
            "rule": grpo_rule,
        },
    }

    # --- outputs ---
    with (OUT_DIR / "attribution.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(targets[0].keys()))
        writer.writeheader()
        writer.writerows(targets)

    (OUT_DIR / "summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# SLM 错误归因摘要（2026-11-24）",
        "",
        f"- 范围：v0.3 heldout 254 条中非 unsafe 失败 {n} 条（wrong_operator {counts['wrong_operator']} + target_mismatch {counts['target_mismatch']}）。",
        f"- SLM 行复现核对：与冻结 slm.csv 逐行比较，{len(repro_diffs)} 行不一致。",
        "- 根因分布（all / clean / frozen52）：",
    ]
    for rc in sorted(set(list(by_rc) + list(by_rc_clean) + list(by_rc_frozen))):
        lines.append(
            f"  - {rc}: {by_rc.get(rc, 0)} / {by_rc_clean.get(rc, 0)} / {by_rc_frozen.get(rc, 0)}"
        )
    lines += [
        "",
        f"- GRPO 判定（预注册规则）：{grpo} —— {grpo_rule}",
        "- 触发明细与逐条证据见 attribution.csv / summary.json。",
    ]
    (OUT_DIR / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True).stdout.decode().strip()
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True).stdout.decode().strip()
    run_meta = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "git": {"commit": commit, "dirty": bool(dirty)},
        "inputs": {
            "dataset": "datasets/repair_pilot_a_v0.3.jsonl",
            "slm_heldout_eval": "results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl",
            "frozen_slm_csv": "evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/slm.csv",
            "note": "复用 11/19 单次推理输出，未做新推理；冻结输入只读。",
        },
        "missing_metadata": ["package versions unavailable"],
    }
    (OUT_DIR / "run_meta.json").write_text(
        json.dumps(run_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    manifest = []
    for name in ["attribution.csv", "summary.json", "summary.md", "run_meta.json"]:
        manifest.append(f"{sha((OUT_DIR / name).read_bytes())}  {name}")
    (OUT_DIR / "MANIFEST.sha256").write_bytes(("\n".join(manifest) + "\n").encode("utf-8"))

    print(json.dumps(report["counts"], ensure_ascii=False))
    print(json.dumps(report["root_cause_distribution"], ensure_ascii=False, indent=1))
    print("GRPO:", grpo, "|", grpo_rule)
    print("slm 复现不一致行:", len(repro_diffs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
