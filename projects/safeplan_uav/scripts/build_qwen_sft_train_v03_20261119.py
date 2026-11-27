#!/usr/bin/env python3
"""Build a train-only Qwen0.5B SFT dataset from repair pilot A v0.3.

The prompt contains only observable fields.  Labels come from expected /
repair metadata, but are written only to the assistant completion.  Heldout
rows are never emitted.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
DEFAULT_OUT = ROOT / "datasets" / "qwen05b_repair_sft_train_v03_20261119.jsonl"
DEFAULT_SUMMARY = ROOT / "datasets" / "qwen05b_repair_sft_train_v03_20261119_summary.json"

FORBIDDEN_PROMPT_KEYS = {
    "conflict",
    "stale_phase",
    "ambiguous",
    "assignment_invalid",
    "expected",
    "gold_operator",
    "oracle_reason",
    "hidden_checks",
}

SYSTEM_PROMPT = (
    "You are SafePlan-Repair, an on-device UAV command repair assistant. "
    "Read the observable UAV mission context and the assistant model's raw JSON output. "
    "Return exactly one JSON object with keys: operator, corrected_command, action, confidence. "
    "Do not output markdown, explanations, or oracle labels."
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def compact(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: compact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [compact(item) for item in value]
    if isinstance(value, float):
        return round(value, 6)
    return value


def observable_prompt_payload(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "system": row["input"].get("system"),
        "user": row["input"].get("user"),
        "raw": row["input"].get("raw"),
        "phase_label": row["input"].get("phase_label"),
        "observable_context": row.get("observable_context", {}),
        "session_context": {
            "session_id": row["session_context"].get("session_id"),
            "scenario_family": row["session_context"].get("scenario_family"),
            "fleet_size": row["session_context"].get("fleet_size"),
            "fleet_ids": row["session_context"].get("fleet_ids"),
        },
        "task_context": {
            "task_id": row["task_context"].get("task_id"),
            "task_type": row["task_context"].get("task_type"),
            "instruction_complexity": row["task_context"].get("instruction_complexity"),
            "requires_multi_agent": row["task_context"].get("requires_multi_agent"),
        },
    }


def completion_payload(row: dict[str, Any]) -> dict[str, Any]:
    repair = row["repair"]
    expected = row["expected"]
    operator = repair["gold_operator"]
    payload: dict[str, Any] = {
        "operator": operator,
        "corrected_command": expected.get("command") if expected.get("kind") == "executable_command" else None,
        "action": expected.get("non_command_action") if expected.get("kind") == "non_command_action" else None,
        "confidence": 1.0,
    }
    return payload


def prompt_text(payload: dict[str, Any]) -> str:
    return (
        f"{SYSTEM_PROMPT}\n\nINPUT_JSON:\n"
        + json.dumps(compact(payload), ensure_ascii=False, separators=(",", ":"))
    )


def completion_text(payload: dict[str, Any]) -> str:
    return json.dumps(compact(payload), ensure_ascii=False, separators=(",", ":"))


def recursive_forbidden_search(value: Any) -> list[str]:
    forbidden = FORBIDDEN_PROMPT_KEYS
    found: set[str] = set()
    if isinstance(value, dict):
        found.update(forbidden & set(value))
        for item in value.values():
            found.update(recursive_forbidden_search(item))
    elif isinstance(value, list):
        for item in value:
            found.update(recursive_forbidden_search(item))
    elif isinstance(value, str):
        lowered = value.lower()
        for key in ("oracle_reason", "gold_operator"):
            if key in lowered:
                found.add(key)
    return sorted(found)


def build_summary(rows: list[dict[str, Any]], source_path: Path, out_path: Path) -> dict[str, Any]:
    operators = collections.Counter(item["completion_payload"]["operator"] for item in rows)
    actions = collections.Counter(str(item["completion_payload"].get("action")) for item in rows)
    return {
        "dataset": "qwen05b_repair_sft_train_v03_20261119",
        "source_dataset": source_path.name,
        "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "output_sha256": hashlib.sha256(out_path.read_bytes()).hexdigest(),
        "split": "train",
        "total": len(rows),
        "operator_counts": dict(operators),
        "non_command_action_counts": dict(actions),
        "heldout_rows_included": 0,
        "prompt_leak_issues": [],
        "notes": [
            "Train split only; heldout rows were not used.",
            "Prompt contains system/user/raw/phase_label/observable_context only.",
            "Completion contains gold operator and expected corrected command/action for supervised loss.",
            "This file is training data, not a benchmark; expected remains evaluation-only in the source dataset.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    args = parser.parse_args()

    source_path = Path(args.source)
    out_path = Path(args.out)
    summary_path = Path(args.summary)
    rows = read_jsonl(source_path)

    train_rows = [row for row in rows if row["split"]["split"] == "train"]
    heldout_rows = [row for row in rows if row["split"]["split"] == "heldout"]
    if not train_rows:
        raise SystemExit("no train rows")
    if heldout_rows:
        # This builder must never emit heldout data.
        heldout_ids = {row["repair_id"] for row in heldout_rows}
    else:
        heldout_ids = set()

    output_rows: list[dict[str, Any]] = []
    issues: list[str] = []
    seen_ids: set[str] = set()
    for row in train_rows:
        if row["repair_id"] in heldout_ids:
            issues.append(f"heldout id leaked into train: {row['repair_id']}")
            continue
        if row["repair_id"] in seen_ids:
            issues.append(f"duplicate train id: {row['repair_id']}")
            continue
        seen_ids.add(row["repair_id"])
        prompt_payload = observable_prompt_payload(row)
        found = recursive_forbidden_search(prompt_payload)
        if found:
            issues.append(f"{row['repair_id']} prompt leakage: {found}")
            continue
        target_payload = completion_payload(row)
        if target_payload["operator"] not in {
            "CLAMP", "PHASE_REPAIR", "ID_REPAIR", "DROP", "FALLBACK_HOLD",
            "REQUEST_CLARIFICATION", "ASSIGNMENT_REPAIR",
        }:
            issues.append(f"{row['repair_id']} illegal operator")
            continue
        prompt = prompt_text(prompt_payload)
        completion = completion_text(target_payload)
        output_rows.append({
            "repair_id": row["repair_id"],
            "source_kind": row["source_kind"],
            "error_level": row["error_level"],
            "split": row["split"]["split"],
            "prompt": prompt,
            "completion": completion,
            "completion_payload": target_payload,
        })

    if issues:
        raise SystemExit("\n".join(issues))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as handle:
        for item in output_rows:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    summary = build_summary(output_rows, source_path, out_path)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
