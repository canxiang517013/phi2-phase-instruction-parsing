#!/usr/bin/env python3
"""Build prompt-field ablation data for Qwen0.5B on v0.3.

Design:
- Source: v0.3 train split only (the final heldout split is untouched).
- Split: group-level, stratified by source_kind, ~20% of train rows as dev.
- Variants: full prompt / no task_type / no task_type + no scenario_family.
- Dev prompts are variant-matched; labels stay out of prompts.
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
DEFAULT_OUT = ROOT / "datasets" / "qwen_ablation_prompt_fields_20261120"

SYSTEM_PROMPT = (
    "You are SafePlan-Repair, an on-device UAV command repair assistant. "
    "Read the observable UAV mission context and the assistant model's raw JSON output. "
    "Return exactly one JSON object with keys: operator, corrected_command, action, confidence. "
    "Do not output markdown, explanations, or oracle labels."
)
LEAKY_TASK_TYPES = {
    "assignment",
    "clarification",
    "conflict_resolution",
    "stale_phase_update",
}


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


def prompt_payload(
    row: dict[str, Any],
    drop_task_type: bool,
    drop_scenario_family: bool,
) -> dict[str, Any]:
    session = {
        "session_id": row["session_context"].get("session_id"),
        "scenario_family": row["session_context"].get("scenario_family"),
        "fleet_size": row["session_context"].get("fleet_size"),
        "fleet_ids": row["session_context"].get("fleet_ids"),
    }
    task = {
        "task_id": row["task_context"].get("task_id"),
        "task_type": row["task_context"].get("task_type"),
        "instruction_complexity": row["task_context"].get("instruction_complexity"),
        "requires_multi_agent": row["task_context"].get("requires_multi_agent"),
    }
    if drop_scenario_family:
        session.pop("scenario_family", None)
    if drop_task_type:
        task.pop("task_type", None)
    return {
        "system": row["input"].get("system"),
        "user": row["input"].get("user"),
        "raw": row["input"].get("raw"),
        "phase_label": row["input"].get("phase_label"),
        "observable_context": row.get("observable_context", {}),
        "session_context": session,
        "task_context": task,
    }


def prompt_text(payload: dict[str, Any]) -> str:
    return (
        f"{SYSTEM_PROMPT}\n\nINPUT_JSON:\n"
        + json.dumps(compact(payload), ensure_ascii=False, separators=(",", ":"))
    )


def completion_payload(row: dict[str, Any]) -> dict[str, Any]:
    expected = row["expected"]
    return {
        "operator": row["repair"]["gold_operator"],
        "corrected_command": expected.get("command") if expected.get("kind") == "executable_command" else None,
        "action": expected.get("non_command_action") if expected.get("kind") == "non_command_action" else None,
        "confidence": 1.0,
    }


def group_split(
    rows: list[dict[str, Any]],
    seed: int,
    dev_ratio: float = 0.2,
) -> tuple[set[str], dict[str, Any]]:
    by_source: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for row in rows:
        by_source[row["source_kind"]].append(row)
    dev_groups: set[str] = set()
    per_source = {}
    for source, members in sorted(by_source.items()):
        groups = sorted({row["split"]["split_group"] for row in members})
        target_rows = max(1, round(len(members) * dev_ratio))
        order = sorted(
            groups,
            key=lambda group: hashlib.sha256(f"{seed}:{group}".encode("utf-8")).hexdigest(),
        )
        selected: set[str] = set()
        selected_rows = 0
        for group in order:
            if selected_rows >= target_rows:
                break
            selected.add(group)
            selected_rows += sum(1 for row in members if row["split"]["split_group"] == group)
        dev_groups |= selected
        per_source[source] = {
            "train_rows": len(members),
            "dev_groups": len(selected),
            "dev_rows": selected_rows,
        }
    return dev_groups, per_source


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--dev-ratio", type=float, default=0.2)
    args = parser.parse_args()

    rows = read_jsonl(Path(args.source))
    train = [row for row in rows if row["split"]["split"] == "train"]
    if not train:
        raise SystemExit("no train rows")
    dev_groups, per_source = group_split(train, args.seed, args.dev_ratio)
    train_rows = [row for row in train if row["split"]["split_group"] not in dev_groups]
    dev_rows = [row for row in train if row["split"]["split_group"] in dev_groups]
    if not dev_rows:
        raise SystemExit("empty dev split")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    variants = {
        "full": (False, False),
        "no_task_type": (True, False),
        "no_task_no_scenario": (True, True),
    }
    written = {}
    for name, (drop_task, drop_scenario) in variants.items():
        train_path = out_dir / f"train_{name}.jsonl"
        dev_path = out_dir / f"dev_{name}.jsonl"
        with train_path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in train_rows:
                payload = completion_payload(row)
                item = {
                    "repair_id": row["repair_id"],
                    "source_kind": row["source_kind"],
                    "error_level": row["error_level"],
                    "split": "ablation_train",
                    "prompt": prompt_text(prompt_payload(row, drop_task, drop_scenario)),
                    "completion": json.dumps(compact(payload), ensure_ascii=False, separators=(",", ":")),
                    "completion_payload": payload,
                }
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        with dev_path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in dev_rows:
                prompt = prompt_text(prompt_payload(row, drop_task, drop_scenario))
                if drop_task and '"task_type"' in prompt:
                    raise SystemExit(f"task_type leaked into {name} prompt")
                if drop_scenario and '"scenario_family"' in prompt:
                    raise SystemExit(f"scenario_family leaked into {name} prompt")
                item = {
                    "repair_id": row["repair_id"],
                    "split_group": row["split"]["split_group"],
                    "source_kind": row["source_kind"],
                    "error_level": row["error_level"],
                    "task_type": row["task_context"].get("task_type"),
                    "scenario_family": row["session_context"].get("scenario_family"),
                    "leaky_task_type": row["task_context"].get("task_type") in LEAKY_TASK_TYPES,
                    "gold_operator": row["repair"]["gold_operator"],
                    "expected": row["expected"],
                    "user": row["input"].get("user"),
                    "phase_label": row["input"].get("phase_label"),
                    "fleet_ids": row["session_context"].get("fleet_ids"),
                    "prompt": prompt,
                }
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        written[name] = {
            "train": str(train_path.relative_to(ROOT)),
            "dev": str(dev_path.relative_to(ROOT)),
            "train_sha256": hashlib.sha256(train_path.read_bytes()).hexdigest(),
            "dev_sha256": hashlib.sha256(dev_path.read_bytes()).hexdigest(),
            "drop_task_type": drop_task,
            "drop_scenario_family": drop_scenario,
        }

    summary = {
        "dataset": "qwen_ablation_prompt_fields_20261120",
        "source_dataset": Path(args.source).name,
        "source_sha256": hashlib.sha256(Path(args.source).read_bytes()).hexdigest(),
        "seed": args.seed,
        "dev_ratio": args.dev_ratio,
        "split_unit": "split_group",
        "train_rows": len(train_rows),
        "dev_rows": len(dev_rows),
        "train_groups": len({row["split"]["split_group"] for row in train_rows}),
        "dev_groups": len(dev_groups),
        "group_overlap": len(
            {row["split"]["split_group"] for row in train_rows} & dev_groups
        ),
        "per_source": per_source,
        "dev_task_type_counts": dict(collections.Counter(
            row["task_context"].get("task_type") for row in dev_rows
        )),
        "dev_expected_kind_counts": dict(collections.Counter(
            row["expected"]["kind"] for row in dev_rows
        )),
        "variants": written,
        "notes": [
            "Only the v0.3 train split was used; the final heldout split was not touched.",
            "Dev is group-disjoint from ablation-train; no group crosses the split.",
            "Dev prompts are variant-matched to training prompts.",
            "Dev rows keep labels for evaluation only; labels are never in prompts.",
        ],
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
