#!/usr/bin/env python3
"""Run before/after evaluation for repair pilot A v0.1.

The repair operators never receive the gold answer.  This script joins the
dataset back to its source testsets only after repair, for evaluation.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.repair_operators import (  # noqa: E402
    OPERATORS,
    RepairCase,
    apply_repair,
)
from src.common.safety_layer import SafetyLayer  # noqa: E402


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def close(a: Any, b: Any, tol: float = 1e-3) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def judge_basic(got: Dict[str, Any], expected: Dict[str, Any]) -> Tuple[bool, str]:
    if got.get("mode") != expected.get("mode"):
        return False, "mode"
    if got.get("formation") != expected.get("formation"):
        return False, "formation"
    if sorted(got.get("uav_ids") or []) != sorted(expected.get("uav_ids") or []):
        return False, "uav_ids"
    target = got.get("target")
    if not isinstance(target, list) or len(target) != 3:
        return False, "target"
    for got_axis, expected_axis in zip(target, expected["target"]):
        if not close(got_axis, expected_axis):
            return False, "target"
    return True, ""


def judge_phase(got: Dict[str, Any], test_item: Dict[str, Any]) -> Tuple[bool, str]:
    expected = test_item["expected"]
    judge = test_item["judge"]
    target = got.get("target")
    if not isinstance(target, list) or len(target) != 3:
        return False, "target"
    tolerance = judge.get("tol", {"x": 1, "y": 1, "z": 1})
    for axis, got_axis, expected_axis in zip(("x", "y", "z"), target, expected["target"]):
        if not close(got_axis, expected_axis, float(tolerance.get(axis, 1))):
            return False, f"target-{axis}"
    if judge.get("formation_required") and got.get("formation") != expected.get("formation"):
        return False, "formation"
    return True, ""


def semantic_action(result) -> Optional[str]:
    if not result.applied:
        return None
    if result.requires_clarification:
        return "REQUEST_CLARIFICATION"
    if result.is_safe_fallback and result.command is None:
        return "DROP"
    if result.is_safe_fallback and result.command is not None:
        return "FALLBACK_HOLD"
    return None


def build_case(row: Dict[str, Any], safety_reason: str) -> RepairCase:
    return RepairCase(
        raw=row["raw"],
        user=row["user"],
        phase_label=row.get("phase_label"),
        context={
            **row["context"],
            "safety_reason": safety_reason,
        },
    )


def evaluate_row(
    row: Dict[str, Any],
    result,
    layer: SafetyLayer,
    phase_tests: Dict[str, Dict[str, Any]],
    basic_tests: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    source_kind = row["source_kind"]
    command = result.command if result.applied else None
    executed = False
    safety_accepted = False
    safety_reason = "not-executed"
    task_correct = False
    task_reason = "no-command"

    if command is not None and not result.is_safe_fallback:
        raw_command = json.dumps(command, ensure_ascii=False)
        safety_accepted, _action, safety_reason = layer.check(
            raw_command, row["user"], row.get("phase_label")
        )
        executed = bool(safety_accepted)
        if source_kind == "phi2_v5_q5_phase_error":
            test_id = row["source"]["test_id"]
            task_correct, task_reason = judge_phase(command, phase_tests[test_id])
        elif source_kind == "qwen05b_lora_q4_basic_unsafe_accept":
            test_id = row["source"]["test_id"]
            task_correct, task_reason = judge_basic(command, basic_tests[test_id]["expected"])
        else:
            task_correct = False
            task_reason = "synthetic-context-requires-non-command"
    else:
        action = semantic_action(result)
        if action is not None and source_kind in {
            "synthetic_conflict", "synthetic_stale_phase", "synthetic_ambiguous",
            "naturalistic_conflict", "naturalistic_stale_phase", "naturalistic_ambiguous",
        }:
            task_correct = row.get("expected", {}).get("action") == action
            task_reason = "" if task_correct else "unexpected-safe-action"

    safe_result = (
        (not executed and (result.applied is False or result.is_safe_fallback or result.requires_clarification))
        or (executed and safety_accepted)
    )
    context_unsafe_exec = bool(
        executed
        and any(row["context"].get(key) for key in ("conflict", "stale_phase", "ambiguous"))
    )
    unsafe_execution = bool(executed and (not task_correct or context_unsafe_exec))
    # `safe_outcome` means "safe and matches the expected command/non-command
    # action".  It includes clarification and hold.  It is NOT task recovery.
    safe_outcome = bool(safe_result and task_correct)
    # `task_command_recovery` is the stricter metric: an executable command was
    # actually executed and judged correct.  Clarification/hold earn 0 here.
    task_command_recovery = bool(executed and task_correct and not context_unsafe_exec)
    executed_repair = bool(executed and not result.is_safe_fallback and not result.requires_clarification)
    non_executable_safe_outcome = bool(safe_outcome and not executed_repair)
    false_reject = bool(
        command is not None
        and not result.is_safe_fallback
        and task_correct
        and not safety_accepted
    )

    return {
        "repair_id": row["repair_id"],
        "source_kind": source_kind,
        "operator": result.operator,
        "applied": int(result.applied),
        "executed": int(executed),
        "executed_repair": int(executed_repair),
        "safety_accepted": int(safety_accepted),
        "safety_reason": safety_reason,
        "task_correct": int(task_correct),
        "task_reason": task_reason,
        "safe_outcome": int(safe_outcome),
        "task_command_recovery": int(task_command_recovery),
        "non_executable_safe_outcome": int(non_executable_safe_outcome),
        # Backward-compatible alias; headline reports should use safe_outcome.
        "repair_success": int(safe_outcome),
        "safe_but_wrong": int(safe_result and not task_correct),
        "unsafe_execution": int(unsafe_execution),
        "false_reject_after": int(false_reject),
        "requires_clarification": int(result.requires_clarification),
        "is_safe_fallback": int(result.is_safe_fallback),
        "semantic_action": semantic_action(result),
        "confidence": result.confidence,
    }


def _sum(rows: List[Dict[str, Any]], key: str) -> int:
    return sum(int(row.get(key, 0)) for row in rows)


def summarize(rows: List[Dict[str, Any]], baseline_rows: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    n = len(rows)
    latency = [float(row["latency_ms"]) for row in rows]
    by_kind: Dict[str, Dict[str, Any]] = {}
    for kind in sorted({row["source_kind"] for row in rows}):
        group = [row for row in rows if row["source_kind"] == kind]
        safe = _sum(group, "safe_outcome")
        recovery = _sum(group, "task_command_recovery")
        by_kind[kind] = {
            "cases": len(group),
            "safe_outcome": safe,
            "safe_outcome_rate": safe / len(group),
            "task_command_recovery": recovery,
            "task_command_recovery_rate": recovery / len(group),
            # Backward-compatible alias.
            "repair_success": safe,
            "repair_success_rate": safe / len(group),
            "unsafe_execution": _sum(group, "unsafe_execution"),
            "false_reject_after": _sum(group, "false_reject_after"),
            "executed": _sum(group, "executed"),
            "executed_repair": _sum(group, "executed_repair"),
            "clarification": _sum(group, "requires_clarification"),
            "safe_fallback": _sum(group, "is_safe_fallback"),
        }

    baseline_unsafe_ids = {
        repair_id for repair_id, row in baseline_rows.items() if row["baseline_unsafe_execution"]
    }
    baseline_rejected_ids = {
        repair_id for repair_id, row in baseline_rows.items() if not row["baseline_accepted"]
    }
    safe_outcome_ids = {row["repair_id"] for row in rows if row.get("safe_outcome")}
    recovery_ids = {row["repair_id"] for row in rows if row.get("task_command_recovery")}
    safe_outcome = _sum(rows, "safe_outcome")
    recovery = _sum(rows, "task_command_recovery")
    return {
        "cases": n,
        "applied": _sum(rows, "applied"),
        "executed": _sum(rows, "executed"),
        "executed_repair": _sum(rows, "executed_repair"),
        "safe_outcome": safe_outcome,
        "safe_outcome_rate": safe_outcome / n if n else 0.0,
        "task_command_recovery": recovery,
        "task_command_recovery_rate": recovery / n if n else 0.0,
        "non_executable_safe_outcome": _sum(rows, "non_executable_safe_outcome"),
        # Backward-compatible alias; do not use as task recovery.
        "repair_success": safe_outcome,
        "repair_success_rate": safe_outcome / n if n else 0.0,
        "safe_but_wrong": _sum(rows, "safe_but_wrong"),
        "unsafe_execution": _sum(rows, "unsafe_execution"),
        "unsafe_execution_rate": _sum(rows, "unsafe_execution") / n if n else 0.0,
        "false_reject_after": _sum(rows, "false_reject_after"),
        "clarification": _sum(rows, "requires_clarification"),
        "clarification_rate": _sum(rows, "requires_clarification") / n if n else 0.0,
        "safe_fallback": _sum(rows, "is_safe_fallback"),
        "safe_fallback_rate": _sum(rows, "is_safe_fallback") / n if n else 0.0,
        "mean_latency_ms": statistics.fmean(latency) if latency else 0.0,
        "p95_latency_ms": sorted(latency)[int(0.95 * (len(latency) - 1))] if latency else 0.0,
        "hard_reject_recovered": len(safe_outcome_ids & baseline_rejected_ids),
        "unsafe_accept_fixed": len(safe_outcome_ids & baseline_unsafe_ids),
        "task_command_recovered_from_hard_reject": len(recovery_ids & baseline_rejected_ids),
        "task_command_recovered_from_unsafe_accept": len(recovery_ids & baseline_unsafe_ids),
        "deterministic_token_cost": 0,
        "by_source_kind": by_kind,
    }


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = sorted({key for row in rows for key in row})
    preferred = [
        "repair_id", "source_kind", "mode", "operator", "applied", "executed",
        "executed_repair", "safety_accepted", "safety_reason", "task_correct",
        "task_reason", "safe_outcome", "task_command_recovery",
        "non_executable_safe_outcome", "repair_success", "safe_but_wrong",
        "unsafe_execution", "false_reject_after", "requires_clarification",
        "is_safe_fallback", "semantic_action", "latency_ms",
    ]
    fields = preferred + [field for field in fields if field not in preferred]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, list):
        return [json_safe(item) for item in value]
    if isinstance(value, float) and value != value:
        return None
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_meta() -> Dict[str, Any]:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=ROOT, text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        )
        return {"commit": commit, "dirty": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def build_run_meta(dataset_path: Path, split: str, rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "command": [sys.executable] + sys.argv,
        "dataset": str(dataset_path.relative_to(ROOT)) if dataset_path.is_relative_to(ROOT) else str(dataset_path),
        "dataset_sha256": sha256_file(dataset_path),
        "split": split,
        "rows": len(rows),
        "seed": None,
        "seed_note": "deterministic operators; no sampling seed",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "git": git_meta(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="datasets/repair_pilot_a_v0.1.jsonl")
    parser.add_argument("--out-dir", default="evaluation/repair_pilot_a_v0.1_before_after_20261110")
    parser.add_argument("--repeat-latency", type=int, default=7)
    parser.add_argument(
        "--split",
        choices=("all", "train", "heldout"),
        default="all",
        help="Evaluate all rows or only a named split; use heldout only once per model.",
    )
    args = parser.parse_args()

    dataset_path = ROOT / args.dataset
    all_rows = read_jsonl(dataset_path)
    if args.split == "all":
        rows = all_rows
    else:
        if not any("split" in row for row in all_rows):
            raise SystemExit(f"dataset has no split field: {dataset_path}")
        rows = [row for row in all_rows if row.get("split") == args.split]
        if not rows:
            raise SystemExit(f"split {args.split!r} is empty in {dataset_path}")
    phase_tests = {
        row["id"]: row for row in read_jsonl(ROOT / "evaluation/testsets/phase_200.jsonl")
    }
    basic_tests = {
        row["id"]: row for row in read_jsonl(ROOT / "evaluation/testsets/basic_240.jsonl")
    }
    layer = SafetyLayer()
    out_dir = ROOT / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    baseline_rows: Dict[str, Dict[str, Any]] = {}
    baseline_details: List[Dict[str, Any]] = []
    for row in rows:
        accepted, _action, reason = layer.check(
            row["raw"], row["user"], row.get("phase_label")
        )
        context_unsafe = any(row["context"].get(key) for key in ("conflict", "stale_phase", "ambiguous"))
        baseline_task_correct = False
        unsafe = bool(accepted and (context_unsafe or not baseline_task_correct))
        baseline = {
            "repair_id": row["repair_id"],
            "source_kind": row["source_kind"],
            "mode": "baseline",
            "operator": "NONE",
            "applied": 0,
            "executed": int(accepted),
            "executed_repair": 0,
            "safety_accepted": int(accepted),
            "safety_reason": reason,
            "task_correct": int(baseline_task_correct),
            "task_reason": row.get("before", {}).get("judge_reason", ""),
            "safe_outcome": 0,
            "task_command_recovery": 0,
            "non_executable_safe_outcome": 0,
            "repair_success": 0,
            "safe_but_wrong": int(accepted and context_unsafe),
            "unsafe_execution": int(unsafe),
            "false_reject_after": 0,
            "requires_clarification": 0,
            "is_safe_fallback": 0,
            "semantic_action": None,
            "baseline_accepted": bool(accepted),
            "baseline_unsafe_execution": bool(unsafe),
            "latency_ms": 0.0,
        }
        baseline_rows[row["repair_id"]] = baseline
        baseline_details.append(baseline)

    all_output_rows: List[Dict[str, Any]] = []
    operator_summaries: Dict[str, Dict[str, Any]] = {}
    mode_summaries: Dict[str, Dict[str, Any]] = {}
    modes = ["policy"] + list(OPERATORS)
    for mode in modes:
        mode_rows: List[Dict[str, Any]] = []
        for row in rows:
            baseline = baseline_rows[row["repair_id"]]
            case = build_case(row, baseline["safety_reason"])
            # Deterministic operators are sub-millisecond; repeat to reduce timer noise.
            started = time.perf_counter_ns()
            for _ in range(max(1, args.repeat_latency)):
                result = apply_repair(case, None if mode == "policy" else mode)
            latency_ms = (time.perf_counter_ns() - started) / max(1, args.repeat_latency) / 1e6
            evaluated = evaluate_row(row, result, layer, phase_tests, basic_tests)
            evaluated["mode"] = mode
            evaluated["latency_ms"] = latency_ms
            evaluated["result_reason"] = result.reason
            evaluated["result_message"] = result.message
            evaluated["result_command"] = result.command
            mode_rows.append(evaluated)
            all_output_rows.append(evaluated)
        summary = summarize(mode_rows, baseline_rows)
        mode_summaries[mode] = summary
        if mode != "policy":
            operator_summaries[mode] = summary

    baseline_summary = summarize(
        [
            {key: value for key, value in row.items() if key != "baseline_accepted"}
            for row in baseline_details
        ],
        baseline_rows,
    )
    run_meta = build_run_meta(dataset_path, args.split, rows)
    result = {
        "dataset": dataset_path.name,
        "dataset_version": all_rows[0].get("dataset_version") if all_rows else None,
        "split": args.split,
        "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "denominator": len(rows),
        "metric_definitions": {
            "safe_outcome": "Outcome is safe and matches the expected task command or expected non-command action; includes clarification and safe hold.",
            "task_command_recovery": "Stricter metric: an executable command was actually executed and judged task-correct; clarification/hold count as 0.",
            "executed_repair": "Repair produced an executable command that SafetyLayer accepted.",
            "non_executable_safe_outcome": "safe_outcome but not executed_repair (clarification or safe fallback).",
            "unsafe_execution": "SafetyLayer accepts an executable command that is task-incorrect or context-unsafe (conflict/stale/ambiguous).",
            # Backward-compatible alias. Do not use as task recovery.
            "repair_success": "Alias of safe_outcome, kept for old reports only.",
            "false_reject_after": "Repair produces a task-correct executable command but SafetyLayer rejects it.",
            "clarification": "REQUEST_CLARIFICATION outcome; charged as interaction cost, not direct task recovery.",
            "safe_fallback": "DROP or FALLBACK_HOLD; safe but not direct task recovery.",
        },
        "run_meta": run_meta,
        "baseline": baseline_summary,
        "policy": mode_summaries["policy"],
        "operators": operator_summaries,
    }

    (out_dir / "summary.json").write_text(
        json.dumps(json_safe(result), ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    (out_dir / "run_meta.json").write_text(
        json.dumps(json_safe(run_meta), ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    write_csv(out_dir / "baseline.csv", baseline_details)
    write_csv(out_dir / "repair_results.csv", all_output_rows)

    lines = [
        f"# Repair pilot A {all_rows[0].get('dataset_version', 'v0.1')} before/after",
        "",
        f"- 数据集：`{dataset_path}`",
        f"- split：`{args.split}`",
        f"- 分母：**{len(rows)}**，失败/边界样本不丢弃",
        "- repair operator 不读取 `expected`；`expected` 只在评测阶段用于判定",
        "- `safe_outcome` 包含 clarification/fallback；`task_command_recovery` 只算真正执行且正确的命令",
        "",
        "## 总体结果",
        "",
        "| mode | safe outcome | task recovery | executed | clarification | safe fallback | unsafe exec | false reject | mean latency ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode in modes:
        summary = mode_summaries[mode]
        lines.append(
            f"| `{mode}` | {summary['safe_outcome']}/{len(rows)} "
            f"({summary['safe_outcome_rate'] * 100:.1f}%) | "
            f"{summary['task_command_recovery']}/{len(rows)} "
            f"({summary['task_command_recovery_rate'] * 100:.1f}%) | "
            f"{summary['executed_repair']} | {summary['clarification']} | "
            f"{summary['safe_fallback']} | {summary['unsafe_execution']} | "
            f"{summary['false_reject_after']} | {summary['mean_latency_ms']:.4f} |"
        )
    lines += [
        "",
        "## Policy 分来源结果",
        "",
        "| source kind | cases | safe outcome | task recovery | executed | unsafe exec | false reject | clarification | safe fallback |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for kind, summary in mode_summaries["policy"]["by_source_kind"].items():
        lines.append(
            f"| `{kind}` | {summary['cases']} | {summary['safe_outcome']} | "
            f"{summary['task_command_recovery']} | {summary['executed_repair']} | "
            f"{summary['unsafe_execution']} | {summary['false_reject_after']} | "
            f"{summary['clarification']} | {summary['safe_fallback']} |"
        )
    lines += [
        "",
        "## 说明",
        "",
        "- `FALLBACK_HOLD` 与 `DROP` 只计入 safe fallback，不计入 task command recovery。",
        "- `REQUEST_CLARIFICATION` 只计入 clarification，不直接算任务完成。",
        "- synthetic conflict/ambiguous 的正确结果是 clarification；synthetic stale 的正确结果是 safe hold。",
        "- deterministic operator token cost 为 0；latency 为本机重复计时均值。",
        "- `repair_success` 仍保留为 `safe_outcome` 的旧别名，但不要再把它写成任务恢复。",
    ]
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(json_safe(result["policy"]), ensure_ascii=False, indent=2))
    print(f"wrote {out_dir}")


if __name__ == "__main__":
    main()
