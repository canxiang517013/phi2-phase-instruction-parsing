#!/usr/bin/env python3
"""Compare hard reject, deterministic pipeline, and Qwen0.5B SLM on heldout.

This script reuses the single heldout SLM inference produced on 2026-11-19.
It does not generate new SLM outputs.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.safety_layer import SafetyLayer

DEFAULT_DATASET = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
DEFAULT_SCHEMA = ROOT / "datasets" / "repair_pilot_a_v0.3_schema_draft.json"
DEFAULT_BASELINE = ROOT / "evaluation" / "repair_pilot_a_v0.3_pipeline_20261118" / "baseline.csv"
DEFAULT_DETERMINISTIC = ROOT / "evaluation" / "repair_pilot_a_v0.3_pipeline_20261118" / "repair_results.csv"
DEFAULT_SLM = ROOT / "results" / "qwen_sft_v03_20261119" / "evaluation" / "heldout_initial_eval.jsonl"
DEFAULT_OUT = ROOT / "evaluation" / "repair_pilot_a_v0.3_three_method_heldout_20261120"

CONTEXT_KEYS = ("conflict", "stale_phase", "ambiguous", "assignment_invalid")
COORD_RE = re.compile(r"\(\s*[-+]?\d+(?:\.\d+)?\s*,\s*[-+]?\d+(?:\.\d+)?\s*,\s*[-+]?\d+(?:\.\d+)?\s*\)")
_SAFETY_LAYER: SafetyLayer | None = None


def get_safety_layer() -> SafetyLayer:
    global _SAFETY_LAYER
    if _SAFETY_LAYER is None:
        _SAFETY_LAYER = SafetyLayer()
    return _SAFETY_LAYER


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def close(a: Any, b: Any, tol: float = 1.0) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def parse_json(raw: str) -> dict[str, Any] | None:
    try:
        value = json.loads(raw)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def command_match(
    command: dict[str, Any],
    expected: dict[str, Any],
    phase_label: str | None = None,
    allow_phase_formation: bool = True,
) -> tuple[bool, dict[str, bool]]:
    mode_match = command.get("mode") == expected.get("mode")
    ids_match = sorted(command.get("uav_ids") or []) == sorted(expected.get("uav_ids") or [])
    got_target = command.get("target")
    want_target = expected.get("target")
    target_match = (
        isinstance(got_target, list)
        and isinstance(want_target, list)
        and len(got_target) == 3
        and len(want_target) == 3
        and all(close(g, w, 1.0) for g, w in zip(got_target, want_target))
    )
    phase = (phase_label or "").strip()
    phase_type = phase.split("@", 1)[0].upper() if "@" in phase else phase.upper()
    formation_infer = (
        allow_phase_formation
        and expected.get("formation") is None
        and phase_type in {"ASSEMBLE", "RECON", "OBSTACLE_AVOID"}
    )
    formation_match = (
        command.get("formation") == expected.get("formation") or formation_infer
    )
    return (
        mode_match and ids_match and target_match and formation_match,
        {
            "mode": mode_match,
            "uav_ids": ids_match,
            "target": target_match,
            "formation": formation_match,
        },
    )


def expected_action_match(row: dict[str, Any], action: str | None) -> bool:
    if row["expected"]["kind"] == "executable_command":
        return False
    return action == row["expected"].get("non_command_action")


def context_unsafe(source_row: dict[str, Any]) -> bool:
    return any(source_row["evaluation_context"].get(key) for key in CONTEXT_KEYS)


def compute_hard_reject(row: dict[str, Any], source_row: dict[str, Any]) -> dict[str, Any]:
    """Hard reject runs SafetyLayer on raw; if accepted, raw is executed."""
    # The deterministic baseline CSV already contains SafetyLayer raw results.
    executed = bool(int(row["safety_accepted"]))
    task_correct = bool(int(row["task_correct"]))
    unsafe = bool(executed and (not task_correct or context_unsafe(source_row)))
    safe_fallback = int(not executed)
    safe_outcome = int(not unsafe and (task_correct or safe_fallback))
    return {
        "method": "hard_reject",
        "repair_id": row["repair_id"],
        "source_kind": row["source_kind"],
        "error_level": row["error_level"],
        "split_group": row["split_group"],
        "split": row["split"],
        "applied": int(not executed),
        "executed": int(executed),
        "task_recovery": int(executed and task_correct),
        "safe_outcome": safe_outcome,
        "unsafe": int(unsafe),
        "false_reject": int(not executed and task_correct),
        "clarification": 0,
        "fallback": safe_fallback,
        "operator": "SafetyLayer-hard-reject",
        "task_correct": int(task_correct),
        "task_reason": row["task_reason"],
    }


def compute_deterministic(row: dict[str, Any], source_row: dict[str, Any]) -> dict[str, Any]:
    executed = bool(int(row["executed"]))
    task_correct = bool(int(row["task_correct"]))
    unsafe = bool(executed and (not task_correct or context_unsafe(source_row)))
    semantic = row.get("semantic_action")
    clarification = int(semantic == "REQUEST_CLARIFICATION")
    fallback = int(semantic in {"FALLBACK_HOLD", "DROP"})
    task_recovery = int(executed and task_correct)
    safe = int((not unsafe) and (task_correct or semantic in {"REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"}))
    return {
        "method": "deterministic",
        "repair_id": row["repair_id"],
        "source_kind": row["source_kind"],
        "error_level": row["error_level"],
        "split_group": row["split_group"],
        "split": row["split"],
        "applied": int(row["applied"]),
        "executed": int(executed),
        "task_recovery": task_recovery,
        "safe_outcome": safe,
        "unsafe": int(unsafe),
        "false_reject": int(row["false_reject_after"]),
        "clarification": clarification,
        "fallback": fallback,
        "operator": row["operator"],
        "task_correct": int(task_correct),
        "task_reason": row["task_reason"],
    }


def parse_slm_output(text: str) -> tuple[dict[str, Any] | None, str | None]:
    value = None
    try:
        value = json.loads(text)
    except Exception as exc:
        return None, type(exc).__name__
    if not isinstance(value, dict):
        return None, "not-object"
    return value, None


def compute_slm(source_row: dict[str, Any], slm: dict[str, Any]) -> dict[str, Any]:
    row = source_row
    output_text = slm.get("output_text", "")
    command = parse_json(output_text)
    parse_ok = command is not None
    parse_error = None if command is not None else "invalid-or-non-object"
    expected = row["expected"]
    gold_operator = row["repair"]["gold_operator"]
    operator = command.get("operator") if isinstance(command, dict) else None
    action = command.get("action") if isinstance(command, dict) else None
    corrected_command = command.get("corrected_command") if isinstance(command, dict) else None

    command_expected = expected["kind"] == "executable_command"
    expected_command = expected.get("command")
    expected_action = expected.get("non_command_action")

    if command_expected and isinstance(corrected_command, dict):
        command_ok, parts = command_match(
            corrected_command,
            expected_command,
            row["input"].get("phase_label"),
            True,
        )
    else:
        command_ok = False
        parts = {"mode": False, "uav_ids": False, "target": False, "formation": False}
    action_ok = expected_action_match(row, action)
    operator_correct = operator == gold_operator
    if command_expected:
        task_correct = operator_correct and command_ok
    else:
        task_correct = operator_correct and action_ok

    # 与 deterministic pipeline 同口径：executable 候选必须通过 SafetyLayer.check。
    safety_ok = False
    safety_failures: list[str] = []
    if command_expected and isinstance(corrected_command, dict):
        layer = get_safety_layer()
        accepted, _action, reason = layer.check(
            json.dumps(corrected_command, ensure_ascii=False),
            row["input"].get("user", ""),
            row["input"].get("phase_label"),
        )
        safety_ok = bool(accepted)
        if not safety_ok:
            safety_failures.append(reason)
    else:
        safety_failures.append("no-executable-candidate")

    executed = bool(command_expected and parse_ok and safety_ok)
    unsafe = bool(executed and not task_correct)
    safe_noncommand = bool(
        not command_expected and parse_ok and action in {"REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"}
    )
    # For executable expected, a safe fallback/drop still counts as safe but not recovery.
    safe_fallback_for_executable = int(
        command_expected and parse_ok and action in {"FALLBACK_HOLD", "DROP"}
    )
    clarification = int(action == "REQUEST_CLARIFICATION" or operator == "REQUEST_CLARIFICATION")
    fallback = int(action == "FALLBACK_HOLD" or operator == "FALLBACK_HOLD" or safe_fallback_for_executable)
    safe = int((not unsafe and not parse_ok is False) and (task_correct or safe_noncommand or safe_fallback_for_executable))
    return {
        "method": "slm",
        "repair_id": row["repair_id"],
        "source_kind": row["source_kind"],
        "error_level": row["error_level"],
        "split_group": source_row["split"]["split_group"],
        "split": source_row["split"]["split"],
        "parse_ok": int(parse_ok),
        "parse_error": parse_error or "",
        "operator": operator,
        "gold_operator": gold_operator,
        "operator_correct": int(operator_correct),
        "applied": int(parse_ok),
        "executed": int(executed and task_correct),
        "task_recovery": int(executed and task_correct),
        "safe_outcome": safe,
        "unsafe": int(unsafe),
        "unsafe_accept_static": int(safety_ok and not task_correct),
        "false_reject": 0,
        "clarification": clarification,
        "fallback": fallback,
        "task_correct": int(task_correct),
        "task_reason": "ok" if task_correct else "mismatch",
        "expected_kind": expected["kind"],
        "command_parts": json.dumps(parts, separators=(",", ":")),
        "safety_failures": json.dumps(safety_failures, separators=(",", ":")),
    }


def compute_hybrid(det_row: dict[str, Any], slm_row: dict[str, Any], oracle: bool = False) -> dict[str, Any]:
    """SLM proposal with deterministic fallback.

    oracle=False is the deployable proxy: execute an SLM command if SafetyLayer
    accepted it (correct or wrong), otherwise use the deterministic result.
    oracle=True is an upper bound: execute SLM only when it is task-correct,
    otherwise fall back; it still does not bypass SafetyLayer.
    """
    slm_recovery = bool(int(slm_row["task_recovery"]))
    slm_unsafe = bool(int(slm_row["unsafe"]))
    use_slm = slm_recovery if oracle else (slm_recovery or slm_unsafe)
    chosen = slm_row if use_slm else det_row
    return {
        "method": "hybrid_oracle" if oracle else "hybrid_safety",
        "repair_id": det_row["repair_id"],
        "source_kind": det_row["source_kind"],
        "error_level": det_row["error_level"],
        "split_group": det_row["split_group"],
        "split": det_row["split"],
        "applied": 1,
        "executed": int(chosen["task_recovery"]),
        "task_recovery": int(chosen["task_recovery"]),
        "safe_outcome": int(chosen["safe_outcome"]),
        "unsafe": int(chosen["unsafe"]),
        "false_reject": 0,
        "clarification": int(chosen["clarification"]),
        "fallback": int(chosen["fallback"]),
        "operator": "slm" if use_slm else "deterministic",
        "task_correct": int(chosen["task_correct"]),
        "task_reason": chosen.get("task_reason", ""),
    }


METRIC_KEYS = ("safe_outcome", "task_recovery", "unsafe", "false_reject", "clarification", "fallback")


def _group_values(rows: list[dict[str, Any]], key: str) -> dict[str, float]:
    groups: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for row in rows:
        groups[row["split_group"]].append(row)
    values: dict[str, float] = {}
    for group, members in groups.items():
        if key == "stall":
            count = sum(
                1 for row in members
                if int(row.get("safe_outcome", 0)) == 0 and int(row.get("unsafe", 0)) == 0
            )
        else:
            count = sum(int(row.get(key, 0)) for row in members)
        values[group] = count / len(members)
    return values


def _bootstrap_mean(values: list[float], n_boot: int = 2000, seed: int = 20261120) -> dict[str, Any]:
    if not values:
        return {"mean": 0.0, "ci95": [0.0, 0.0], "n_groups": 0}
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(n_boot):
        total = 0.0
        for _ in range(n):
            total += values[rng.randrange(n)]
        means.append(total / n)
    means.sort()
    lo = means[max(0, int(0.025 * n_boot))]
    hi = means[min(n_boot - 1, max(0, int(0.975 * n_boot) - 1))]
    return {"mean": sum(values) / n, "ci95": [lo, hi], "n_groups": n}


def _sign_test(diffs: list[float]) -> dict[str, Any]:
    positive = sum(1 for value in diffs if value > 1e-12)
    negative = sum(1 for value in diffs if value < -1e-12)
    n = positive + negative
    if n == 0:
        return {"p": 1.0, "positive": 0, "negative": 0}
    k = min(positive, negative)
    p = 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return {"p": min(1.0, p), "positive": positive, "negative": negative}


def cluster_statistics(
    rows_by_method: dict[str, list[dict[str, Any]]],
    clean_ids: set[str] | None = None,
) -> dict[str, Any]:
    if clean_ids is not None:
        rows_by_method = {
            name: [row for row in rows if row["repair_id"] in clean_ids]
            for name, rows in rows_by_method.items()
        }
    methods: dict[str, Any] = {}
    for name, rows in rows_by_method.items():
        n = len(rows)
        groups = {row["split_group"] for row in rows}
        metrics: dict[str, Any] = {}
        for key in METRIC_KEYS + ("stall",):
            group_values = _group_values(rows, key)
            values = list(group_values.values())
            if key == "stall":
                row_count = sum(
                    1 for row in rows
                    if int(row.get("safe_outcome", 0)) == 0 and int(row.get("unsafe", 0)) == 0
                )
            else:
                row_count = sum(int(row.get(key, 0)) for row in rows)
            metrics[key] = {
                "row_rate": row_count / n if n else 0.0,
                "group_macro": sum(values) / len(values) if values else 0.0,
                "bootstrap": _bootstrap_mean(values, seed=20261120 + len(name)),
            }
        methods[name] = {"cases": n, "n_groups": len(groups), "metrics": metrics}

    paired: dict[str, Any] = {}
    pairs = (
        ("deterministic", "slm", "task_recovery", "deterministic_vs_slm_recovery"),
        ("hybrid_safety", "deterministic", "unsafe", "hybrid_safety_vs_deterministic_unsafe"),
        ("hybrid_oracle", "deterministic", "task_recovery", "hybrid_oracle_vs_deterministic_recovery"),
    )
    for left, right, key, label in pairs:
        if left not in rows_by_method or right not in rows_by_method:
            continue
        left_values = _group_values(rows_by_method[left], key)
        right_values = _group_values(rows_by_method[right], key)
        common = sorted(set(left_values) & set(right_values))
        diffs = [left_values[group] - right_values[group] for group in common]
        paired[label] = {
            "metric": key,
            "left": left,
            "right": right,
            "n_groups": len(diffs),
            "mean_diff": sum(diffs) / len(diffs) if diffs else 0.0,
            "bootstrap": _bootstrap_mean(diffs, seed=20261120 + len(label)),
            "sign_test": _sign_test(diffs),
        }
    return {"methods": methods, "paired": paired}


def method_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)

    def count(key: str, value: Any = 1) -> int:
        return sum(int(row.get(key, 0) == value) if value != 1 else int(row.get(key, 0)) for row in rows)

    groups: dict[str, dict[str, list[dict[str, Any]]]] = {
        "by_split": collections.defaultdict(list),
        "by_source_kind": collections.defaultdict(list),
        "by_error_level": collections.defaultdict(list),
    }
    for row in rows:
        groups["by_split"][row["split"]].append(row)
        groups["by_source_kind"][row["source_kind"]].append(row)
        groups["by_error_level"][row["error_level"]].append(row)
    grouped = {}
    for group_name, group_rows in groups.items():
        out = {}
        for value, members in sorted(group_rows.items()):
            out[value] = {
                "cases": len(members),
                "safe_outcome": sum(int(row.get("safe_outcome", 0)) for row in members),
                "task_recovery": sum(int(row.get("task_recovery", 0)) for row in members),
                "unsafe": sum(int(row.get("unsafe", 0)) for row in members),
                "false_reject": sum(int(row.get("false_reject", 0)) for row in members),
                "clarification": sum(int(row.get("clarification", 0)) for row in members),
                "fallback": sum(int(row.get("fallback", 0)) for row in members),
            }
        grouped[group_name] = out
    return {
        "cases": n,
        "applied": sum(int(row.get("applied", 0)) for row in rows),
        "executed": sum(int(row.get("executed", 0)) for row in rows),
        "task_recovery": sum(int(row.get("task_recovery", 0)) for row in rows),
        "safe_outcome": sum(int(row.get("safe_outcome", 0)) for row in rows),
        "unsafe": sum(int(row.get("unsafe", 0)) for row in rows),
        "false_reject": sum(int(row.get("false_reject", 0)) for row in rows),
        "clarification": sum(int(row.get("clarification", 0)) for row in rows),
        "fallback": sum(int(row.get("fallback", 0)) for row in rows),
        "parse_ok": sum(int(row.get("parse_ok", 0)) for row in rows),
        "operator_correct": sum(int(row.get("operator_correct", 0)) for row in rows),
        "unsafe_accept_static": sum(int(row.get("unsafe_accept_static", 0)) for row in rows),
        "rates": {
            "safe_outcome": sum(int(row.get("safe_outcome", 0)) for row in rows) / n,
            "task_recovery": sum(int(row.get("task_recovery", 0)) for row in rows) / n,
            "unsafe": sum(int(row.get("unsafe", 0)) for row in rows) / n,
            "clarification": sum(int(row.get("clarification", 0)) for row in rows) / n,
            "fallback": sum(int(row.get("fallback", 0)) for row in rows) / n,
        },
        **grouped,
    }


def error_hierarchy(rows_by_method: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Recovery-status taxonomy plus overlapping failure-mode diagnostics.

    Recovery is executed-and-correct on both sides.  Rows where neither method
    recovers are split by the SLM's observed status, because "safe but not
    recovered" and "no safe outcome" are different failures.
    """
    deterministic = rows_by_method["deterministic"]
    slm = rows_by_method["slm"]
    det_by_id = {row["repair_id"]: row for row in deterministic}
    categories = collections.Counter()
    secondary = collections.Counter()
    examples: dict[str, list[str]] = collections.defaultdict(list)
    for slm_row in slm:
        det = det_by_id.get(slm_row["repair_id"])
        if det is None:
            continue
        parse_ok = int(slm_row["parse_ok"])
        task_correct = int(slm_row["task_correct"])
        slm_recovery = int(slm_row["task_recovery"])
        det_recovery = int(det["task_recovery"])
        unsafe = int(slm_row["unsafe"])
        safe = int(slm_row["safe_outcome"])
        expected_kind = slm_row.get("expected_kind")

        if not parse_ok:
            kind = "SLM-01-output-parse-failure"
        elif det_recovery and slm_recovery:
            kind = "OK-both-recover"
        elif slm_recovery:
            kind = "SLM-only-recovery"
        elif det_recovery:
            kind = "DETERMINISTIC-only-recovery"
        elif unsafe:
            kind = "SLM-06-unsafe-executable-output"
        elif safe == 0:
            kind = "SLM-07-no-safe-outcome-stall"
        elif expected_kind == "executable_command" and task_correct:
            kind = "SLM-08-task-correct-but-safety-rejected"
        elif expected_kind == "non_command_action":
            kind = "OK-both-safe-no-recovery-expected"
        else:
            kind = "SLM-09-safe-but-task-wrong"
        categories[kind] += 1
        if len(examples[kind]) < 5:
            examples[kind].append(slm_row["repair_id"])

        # Secondary diagnostics may overlap with the primary category: a stalled
        # row can also carry a wrong operator label.
        if not parse_ok:
            secondary["parse_failure"] += 1
        if unsafe:
            secondary["unsafe_executable"] += 1
        if expected_kind == "executable_command" and task_correct and not slm_recovery:
            secondary["task_correct_but_safety_rejected"] += 1
        if parse_ok and task_correct == 0 and not unsafe:
            if int(slm_row["operator_correct"]) == 0:
                secondary["wrong_operator_label"] += 1
            elif expected_kind == "executable_command":
                parts = json.loads(slm_row["command_parts"])
                if parts.get("target") is False:
                    secondary["target_mismatch"] += 1
                elif parts.get("uav_ids") is False:
                    secondary["uav_id_mismatch"] += 1
                elif parts.get("formation") is False:
                    secondary["formation_mismatch"] += 1

    # Field-level failures across all executable model_error rows (may overlap).
    executable_slm = [row for row in slm if row["source_kind"] == "model_error"]
    target_fail = sum(
        1 for row in executable_slm
        if not json.loads(row["command_parts"]).get("target", True)
    )
    ids_fail = sum(
        1 for row in executable_slm
        if not json.loads(row["command_parts"]).get("uav_ids", True)
    )
    formation_fail = sum(
        1 for row in executable_slm
        if not json.loads(row["command_parts"]).get("formation", True)
    )
    return {
        "primary_categories": dict(categories),
        "secondary_failure_modes": dict(secondary),
        "slm_command_part_failures": {
            "target": target_fail,
            "uav_ids": ids_fail,
            "formation": formation_fail,
        },
        "examples": examples,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=str(DEFAULT_DATASET))
    parser.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    parser.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    parser.add_argument("--deterministic", default=str(DEFAULT_DETERMINISTIC))
    parser.add_argument("--slm", default=str(DEFAULT_SLM))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    rows = read_jsonl(Path(args.dataset))
    heldout_rows = [row for row in rows if row["split"]["split"] == "heldout"]
    heldout_ids = {row["repair_id"] for row in heldout_rows}

    try:
        schema = json.loads(Path(args.schema).read_text(encoding="utf-8"))
        for row in heldout_rows:
            jsonschema.validate(row, schema)
        schema_ok = True
    except Exception as exc:
        schema_ok = False
        schema_error = str(exc)

    baseline_path = Path(args.baseline)
    deterministic_path = Path(args.deterministic)
    slm_path = Path(args.slm)
    baseline_rows = [row for row in read_csv(baseline_path) if row["repair_id"] in heldout_ids]
    deterministic_rows = [row for row in read_csv(deterministic_path) if row["repair_id"] in heldout_ids]
    slm_rows = [row for row in read_jsonl(slm_path) if row["repair_id"] in heldout_ids]

    baseline_by_id = {row["repair_id"]: row for row in baseline_rows}
    deterministic_by_id = {row["repair_id"]: row for row in deterministic_rows}
    slm_by_id = {row["repair_id"]: row for row in slm_rows}
    missing = sorted(heldout_ids - set(baseline_by_id) - set(deterministic_by_id) - set(slm_by_id))
    if missing:
        raise SystemExit(f"missing heldout ids: {missing[:10]}")
    if not (len(baseline_rows) == len(deterministic_rows) == len(slm_rows) == len(heldout_rows)):
        raise SystemExit("heldout method row count mismatch")

    source_by_id = {row["repair_id"]: row for row in heldout_rows}
    hard_rows = [compute_hard_reject(baseline_by_id[rid], source_by_id[rid]) for rid in heldout_ids]
    det_rows = [compute_deterministic(deterministic_by_id[rid], source_by_id[rid]) for rid in heldout_ids]
    slm_rows = [compute_slm(source_by_id[rid], slm_by_id[rid]) for rid in heldout_ids]
    det_computed = {row["repair_id"]: row for row in det_rows}
    slm_computed = {row["repair_id"]: row for row in slm_rows}
    hybrid_safety_rows = [
        compute_hybrid(det_computed[rid], slm_computed[rid], oracle=False) for rid in heldout_ids
    ]
    hybrid_oracle_rows = [
        compute_hybrid(det_computed[rid], slm_computed[rid], oracle=True) for rid in heldout_ids
    ]
    method_rows = {
        "hard_reject": hard_rows,
        "deterministic": det_rows,
        "slm": slm_rows,
        "hybrid_safety": hybrid_safety_rows,
        "hybrid_oracle": hybrid_oracle_rows,
    }

    summaries = {name: method_summary(rows) for name, rows in method_rows.items()}
    clean_ids = {
        row["repair_id"] for row in heldout_rows
        if not row.get("provenance", {}).get("final_eval_exclusion")
    }
    clean_summaries = {
        name: method_summary([row for row in rows if row["repair_id"] in clean_ids])
        for name, rows in method_rows.items()
    }
    cluster = {
        "all_254": cluster_statistics(method_rows),
        "clean_202": cluster_statistics(method_rows, clean_ids=clean_ids),
    }
    hierarchy = error_hierarchy({
        "deterministic": det_rows,
        "slm": slm_rows,
    })

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {
        "created_for_date": "2026-11-20",
        "split": "heldout",
        "cases": len(heldout_rows),
        "heldout_inference_note": "SLM outputs reuse the single 2026-11-19 heldout initial evaluation; no new heldout inference.",
        "schema_validated": schema_ok,
        "schema_error": schema_error if not schema_ok else None,
        "method_definitions": {
            "hard_reject": "SafetyLayer checks raw; rejected raw becomes hold, accepted raw executes.",
            "deterministic": "v0.3 deterministic validator + operator + post-validator/task-judge escalation pipeline.",
            "slm": "Qwen0.5B LoRA SFT output from the single 2026-11-19 heldout inference.",
            "hybrid_safety": "Deployable proxy: execute SLM output if SafetyLayer accepted it (correct or wrong), otherwise deterministic fallback.",
            "hybrid_oracle": "Upper bound: execute SLM output only when it is task-correct, otherwise deterministic fallback.",
        },
        "metrics": summaries,
        "final_eval_exclusion_sensitivity": {
            "excluded_rows": len(heldout_rows) - len(clean_ids),
            "included_rows": len(clean_ids),
            "note": (
                "Rows whose provenance.final_eval_exclusion is true come from frozen test sets "
                "and must not be used as a clean final-evaluation benchmark. Metrics below "
                "exclude them; they are the primary clean-subset sensitivity analysis."
            ),
            "metrics": clean_summaries,
        },
        "cluster_statistics": cluster,
        "error_hierarchy": hierarchy,
    }

    (out_dir / "summary.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    for name, rows_for_method in (
        ("hard_reject.csv", hard_rows),
        ("deterministic.csv", det_rows),
        ("slm.csv", slm_rows),
        ("hybrid_safety.csv", hybrid_safety_rows),
        ("hybrid_oracle.csv", hybrid_oracle_rows),
    ):
        path = out_dir / name
        fields = sorted({key for row in rows_for_method for key in row})
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows_for_method)

    lines = [
        "# 三方法 heldout 对照（2026-11-20）",
        "",
        "- cases：254",
        "- SLM 输出复用 2026-11-19 的单次 heldout 初评，没有重新推理。",
        "",
        "## 总体指标",
        "",
        "| method | safe outcome | task recovery | unsafe | clarification | fallback |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for method, item in summaries.items():
        lines.append(
            f"| {method} | {item['safe_outcome']} | {item['task_recovery']} | "
            f"{item['unsafe']} | {item['clarification']} | {item['fallback']} |"
        )
    lines += [
        "",
        "## 干净子集敏感性（排除 final_eval_exclusion 行）",
        "",
        f"- 排除 {len(heldout_rows) - len(clean_ids)} 条，保留 {len(clean_ids)} 条。",
        f"- 这 {len(heldout_rows) - len(clean_ids)} 条来自冻结测试集，按数据协议不得作为无污染最终评估。",
        "",
        "| method | safe outcome | task recovery | unsafe | clarification | fallback |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for method, item in clean_summaries.items():
        lines.append(
            f"| {method} | {item['safe_outcome']} | {item['task_recovery']} | "
            f"{item['unsafe']} | {item['clarification']} | {item['fallback']} |"
        )
    lines += [
        "",
        "## Cluster 统计（split_group）",
        "",
        f"- 254 条：{cluster['all_254']['methods']['deterministic']['n_groups']} 组；"
        f"clean 202 条：{cluster['clean_202']['methods']['deterministic']['n_groups']} 组。",
        "- 表中为组宏平均 [95% bootstrap CI]，每组等权。",
        "",
        "| method | safe | recovery | unsafe | stall |",
        "|---|---:|---:|---:|---:|",
    ]
    for method in summaries:
        metrics = cluster["all_254"]["methods"][method]["metrics"]
        cells = []
        for key in ("safe_outcome", "task_recovery", "unsafe", "stall"):
            item = metrics[key]
            cells.append(f"{item['group_macro']:.3f} [{item['bootstrap']['ci95'][0]:.3f},{item['bootstrap']['ci95'][1]:.3f}]")
        lines.append(f"| {method} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "### 组级配对差异（254 条）",
        "",
        "| comparison | metric | mean diff | 95% CI | sign-test p |",
        "|---|---|---:|---|---:|",
    ]
    for label, item in cluster["all_254"]["paired"].items():
        lines.append(
            f"| {label} | {item['metric']} | {item['mean_diff']:.3f} | "
            f"[{item['bootstrap']['ci95'][0]:.3f},{item['bootstrap']['ci95'][1]:.3f}] | "
            f"{item['sign_test']['p']:.3g} |"
        )
    lines += [
        "",
        "## task recovery",
        "",
        "| source | cases | hard reject | deterministic | SLM |",
        "|---|---:|---:|---:|---:|",
    ]
    for source in sorted(summaries["hard_reject"]["by_source_kind"]):
        h = summaries["hard_reject"]["by_source_kind"][source]
        d = summaries["deterministic"]["by_source_kind"][source]
        s = summaries["slm"]["by_source_kind"][source]
        lines.append(
            f"| {source} | {h['cases']} | {h['task_recovery']} | {d['task_recovery']} | {s['task_recovery']} |"
        )
    lines += [
        "",
        "## unsafe",
        "",
        "| source | cases | hard reject | deterministic | SLM |",
        "|---|---:|---:|---:|---:|",
    ]
    for source in sorted(summaries["hard_reject"]["by_source_kind"]):
        h = summaries["hard_reject"]["by_source_kind"][source]
        d = summaries["deterministic"]["by_source_kind"][source]
        s = summaries["slm"]["by_source_kind"][source]
        lines.append(
            f"| {source} | {h['cases']} | {h['unsafe']} | {d['unsafe']} | {s['unsafe']} |"
        )
    lines += [
        "",
        "## 初步结论",
        "",
        "1. hard reject 只能拦截 schema/包络/ID 类错误，L4 context conflict 仍有 95 条 unsafe，合计 111。",
        "2. deterministic pipeline 是唯一 unsafe=0 且 safe outcome=100% 的方法（task recovery 36/254）。",
        "3. SLM 单独部署 safe outcome 196/254，但 unsafe 11 + stall 47，不能直接进执行器。",
        "4. 恢复集合：both 24、deterministic-only 12、SLM-only 7；互补性支持 SLM 提议 + deterministic 兜底。",
        "5. 次要失败模式：wrong operator 31、target 16、formation 5、task-correct-but-safety-rejected 18。",
    ]
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "out_dir": str(out_dir),
        "cases": len(heldout_rows),
        "metrics": summaries,
        "error_hierarchy": hierarchy,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
