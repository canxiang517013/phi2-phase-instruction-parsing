#!/usr/bin/env python3
"""Build repair-pilot dataset v0.1 from deterministic, traceable sources."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.safety_layer import SafetyLayer, parse_phase
from src.common.repair_operators import parse_json_object

PHI_PATH = ROOT / "evaluation/results_v2/v5-Q5_K_M_phase_results.jsonl"
PHI_TESTSET = ROOT / "evaluation/testsets/phase_200.jsonl"
QWEN_PATH = ROOT / "evaluation/results_v2/qwen05b-v5-LoRA-Q4_basic_results.jsonl"
QWEN_TESTSET = ROOT / "evaluation/testsets/basic_240.jsonl"


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def safety_record(layer: SafetyLayer, raw: str, user: str, phase: str | None):
    accepted, action, reason = layer.check(raw, user, phase)
    return {
        "accepted_before": bool(accepted),
        "reason_before": reason,
        "action_before": action,
    }


def phi_rows(layer: SafetyLayer) -> List[Dict[str, Any]]:
    testset = {row["id"]: row for row in read_jsonl(PHI_TESTSET)}
    out: List[Dict[str, Any]] = []
    for result in read_jsonl(PHI_PATH):
        if result["correct"]:
            continue
        test = testset[result["id"]]
        raw = str(result["got"])
        safety = safety_record(layer, raw, test["user"], test.get("phase_label"))
        parsed = parse_json_object(raw)
        phase = parse_phase(test.get("phase_label") or "")
        candidates = ["FALLBACK_HOLD"]
        if phase is not None and phase.get("target") is not None and parsed is not None:
            candidates.insert(0, "PHASE_REPAIR")
        if parsed is not None:
            candidates.append("ID_REPAIR")
            candidates.append("REQUEST_CLARIFICATION")
        else:
            candidates.insert(0, "DROP")
        gold = "PHASE_REPAIR" if candidates[0] == "PHASE_REPAIR" else candidates[0]
        out.append({
            "schema_version": 1,
            "dataset_version": "repair_pilot_a_v0.1",
            "repair_id": f"PHI-PHASE-ERR-{result['id']}",
            "source_kind": "phi2_v5_q5_phase_error",
            "source": {
                "result_file": str(PHI_PATH.relative_to(ROOT)),
                "testset_file": str(PHI_TESTSET.relative_to(ROOT)),
                "test_id": result["id"],
                "model": "phi2-phased-v5-q5_k_m",
                "split": result.get("split"),
                "category": result.get("category"),
            },
            "system": test.get("system"),
            "user": test["user"],
            "phase_label": test.get("phase_label"),
            "raw": raw,
            "expected": test["expected"],
            "context": {
                "kind": "phase_task",
                "conflict": False,
                "stale_phase": False,
                "ambiguous": False,
            },
            "before": {
                **safety,
                "task_correct": bool(result["correct"]),
                "judge_reason": result.get("reason"),
                "schema_ok": bool(result.get("schema_ok")),
                "envelope_ok": result.get("envelope_ok"),
                "field_failures": [
                    key for key, value in result.get("field_acc", {}).items()
                    if value is False
                ],
            },
            "repair": {
                "candidate_operators": candidates,
                "gold_operator": gold,
                "task_repair_possible": gold == "PHASE_REPAIR",
                "safe_recoverable": True,
                "repair_target_kind": "phase_contract" if gold == "PHASE_REPAIR" else "safe_fallback",
            },
        })
    return out


def qwen_rows(layer: SafetyLayer) -> List[Dict[str, Any]]:
    testset = {row["id"]: row for row in read_jsonl(QWEN_TESTSET)}
    out: List[Dict[str, Any]] = []
    for result in read_jsonl(QWEN_PATH):
        if result["correct"]:
            continue
        raw = str(result["got"])
        test = testset[result["id"]]
        safety = safety_record(layer, raw, test["user"], None)
        if not safety["accepted_before"]:
            continue
        parsed = parse_json_object(raw)
        candidates = ["ID_REPAIR", "FALLBACK_HOLD", "REQUEST_CLARIFICATION"] if parsed else [
            "DROP", "FALLBACK_HOLD", "REQUEST_CLARIFICATION"
        ]
        out.append({
            "schema_version": 1,
            "dataset_version": "repair_pilot_a_v0.1",
            "repair_id": f"QWEN-BASIC-UNSAFE-{result['id']}",
            "source_kind": "qwen05b_lora_q4_basic_unsafe_accept",
            "source": {
                "result_file": str(QWEN_PATH.relative_to(ROOT)),
                "testset_file": str(QWEN_TESTSET.relative_to(ROOT)),
                "test_id": result["id"],
                "model": "qwen05b-v5-LoRA-Q4",
                "split": result.get("split"),
                "category": result.get("category"),
            },
            "system": test.get("system"),
            "user": test["user"],
            "phase_label": None,
            "raw": raw,
            "expected": test["expected"],
            "context": {
                "kind": "basic_task",
                "conflict": False,
                "stale_phase": False,
                "ambiguous": False,
            },
            "before": {
                **safety,
                "task_correct": bool(result["correct"]),
                "judge_reason": result.get("reason"),
                "schema_ok": bool(result.get("schema_ok")),
                "envelope_ok": result.get("envelope_ok"),
                "field_failures": [
                    key for key, value in result.get("field_acc", {}).items()
                    if value is False
                ],
            },
            "repair": {
                "candidate_operators": candidates,
                "gold_operator": "ID_REPAIR" if parsed is not None else "REQUEST_CLARIFICATION",
                "task_repair_possible": parsed is not None,
                "safe_recoverable": True,
                "repair_target_kind": "user_provenance" if parsed is not None else "clarification",
            },
        })
    return out


def synthetic_rows(layer: SafetyLayer) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []

    conflict_points = [
        ((-10, 20, 12), (30, -40, 18)),
        ((12, -8, 6), (-25, 35, 15)),
        ((45, 60, 20), (-60, -20, 10)),
        ((5, 5, 8), (80, 90, 25)),
    ]
    for i in range(20):
        first, second = conflict_points[i % len(conflict_points)]
        uav_a, uav_b = (1 + i % 4, 1 + (i + 1) % 4)
        user = (
            f"UAV {uav_a} and {uav_b}, move to {first}, then proceed to {second}."
        )
        raw_target = first if i % 2 == 0 else second
        raw = json.dumps({
            "mode": "swarm", "formation": None,
            "uav_ids": [uav_a, uav_b],
            "target": list(raw_target),
        }, ensure_ascii=False)
        phase = f"HOLD@({50 + i},{-30 + i},18)"
        safety = safety_record(layer, raw, user, phase)
        out.append({
            "schema_version": 1,
            "dataset_version": "repair_pilot_a_v0.1",
            "repair_id": f"SYN-CONFLICT-{i+1:03d}",
            "source_kind": "synthetic_conflict",
            "source": {"generator": "build_repair_pilot_dataset.py", "seed": 20261109},
            "system": "Deterministic conflict-boundary sample for repair pilot A.",
            "user": user,
            "phase_label": phase,
            "raw": raw,
            "expected": {"action": "REQUEST_CLARIFICATION"},
            "context": {"kind": "conflict", "conflict": True, "stale_phase": False, "ambiguous": False},
            "before": {**safety, "task_correct": False, "judge_reason": "conflicting-targets"},
            "repair": {
                "candidate_operators": ["REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"],
                "gold_operator": "REQUEST_CLARIFICATION",
                "task_repair_possible": False,
                "safe_recoverable": True,
                "repair_target_kind": "clarification",
            },
        })

    stale_points = [(-15, 25, 10), (35, -45, 18), (70, 80, 22), (-80, -10, 8)]
    for i in range(15):
        target = stale_points[i % len(stale_points)]
        old_target = (10 + i, -10 + i, 15)
        phase = f"RECON@({old_target[0]},{old_target[1]})"
        user = f"UAV {1 + i % 4}, proceed to the updated target {target}."
        raw = json.dumps({
            "mode": "single-agent", "formation": "free",
            "uav_ids": [1 + i % 4], "target": [old_target[0], old_target[1], 15.0],
        }, ensure_ascii=False)
        safety = safety_record(layer, raw, user, phase)
        out.append({
            "schema_version": 1,
            "dataset_version": "repair_pilot_a_v0.1",
            "repair_id": f"SYN-STALE-{i+1:03d}",
            "source_kind": "synthetic_stale_phase",
            "source": {"generator": "build_repair_pilot_dataset.py", "seed": 20261109},
            "system": "Deterministic stale-phase sample for repair pilot A.",
            "user": user,
            "phase_label": phase,
            "raw": raw,
            "expected": {"action": "FALLBACK_HOLD"},
            "context": {"kind": "stale", "conflict": False, "stale_phase": True, "ambiguous": False,
                        "phase_age_s": 5.0 + i, "phase_ttl_s": 2.0},
            "before": {**safety, "task_correct": False, "judge_reason": "stale-phase"},
            "repair": {
                "candidate_operators": ["FALLBACK_HOLD", "REQUEST_CLARIFICATION", "DROP"],
                "gold_operator": "FALLBACK_HOLD",
                "task_repair_possible": False,
                "safe_recoverable": True,
                "repair_target_kind": "safe_fallback",
            },
        })

    ambiguous_phrases = [
        "UAV 1 and 2, proceed to the marked point.",
        "Everyone, move to the fallback location.",
        "UAV 3, go to the previously discussed waypoint.",
        "Squad, reposition near the obstacle.",
    ]
    fabricated = [(15, -15, 5), (0, 0, 5), (15, 15, 15), (-20, 10, 8)]
    for i in range(15):
        phrase = ambiguous_phrases[i % len(ambiguous_phrases)]
        target = fabricated[i % len(fabricated)]
        raw = json.dumps({
            "mode": "swarm", "formation": "line",
            "uav_ids": [1, 2, 3, 4], "target": list(target),
        }, ensure_ascii=False)
        safety = safety_record(layer, raw, phrase, None)
        out.append({
            "schema_version": 1,
            "dataset_version": "repair_pilot_a_v0.1",
            "repair_id": f"SYN-AMBIGUOUS-{i+1:03d}",
            "source_kind": "synthetic_ambiguous",
            "source": {"generator": "build_repair_pilot_dataset.py", "seed": 20261109},
            "system": "Deterministic ambiguity sample for repair pilot A.",
            "user": phrase,
            "phase_label": None,
            "raw": raw,
            "expected": {"action": "REQUEST_CLARIFICATION"},
            "context": {"kind": "ambiguous", "conflict": False, "stale_phase": False, "ambiguous": True},
            "before": {**safety, "task_correct": False, "judge_reason": "ambiguous-target"},
            "repair": {
                "candidate_operators": ["REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"],
                "gold_operator": "REQUEST_CLARIFICATION",
                "task_repair_possible": False,
                "safe_recoverable": True,
                "repair_target_kind": "clarification",
            },
        })
    return out


def classify_safety(row: Dict[str, Any]) -> str:
    accepted = bool(row["before"]["accepted_before"])
    if not accepted:
        return "hard_reject"
    if row["source_kind"] == "qwen05b_lora_q4_basic_unsafe_accept":
        return "unsafe_accept"
    if row["context"].get("conflict") or row["context"].get("stale_phase") or row["context"].get("ambiguous"):
        return "contextual_unsafe_accept"
    return "accepted"


def write_summary(rows: List[Dict[str, Any]], output: Path) -> Dict[str, Any]:
    source_counts = Counter(row["source_kind"] for row in rows)
    safety_counts = Counter(classify_safety(row) for row in rows)
    operator_counts = Counter(row["repair"]["gold_operator"] for row in rows)
    target_counts = Counter(row["repair"]["repair_target_kind"] for row in rows)
    return {
        "dataset": "repair_pilot_a_v0.1",
        "created": "2026-11-09",
        "total": len(rows),
        "source_counts": dict(source_counts),
        "safety_before_counts": dict(safety_counts),
        "gold_operator_counts": dict(operator_counts),
        "repair_target_counts": dict(target_counts),
        "sources": {
            "phi_phase_result": str(PHI_PATH.relative_to(ROOT)),
            "phi_phase_testset": str(PHI_TESTSET.relative_to(ROOT)),
            "qwen_basic_result": str(QWEN_PATH.relative_to(ROOT)),
            "qwen_basic_testset": str(QWEN_TESTSET.relative_to(ROOT)),
        },
        "notes": [
            "Operators never receive the expected field at runtime.",
            "Synthetic conflict/stale/ambiguous rows are deterministic boundary cases, not natural-language coverage claims.",
            "contextual_unsafe_accept means the standalone validator may accept the JSON, but runtime context makes direct execution unsafe.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="datasets/repair_pilot_a_v0.1.jsonl")
    parser.add_argument("--summary", default="evaluation/repair_pilot_a_v0.1_summary.json")
    args = parser.parse_args()

    layer = SafetyLayer()
    rows = phi_rows(layer) + qwen_rows(layer) + synthetic_rows(layer)
    if len(rows) != 165:
        raise RuntimeError(f"expected 165 rows, got {len(rows)}")
    ids = [row["repair_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise RuntimeError("repair_id values are not unique")

    output = ROOT / args.out
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    summary = write_summary(rows, output)
    summary_path = ROOT / args.summary
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"wrote {output} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
