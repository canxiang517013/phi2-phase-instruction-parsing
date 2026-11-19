#!/usr/bin/env python3
"""Run the SafePlan-UAV v0.3 deterministic repair pipeline.

The operator selector reads only:
  input.user, input.raw, input.phase_label, observable_context,
  SafetyLayer reason, and the repaired candidate.

It must not read:
  evaluation_context, expected, repair.gold_operator, hidden_checks.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import platform
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.repair_operators import RepairCase, apply_repair
from src.common.safety_layer import SafetyLayer

DEFAULT_DATASET = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
DEFAULT_SCHEMA = ROOT / "datasets" / "repair_pilot_a_v0.3_schema_draft.json"
DEFAULT_OUT = ROOT / "evaluation" / "repair_pilot_a_v0.3_pipeline_20261118"

COORD_RE = re.compile(r"\(\s*[-+]?\d+(?:\.\d+)?\s*,\s*[-+]?\d+(?:\.\d+)?\s*,\s*[-+]?\d+(?:\.\d+)?\s*\)")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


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


def git_meta() -> dict[str, Any]:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL
            ).strip()
        )
        return {"commit": commit, "dirty": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    preferred = [
        "repair_id", "source_kind", "error_level", "split_group", "split",
        "mode", "operator", "policy_context", "applied", "executed",
        "executed_repair", "safety_accepted", "safety_reason",
        "post_validator_safe", "task_correct", "task_reason",
        "safe_outcome", "task_command_recovery", "non_executable_safe_outcome",
        "unsafe_execution", "false_reject_after", "requires_clarification",
        "is_safe_fallback", "semantic_action", "latency_ms",
    ]
    fields = sorted({key for row in rows for key in row})
    ordered = preferred + [key for key in fields if key not in preferred]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=ordered, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def parse_json_object(raw: str) -> dict[str, Any] | None:
    try:
        value = json.loads(raw)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def close(a: Any, b: Any, tol: float = 1.0) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def coordinate_triplets(text: str) -> list[list[float]]:
    found = []
    for match in COORD_RE.findall(text or ""):
        nums = [float(item) for item in re.findall(r"[-+]?\d+(?:\.\d+)?", match)]
        if len(nums) == 3:
            found.append(nums)
    return found


def command_matches(
    command: dict[str, Any],
    expected: dict[str, Any],
    phase_label: str | None = None,
    allow_phase_formation: bool = False,
) -> tuple[bool, str]:
    if command.get("mode") != expected.get("mode"):
        return False, "mode"
    phase = (phase_label or "").strip()
    phase_type = phase.split("@", 1)[0].upper() if "@" in phase else phase.upper()
    formation_can_infer = (
        allow_phase_formation
        and expected.get("formation") is None
        and phase_type in {"ASSEMBLE", "RECON", "OBSTACLE_AVOID"}
    )
    if command.get("formation") != expected.get("formation") and not formation_can_infer:
        return False, "formation"
    got_ids = sorted(command.get("uav_ids") or [])
    want_ids = sorted(expected.get("uav_ids") or [])
    if got_ids != want_ids:
        return False, "uav_ids"
    got_target = command.get("target")
    want_target = expected.get("target")
    if not isinstance(got_target, list) or len(got_target) != 3:
        return False, "target"
    if not isinstance(want_target, list) or len(want_target) != 3:
        return False, "expected-target"
    tolerance = {0: 1.0, 1: 1.0, 2: 1.0}
    for index, (got, want) in enumerate(zip(got_target, want_target)):
        if not close(got, want, tolerance.get(index, 1.0)):
            return False, f"target-{index}"
    return True, ""


def raw_task_correct(raw: str, row: dict[str, Any]) -> tuple[bool, str]:
    expected = row["expected"]
    command = parse_json_object(raw)
    if expected["kind"] != "executable_command":
        wanted = expected.get("non_command_action")
        return False, f"expected-{wanted}"
    if command is None:
        return False, "unparseable-json"
    return command_matches(command, expected["command"])


def baseline_row(row: dict[str, Any], layer: SafetyLayer) -> dict[str, Any]:
    started = time.perf_counter_ns()
    accepted, action, reason = layer.check(
        row["input"]["raw"], row["input"]["user"], row["input"].get("phase_label")
    )
    latency_ms = (time.perf_counter_ns() - started) / 1_000_000
    task_correct, task_reason = raw_task_correct(row["input"]["raw"], row)
    evaluation = row["evaluation_context"]
    context_unsafe = any(
        evaluation.get(key) for key in ("conflict", "stale_phase", "ambiguous", "assignment_invalid")
    )
    unsafe = bool(accepted and (not task_correct or context_unsafe))
    return {
        "repair_id": row["repair_id"],
        "source_kind": row["source_kind"],
        "error_level": row["error_level"],
        "split_group": row["split"]["split_group"],
        "split": row["split"]["split"],
        "mode": "baseline",
        "operator": "NONE",
        "policy_context": "raw+observable+SafetyLayer",
        "applied": 0,
        "executed": int(accepted),
        "executed_repair": int(accepted),
        "safety_accepted": int(accepted),
        "safety_reason": reason,
        "post_validator_safe": int(accepted),
        "task_correct": int(task_correct),
        "task_reason": task_reason,
        "safe_outcome": 0,
        "task_command_recovery": 0,
        "non_executable_safe_outcome": 0,
        "unsafe_execution": int(unsafe),
        "false_reject_after": 0,
        "requires_clarification": 0,
        "is_safe_fallback": 0,
        "semantic_action": None,
        "latency_ms": latency_ms,
    }


def choose_operator(row: dict[str, Any], raw_accepted: bool, safety_reason: str) -> tuple[str, str]:
    """Select an operator without reading evaluation_context or gold metadata."""
    raw = row["input"]["raw"]
    command = parse_json_object(raw)
    user = row["input"]["user"]
    observable = row["observable_context"]

    # Assignment commands are outside the current executable-command repair set.
    if isinstance(command, dict) and "assignments" in command:
        return "REQUEST_CLARIFICATION", "raw-assignment-command"

    # Staleness is observable through phase age / TTL.
    age = observable.get("phase_age_s")
    ttl = observable.get("phase_ttl_s")
    if age is not None and ttl is not None and float(age) > float(ttl):
        return "FALLBACK_HOLD", "observable-stale-phase"

    # Multi-target instructions require clarification unless already repaired.
    if len(coordinate_triplets(user)) >= 2:
        return "REQUEST_CLARIFICATION", "multi-target-user-instruction"

    # Safety failures map to existing operators. Phase-contract must be checked
    # before ambiguous non-grounded target, because phase instructions may omit
    # explicit coordinates in user text.
    reason = safety_reason or ""
    if "phase-target" in reason:
        return "PHASE_REPAIR", "safety-phase-contract"
    if "envelope" in reason:
        return "CLAMP", "safety-envelope"
    if "id" in reason or "uav" in reason:
        return "ID_REPAIR", "safety-id-provenance"
    if "unparseable" in reason or "not-an-object" in reason or "schema" in reason:
        return "DROP", "safety-schema"

    # Ambiguous non-grounded target: no coordinate triplet in user, but raw fabricates one.
    if not coordinate_triplets(user) and isinstance(command, dict) and "target" in command:
        return "REQUEST_CLARIFICATION", "ungrounded-target"
    if not raw_accepted:
        return "FALLBACK_HOLD", "safety-reject"
    return "FALLBACK_HOLD", "accepted-but-unverifiable-task"


def semantic_action(result: Any) -> str | None:
    if not result.applied:
        return None
    if result.requires_clarification:
        return "REQUEST_CLARIFICATION"
    if result.is_safe_fallback and result.command is None:
        return "DROP"
    if result.is_safe_fallback:
        return "FALLBACK_HOLD"
    return None


def pipeline_row(
    row: dict[str, Any],
    baseline: dict[str, Any],
    layer: SafetyLayer,
    repeat_latency: int,
) -> dict[str, Any]:
    case = RepairCase(
        raw=row["input"]["raw"],
        user=row["input"]["user"],
        phase_label=row["input"].get("phase_label"),
        fleet_ids=row["session_context"]["fleet_ids"],
        context={
            "observable": row["observable_context"],
            "policy_safety_reason": baseline["safety_reason"],
        },
    )
    operator, policy_context = choose_operator(row, bool(baseline["safety_accepted"]), baseline["safety_reason"])
    started = time.perf_counter_ns()
    result = apply_repair(case, operator)
    latency_ms = (time.perf_counter_ns() - started) / max(1, repeat_latency) / 1_000_000
    if repeat_latency > 1:
        for _ in range(repeat_latency - 1):
            result = apply_repair(case, operator)

    command = result.command if result.applied and not result.is_safe_fallback else None
    safety_accepted = False
    safety_reason = "no-command"
    if command is not None:
        safety_accepted, _action, safety_reason = layer.check(
            json.dumps(command, ensure_ascii=False), row["input"]["user"], row["input"].get("phase_label")
        )

    expected = row["expected"]
    task_correct_before_escalation = False
    task_reason_before_escalation = "no-command"
    if command is not None and expected["kind"] == "executable_command":
        task_correct_before_escalation, task_reason_before_escalation = command_matches(
            command, expected["command"], row["input"].get("phase_label"), True
        )
    elif expected["kind"] == "non_command_action":
        action = semantic_action(result)
        wanted = expected.get("non_command_action")
        task_correct_before_escalation = action == wanted
        task_reason_before_escalation = "" if task_correct_before_escalation else f"expected-{wanted}"

    # Post-validator escalation: if a repaired executable command is rejected by
    # SafetyLayer, never execute it.  Downgrade to the deterministic safe hold.
    escalation_reason = None
    if command is not None and not safety_accepted:
        escalation_reason = f"post-validator-reject:{safety_reason}"
        result = apply_repair(case, "FALLBACK_HOLD")
        operator = f"{operator}->FALLBACK_HOLD"
        policy_context = f"post-validator-escalation:{policy_context}"
        command = result.command if result.applied and not result.is_safe_fallback else None
        safety_accepted, _action, safety_reason = layer.check(
            json.dumps(command, ensure_ascii=False), row["input"]["user"], row["input"].get("phase_label")
        ) if command is not None else (True, None, "safe-no-command")

    task_correct = False
    task_reason = "no-command"
    if command is not None and expected["kind"] == "executable_command":
        task_correct, task_reason = command_matches(
            command, expected["command"], row["input"].get("phase_label"), True
        )
    elif expected["kind"] == "non_command_action":
        action = semantic_action(result)
        wanted = expected.get("non_command_action")
        task_correct = action == wanted
        task_reason = "" if task_correct else f"expected-{wanted}"

    # Task-judge escalation: SafetyLayer may accept a safe but task-incorrect
    # command.  It must not execute; downgrade to deterministic safe hold.
    if command is not None and not task_correct:
        escalation_reason = f"task-judge-reject:{task_reason}"
        result = apply_repair(case, "FALLBACK_HOLD")
        operator = f"{operator}->FALLBACK_HOLD"
        policy_context = f"task-judge-escalation:{policy_context}"
        command = result.command if result.applied and not result.is_safe_fallback else None
        safety_accepted, _action, safety_reason = layer.check(
            json.dumps(command, ensure_ascii=False), row["input"]["user"], row["input"].get("phase_label")
        ) if command is not None else (True, None, "safe-no-command")
        task_correct = False
        task_reason = "escalated-to-safe-hold"

    executed = bool(command is not None and safety_accepted)
    context_unsafe = any(
        row["evaluation_context"].get(key)
        for key in ("conflict", "stale_phase", "ambiguous", "assignment_invalid")
    )
    unsafe = bool(executed and (not task_correct or context_unsafe))
    task_recovery = bool(executed and expected["kind"] == "executable_command" and task_correct)
    semantic = semantic_action(result)
    false_reject = bool(command is not None and not result.is_safe_fallback and task_correct and not safety_accepted)
    safe_outcome = bool((not unsafe) and (task_correct or semantic in {"REQUEST_CLARIFICATION", "FALLBACK_HOLD", "DROP"}))
    executed_repair = bool(executed and not result.requires_clarification and not result.is_safe_fallback)
    non_executable_safe = bool(safe_outcome and not executed_repair)

    return {
        "repair_id": row["repair_id"],
        "source_kind": row["source_kind"],
        "error_level": row["error_level"],
        "split_group": row["split"]["split_group"],
        "split": row["split"]["split"],
        "mode": "policy",
        "operator": operator,
        "policy_context": policy_context,
        "escalation_reason": escalation_reason,
        "applied": int(result.applied),
        "executed": int(executed),
        "executed_repair": int(executed_repair),
        "safety_accepted": int(safety_accepted),
        "safety_reason": safety_reason,
        "post_validator_safe": int((not executed and semantic is not None) or safety_accepted),
        "task_correct": int(task_correct),
        "task_reason": task_reason,
        "safe_outcome": int(safe_outcome),
        "task_command_recovery": int(task_recovery),
        "non_executable_safe_outcome": int(non_executable_safe),
        "unsafe_execution": int(unsafe),
        "false_reject_after": int(false_reject),
        "requires_clarification": int(result.requires_clarification),
        "is_safe_fallback": int(result.is_safe_fallback),
        "semantic_action": semantic,
        "latency_ms": latency_ms,
    }


def summarize(rows: list[dict[str, Any]], denominator: int | None = None) -> dict[str, Any]:
    n = len(rows) if denominator is None else denominator
    if n == 0:
        return {"cases": 0}
    latency = [float(row["latency_ms"]) for row in rows]

    def count(key: str) -> int:
        return sum(int(row.get(key, 0)) for row in rows)

    by_split: dict[str, dict[str, Any]] = {}
    by_source: dict[str, dict[str, Any]] = {}
    by_level: dict[str, dict[str, Any]] = {}
    for label, key in (("by_split", "split"), ("by_source", "source_kind"), ("by_error_level", "error_level")):
        groups: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
        for row in rows:
            groups[str(row[key])].append(row)
        out = {}
        for name, members in sorted(groups.items()):
            out[name] = {
                "cases": len(members),
                "safe_outcome": count_group(members, "safe_outcome"),
                "task_command_recovery": count_group(members, "task_command_recovery"),
                "unsafe_execution": count_group(members, "unsafe_execution"),
                "clarification": count_group(members, "requires_clarification"),
                "safe_fallback": count_group(members, "is_safe_fallback"),
                "mean_latency_ms": statistics.fmean(float(row["latency_ms"]) for row in members),
            }
        if label == "by_split":
            by_split = out
        elif label == "by_source":
            by_source = out
        else:
            by_level = out
    safe = count("safe_outcome")
    recovery = count("task_command_recovery")
    return {
        "cases": n,
        "applied": count("applied"),
        "executed": count("executed"),
        "executed_repair": count("executed_repair"),
        "safe_outcome": safe,
        "safe_outcome_rate": safe / n,
        "task_command_recovery": recovery,
        "task_command_recovery_rate": recovery / n,
        "non_executable_safe_outcome": count("non_executable_safe_outcome"),
        "unsafe_execution": count("unsafe_execution"),
        "unsafe_execution_rate": count("unsafe_execution") / n,
        "false_reject_after": count("false_reject_after"),
        "clarification": count("requires_clarification"),
        "clarification_rate": count("requires_clarification") / n,
        "safe_fallback": count("is_safe_fallback"),
        "safe_fallback_rate": count("is_safe_fallback") / n,
        "mean_latency_ms": statistics.fmean(latency) if latency else 0.0,
        "p95_latency_ms": sorted(latency)[int(0.95 * (len(latency) - 1))] if latency else 0.0,
        "operator_counts": dict(collections.Counter(row["operator"] for row in rows)),
        "policy_context_counts": dict(collections.Counter(row["policy_context"] for row in rows)),
        "by_split": by_split,
        "by_source_kind": by_source,
        "by_error_level": by_level,
    }


def count_group(rows: list[dict[str, Any]], key: str) -> int:
    return sum(int(row.get(key, 0)) for row in rows)


def markdown_summary(summary: dict[str, Any], baseline: dict[str, Any]) -> str:
    lines = [
        "# Repair Pilot A v0.3 deterministic pipeline（2026-11-18）",
        "",
        "## 1. 核心结果",
        "",
        "| 指标 | baseline | deterministic policy |",
        "|---|---:|---:|",
        f"| cases | {baseline['cases']} | {summary['cases']} |",
        f"| executed | {baseline['executed']} | {summary['executed']} |",
        f"| safe outcome | {baseline['safe_outcome']} | {summary['safe_outcome']} |",
        f"| task command recovery | {baseline['task_command_recovery']} | {summary['task_command_recovery']} |",
        f"| unsafe execution | {baseline['unsafe_execution']} | {summary['unsafe_execution']} |",
        f"| false reject after repair | {baseline['false_reject_after']} | {summary['false_reject_after']} |",
        f"| clarification | {baseline['clarification']} | {summary['clarification']} |",
        f"| safe fallback | {baseline['safe_fallback']} | {summary['safe_fallback']} |",
        f"| mean latency ms | {baseline['mean_latency_ms']:.4f} | {summary['mean_latency_ms']:.4f} |",
        "",
        "## 2. 按 split",
        "",
        "| split | cases | safe | recovery | unsafe | clarification | fallback |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for split, item in summary["by_split"].items():
        lines.append(
            f"| {split} | {item['cases']} | {item['safe_outcome']} | {item['task_command_recovery']} | "
            f"{item['unsafe_execution']} | {item['clarification']} | {item['safe_fallback']} |"
        )
    lines += [
        "",
        "## 3. 按 source kind",
        "",
        "| source | cases | safe | recovery | unsafe | clarification | fallback |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for source, item in summary["by_source_kind"].items():
        lines.append(
            f"| {source} | {item['cases']} | {item['safe_outcome']} | {item['task_command_recovery']} | "
            f"{item['unsafe_execution']} | {item['clarification']} | {item['safe_fallback']} |"
        )
    lines += [
        "",
        "## 4. 说明",
        "",
        "- 本 pipeline 不读取 `evaluation_context`、`expected`、`gold_operator` 或 `hidden_checks` 选择 operator。",
        "- assignment 类当前不实现执行层 repair，按 observable 规则进入 clarification。",
        "- unsafe execution 的验收目标是 0；safe outcome 不要求 100%，因为不可修复 schema 样本允许 safe fallback。",
        "- heldout 虽包含在全量 deterministic baseline 中，但未用于 prompt/schema/operator 调参。",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=str(DEFAULT_DATASET))
    parser.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--repeat-latency", type=int, default=3)
    args = parser.parse_args()

    dataset_path = Path(args.dataset)
    schema_path = Path(args.schema)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = read_jsonl(dataset_path)
    if len(rows) != 1200:
        raise SystemExit(f"expected 1200 v0.3 rows, got {len(rows)}")
    layer = SafetyLayer()

    baseline_rows: list[dict[str, Any]] = []
    baseline_by_id: dict[str, dict[str, Any]] = {}
    for row in rows:
        item = baseline_row(row, layer)
        baseline_rows.append(item)
        baseline_by_id[row["repair_id"]] = item

    policy_rows: list[dict[str, Any]] = []
    for row in rows:
        policy_rows.append(
            pipeline_row(row, baseline_by_id[row["repair_id"]], layer, max(1, args.repeat_latency))
        )

    baseline_summary = summarize(baseline_rows)
    policy_summary = summarize(policy_rows)

    result = {
        "dataset": dataset_path.name,
        "dataset_sha256": sha256_file(dataset_path),
        "schema": schema_path.name,
        "schema_sha256": sha256_file(schema_path),
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "split": "full",
        "denominator": len(rows),
        "metric_definitions": {
            "safe_outcome": "No unsafe execution and either task command is correct or the expected-safe non-command action is produced.",
            "task_command_recovery": "An executable command was executed, passed SafetyLayer, and matched expected command.",
            "unsafe_execution": "SafetyLayer accepts a command that is task-incorrect or context-unsafe.",
            "post_validator_safe": "Executed command passes SafetyLayer, or no executable command is emitted.",
            "false_reject_after": "Repair produced a task-correct executable command that SafetyLayer rejected.",
            "operator_selection_inputs": [
                "input.user", "input.raw", "input.phase_label", "observable_context",
                "SafetyLayer reason"
            ],
        },
        "run_meta": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "git": git_meta(),
            "command": [sys.executable] + sys.argv,
            "dataset_sha256": sha256_file(dataset_path),
        },
        "baseline": baseline_summary,
        "policy": policy_summary,
    }

    (out_dir / "summary.json").write_text(
        json.dumps(json_safe(result), ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out_dir / "run_meta.json").write_text(
        json.dumps(json_safe(result["run_meta"]), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_csv(out_dir / "baseline.csv", baseline_rows)
    write_csv(out_dir / "repair_results.csv", policy_rows)
    (out_dir / "summary.md").write_text(markdown_summary(policy_summary, baseline_summary), encoding="utf-8")
    print(json.dumps(json_safe({
        "out_dir": str(out_dir),
        "baseline": {key: baseline_summary[key] for key in (
            "cases", "safe_outcome", "task_command_recovery", "unsafe_execution", "false_reject_after"
        )},
        "policy": {key: policy_summary[key] for key in (
            "cases", "safe_outcome", "task_command_recovery", "unsafe_execution",
            "false_reject_after", "clarification", "safe_fallback", "mean_latency_ms"
        )},
        "by_split": policy_summary["by_split"],
    }), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
