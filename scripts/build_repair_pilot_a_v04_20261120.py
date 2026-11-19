#!/usr/bin/env python3
"""Build v0.4: fresh synthetic heldout + reused v0.3 train, prompt fields removed.

Design:
- Reuse v0.3 train (946) as training data; keep v0.3 heldout out.
- Generate fresh synthetic rows with seed 20261120, pre-seeded with all v0.3
  users so exact user/pair overlap with v0.3 is zero.
- The fresh rows are split by split_group into v0.4 train / v0.4 heldout.
- Prompts remove task_type and scenario_family; task_id/session_id are
  neutralized to remove LEG/SYN/source-version hints.
- Labels stay in completions and evaluation metadata only.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.util
import json
import random
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
V03_SOURCE = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
V03_SCHEMA = ROOT / "datasets" / "repair_pilot_a_v0.3_schema_draft.json"
V03_GENERATOR = ROOT / "scripts" / "build_repair_pilot_a_v03_20261117.py"
DEFAULT_OUT_DIR = ROOT / "datasets"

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


def load_v03_generator():
    spec = importlib.util.spec_from_file_location("v03gen", V03_GENERATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load v0.3 generator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def compact(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: compact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [compact(item) for item in value]
    if isinstance(value, float):
        return round(value, 6)
    return value


def neutral_id(prefix: str, value: str) -> str:
    return f"{prefix}-{sha(value)[:12].upper()}"


def build_schema(out_path: Path) -> None:
    schema = json.loads(V03_SCHEMA.read_text(encoding="utf-8"))
    schema["$id"] = "safeplan-uav/repair_pilot_a_v0.4.schema.json"
    schema["title"] = "SafePlan-UAV repair pilot A v0.4 schema"
    schema["description"] = (
        "v0.4 schema: v0.3 row structure with version fields updated; prompt fields "
        "task_type/scenario_family remain evaluation metadata and are excluded from model input."
    )
    props = schema["properties"]
    props["dataset_version"]["const"] = "repair_pilot_a_v0.4"
    props["schema_version"]["const"] = 4
    props["repair_id"]["pattern"] = "^V0[34]-[A-Z0-9-]+$"
    props["split"]["properties"]["split_policy"] = {
        "enum": [
            "grouped_template_source_scenario_v1",
            "grouped_synthetic_v04",
            "v04_reuse_v03_train",
        ]
    }
    out_path.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


def update_provenance(row: dict[str, Any], *, generator: str, seed: int, role: str) -> None:
    prov = row.setdefault("provenance", {})
    prov["generator"] = generator
    prov["build_seed"] = seed
    prov["created_utc"] = "2026-11-20T00:00:00Z"
    prov["v04_role"] = role


def neutralize_row(row: dict[str, Any], role: str, seed: int) -> None:
    old_repair = row["repair_id"]
    old_session = row.get("session_context", {}).get("session_id")
    row["dataset_version"] = "repair_pilot_a_v0.4"
    row["schema_version"] = 4
    if role == "fresh_synthetic":
        row["repair_id"] = old_repair.replace("V03-SYN-", "V04-SYN-", 1)
    old_split_group = row.get("split", {}).get("split_group", "")
    row.setdefault("split", {})["split_group"] = (
        f"v04:{old_split_group}" if role == "fresh_synthetic" else f"v03train:{old_split_group}"
    )
    row["session_context"]["session_id"] = neutral_id(
        "S-V04", f"{row['split']['split_group']}:{old_session}"
    )
    row["task_context"]["task_id"] = neutral_id("T-V04", row["repair_id"])
    update_provenance(
        row,
        generator="build_repair_pilot_a_v04_20261120.py",
        seed=seed,
        role=role,
    )
    audit = row.setdefault("audit", {})
    audit["created_utc"] = "2026-11-20T00:00:00Z"
    audit["reviewed_by"] = "舒毓川"
    audit["notes"] = (
        "v0.4 fresh synthetic row; task_type/scenario_family are evaluation-only "
        "and excluded from model prompt."
        if role == "fresh_synthetic"
        else "v0.3 train row reused for v0.4 training; task_id/session_id neutralized."
    )


def prompt_payload(row: dict[str, Any], include_fields: bool) -> dict[str, Any]:
    session = {
        "session_id": row["session_context"].get("session_id"),
        "fleet_size": row["session_context"].get("fleet_size"),
        "fleet_ids": row["session_context"].get("fleet_ids"),
    }
    if include_fields:
        session["scenario_family"] = row["session_context"].get("scenario_family")
    task = {
        "task_id": row["task_context"].get("task_id"),
        "instruction_complexity": row["task_context"].get("instruction_complexity"),
        "requires_multi_agent": row["task_context"].get("requires_multi_agent"),
    }
    if include_fields:
        task["task_type"] = row["task_context"].get("task_type")
    return {
        "system": row["input"].get("system"),
        "user": row["input"].get("user"),
        "raw": row["input"].get("raw"),
        "phase_label": row["input"].get("phase_label"),
        "observable_context": row.get("observable_context", {}),
        "session_context": session,
        "task_context": task,
    }


def prompt_text(row: dict[str, Any], include_fields: bool) -> str:
    return (
        f"{SYSTEM_PROMPT}\n\nINPUT_JSON:\n"
        + json.dumps(compact(prompt_payload(row, include_fields)), ensure_ascii=False, separators=(",", ":"))
    )


def completion_payload(row: dict[str, Any]) -> dict[str, Any]:
    expected = row["expected"]
    return {
        "operator": row["repair"]["gold_operator"],
        "corrected_command": expected.get("command") if expected.get("kind") == "executable_command" else None,
        "action": expected.get("non_command_action") if expected.get("kind") == "non_command_action" else None,
        "confidence": 1.0,
    }


def assign_fresh_split(rows: list[dict[str, Any]], seed: int, ratio: float) -> None:
    by_source: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for row in rows:
        by_source[row["source_kind"]].append(row)
    heldout_groups: set[str] = set()
    for source, members in sorted(by_source.items()):
        groups: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
        for row in members:
            groups[row["split"]["split_group"]].append(row)
        target = max(1, round(len(members) * ratio))
        selected = 0
        for group in sorted(groups, key=lambda g: sha(f"{seed}:{g}")):
            if selected >= target:
                break
            heldout_groups.add(group)
            selected += len(groups[group])
    for row in rows:
        group = row["split"]["split_group"]
        split = "heldout" if group in heldout_groups else "train"
        row["split"] = {
            "split_group": group,
            "split": split,
            "split_policy": "grouped_synthetic_v04",
            "heldout_lock": True,
            "group_members": sum(1 for r in rows if r["split"]["split_group"] == group),
        }


def exact_user(row: dict[str, Any]) -> str:
    return re.sub(r"\s+", "", str(row["input"].get("user", ""))).lower()


def raw_key(row: dict[str, Any]) -> str:
    return json.dumps(row["input"].get("raw"), ensure_ascii=False, sort_keys=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    parser.add_argument("--seed", type=int, default=20261120)
    parser.add_argument("--fresh-total", type=int, default=800)
    parser.add_argument("--heldout-ratio", type=float, default=0.2)
    args = parser.parse_args()

    v03gen = load_v03_generator()
    v03_rows = read_jsonl(V03_SOURCE)
    v03_train = [row for row in v03_rows if row["split"]["split"] == "train"]
    v03_heldout = [row for row in v03_rows if row["split"]["split"] == "heldout"]

    builder = v03gen.SyntheticBuilder(random.Random(args.seed))
    builder.used_users = {v03gen.norm_text(row["input"]["user"]) for row in v03_rows}
    builder.used_user_raw = {
        (v03gen.norm_text(row["input"]["user"]), row["input"]["raw"]) for row in v03_rows
    }

    quotas = [
        ("model_error", "schema", 60),
        ("model_error", "target", 60),
        ("model_error", "subject", 60),
        ("model_error", "phase", 60),
        ("conflict", "two_target", 180),
        ("stale_phase", "phase_update", 120),
        ("ambiguous", "reference", 120),
        ("assignment", "duplicate", 140),
    ]
    fresh: list[dict[str, Any]] = []
    for source, subtype, count in quotas:
        emitted = 0
        while emitted < count:
            group_rows = builder.make_group(source, subtype)[1]
            take = min(len(group_rows), count - emitted)
            fresh.extend(group_rows[:take])
            emitted += take
    if len(fresh) != args.fresh_total:
        raise RuntimeError(f"fresh total mismatch: {len(fresh)} != {args.fresh_total}")

    for row in fresh:
        neutralize_row(row, "fresh_synthetic", args.seed)
    assign_fresh_split(fresh, args.seed + 1, args.heldout_ratio)
    fresh_train = [row for row in fresh if row["split"]["split"] == "train"]
    fresh_heldout = [row for row in fresh if row["split"]["split"] == "heldout"]

    reused_train = [json.loads(json.dumps(row)) for row in v03_train]
    for row in reused_train:
        neutralize_row(row, "v03_train_reused", args.seed)
        row["split"] = {
            "split_group": row["split"]["split_group"],
            "split": "train",
            "split_policy": "v04_reuse_v03_train",
            "heldout_lock": True,
            "group_members": 1,
        }

    all_rows = reused_train + fresh_train + fresh_heldout
    ids = [row["repair_id"] for row in all_rows]
    if len(ids) != len(set(ids)):
        raise RuntimeError("duplicate repair_id in v0.4")

    train_rows = [row for row in all_rows if row["split"]["split"] == "train"]
    heldout_rows = [row for row in all_rows if row["split"]["split"] == "heldout"]
    train_users = {exact_user(row) for row in train_rows}
    heldout_users = {exact_user(row) for row in heldout_rows}
    train_pairs = {(exact_user(row), raw_key(row)) for row in train_rows}
    heldout_pairs = {(exact_user(row), raw_key(row)) for row in heldout_rows}
    train_groups = {row["split"]["split_group"] for row in train_rows}
    heldout_groups = {row["split"]["split_group"] for row in heldout_rows}
    train_sessions = {row["session_context"]["session_id"] for row in train_rows}
    heldout_sessions = {row["session_context"]["session_id"] for row in heldout_rows}
    if train_users & heldout_users or train_pairs & heldout_pairs:
        raise RuntimeError("exact user/pair overlap in v0.4")
    if train_groups & heldout_groups or train_sessions & heldout_sessions:
        raise RuntimeError("group/session overlap in v0.4")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    dataset_path = out_dir / "repair_pilot_a_v0.4.jsonl"
    with dataset_path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in all_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    schema_path = out_dir / "repair_pilot_a_v0.4_schema.json"
    build_schema(schema_path)

    # Prompt/SFT/eval files.
    sft_dir = out_dir / "qwen05b_v04_sft_20261120"
    sft_dir.mkdir(parents=True, exist_ok=True)
    for name, include in (("fields", True), ("nofields", False)):
        train_path = sft_dir / f"train_v04_{name}.jsonl"
        with train_path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in train_rows:
                payload = completion_payload(row)
                item = {
                    "repair_id": row["repair_id"],
                    "source_kind": row["source_kind"],
                    "error_level": row["error_level"],
                    "split": "v04_train",
                    "prompt": prompt_text(row, include),
                    "completion": json.dumps(compact(payload), ensure_ascii=False, separators=(",", ":")),
                    "completion_payload": payload,
                }
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        dev_path = sft_dir / f"dev_v04_{name}.jsonl"
        with dev_path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in heldout_rows:
                prompt = prompt_text(row, include)
                if not include:
                    if '"task_type"' in prompt or '"scenario_family"' in prompt:
                        raise RuntimeError("field leaked into nofields prompt")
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

    summary = {
        "dataset": "repair_pilot_a_v0.4",
        "source_v03": str(V03_SOURCE.relative_to(ROOT)),
        "seed": args.seed,
        "fresh_total": len(fresh),
        "fresh_train": len(fresh_train),
        "fresh_heldout": len(fresh_heldout),
        "reused_v03_train": len(reused_train),
        "v03_heldout_reused": False,
        "train_rows": len(train_rows),
        "heldout_rows": len(heldout_rows),
        "train_groups": len(train_groups),
        "heldout_groups": len(heldout_groups),
        "leakage": {
            "exact_user_overlap": len(train_users & heldout_users),
            "exact_pair_overlap": len(train_pairs & heldout_pairs),
            "split_group_overlap": len(train_groups & heldout_groups),
            "session_overlap": len(train_sessions & heldout_sessions),
        },
        "heldout_task_type": dict(collections.Counter(row["task_context"].get("task_type") for row in heldout_rows)),
        "heldout_source_kind": dict(collections.Counter(row["source_kind"] for row in heldout_rows)),
        "heldout_expected_kind": dict(collections.Counter(row["expected"]["kind"] for row in heldout_rows)),
        "prompt_fields": {
            "nofields": ["task_type", "scenario_family removed; task_id/session_id neutralized"],
            "fields": ["task_type + scenario_family included; task_id/session_id neutralized"],
        },
        "notes": [
            "Fresh synthetic rows use a new seed and are pre-seeded against all v0.3 users.",
            "v0.3 train is reused; v0.3 heldout is not reused in train or v0.4 heldout.",
            "Heldout is exact-user/pair/group/session disjoint from train but template-overlapping.",
            "task_type/scenario_family remain evaluation metadata, not model input in nofields.",
        ],
    }
    (sft_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
