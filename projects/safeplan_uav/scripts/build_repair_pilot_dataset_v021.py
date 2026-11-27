#!/usr/bin/env python3
"""Build repair-pilot A v0.2.1 with a leakage-free grouped split.

v0.2 used an item-level SHA-256 split.  That produced 41/46 heldout rows whose
user text also appeared in train.  v0.2.1 keeps the 265 rows and their content
unchanged, but assigns a group first and splits whole groups:

  - naturalistic_*: group by source.template_id
  - v0.1 / synthetic: group by normalized user text

The output also carries `source.group_id` and `split_method` so a later audit
can verify the split without re-running this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATASET_VERSION = "repair_pilot_a_v0.2.1"
SOURCE_DATASET = "datasets/repair_pilot_a_v0.2.jsonl"
DEFAULT_OUT = "datasets/repair_pilot_a_v0.2.1.jsonl"
DEFAULT_SUMMARY = "evaluation/repair_pilot_a_v0.2.1_summary.json"
HELDOUT_FRACTION = 0.20


def read_jsonl(path: Path) -> List[Dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def user_key(row: Dict[str, Any]) -> str:
    return re.sub(r"\s+", " ", str(row.get("user", ""))).strip().lower()


def group_id(row: Dict[str, Any]) -> str:
    source_kind = str(row["source_kind"])
    if source_kind.startswith("naturalistic_"):
        template_id = str((row.get("source") or {}).get("template_id") or "")
        if not template_id:
            raise ValueError(f"naturalistic row missing template_id: {row['repair_id']}")
        return f"{source_kind}:template:{template_id}"
    return f"{source_kind}:user:{user_key(row)}"


def _hash_key(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def choose_groups(
    groups: Sequence[str],
    sizes: Dict[str, int],
    target_rows: int,
) -> List[str]:
    """Pick whole groups whose total size is closest to target_rows.

    Deterministic: groups are ordered by SHA-256, and ties are broken by
    fewer groups then lexicographic order.  At least one group is always kept
    on each side; a single-group source would be impossible to split and is
    rejected by the caller.
    """
    ordered = sorted(groups, key=_hash_key)
    if len(ordered) < 2:
        raise ValueError(f"source has fewer than two groups: {ordered}")

    # subset-sum over group sizes; at most 265 rows, so this is tiny.
    dp: Dict[int, Tuple[int, ...]] = {0: ()}
    for index, name in enumerate(ordered):
        size = sizes[name]
        additions: Dict[int, Tuple[int, ...]] = {}
        for total, chosen in dp.items():
            new_total = total + size
            if new_total in dp or new_total in additions:
                continue
            additions[new_total] = chosen + (index,)
        dp.update(additions)

    best_total, best_indices = min(
        dp.items(),
        key=lambda item: (
            abs(item[0] - target_rows),
            len(item[1]),
            item[1],
        ),
    )
    selected = [ordered[index] for index in best_indices]
    if len(selected) == len(ordered):
        selected = selected[:-1]
    if not selected:
        raise ValueError("grouped split selected an empty heldout set")
    return selected


def build_grouped_split(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[group_id(row)].append(row)

    by_source: Dict[str, List[str]] = defaultdict(list)
    for name, members in grouped.items():
        by_source[members[0]["source_kind"]].append(name)

    heldout_groups: List[str] = []
    targets: Dict[str, Dict[str, int]] = {}
    for source_kind, names in sorted(by_source.items()):
        if len(names) < 2:
            raise ValueError(
                f"{source_kind} has only one group; cannot make a group split"
            )
        total = sum(len(grouped[name]) for name in names)
        target = max(1, round(total * HELDOUT_FRACTION))
        selected = choose_groups(
            names,
            {name: len(grouped[name]) for name in names},
            target,
        )
        heldout_groups.extend(selected)
        targets[source_kind] = {
            "rows": total,
            "groups": len(names),
            "target_rows": target,
            "heldout_rows": sum(len(grouped[name]) for name in selected),
            "heldout_groups": len(selected),
        }

    heldout_set = set(heldout_groups)
    for row in rows:
        name = group_id(row)
        old_split = row.get("_v02_split")
        row["dataset_version"] = DATASET_VERSION
        row["split"] = "heldout" if name in heldout_set else "train"
        row["split_group"] = name
        row["split_method"] = "grouped_template_or_user_v1"
        source = dict(row.get("source") or {})
        source["group_id"] = name
        source["v02_split"] = old_split
        row["source"] = source
    return {
        "grouped": grouped,
        "heldout_groups": heldout_set,
        "targets": targets,
    }


def _load_source_rows(path: Path) -> List[Dict[str, Any]]:
    rows = read_jsonl(path)
    for row in rows:
        row["_v02_split"] = row.get("split")
    return rows


def _overlap_checks(rows: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    train = [row for row in rows if row["split"] == "train"]
    held = [row for row in rows if row["split"] == "heldout"]

    train_users = {user_key(row) for row in train}
    held_users = {user_key(row) for row in held}
    train_pairs = {(user_key(row), row["raw"]) for row in train}
    held_pairs = {(user_key(row), row["raw"]) for row in held}
    train_templates = {
        (row.get("source") or {}).get("template_id")
        for row in train
        if row["source_kind"].startswith("naturalistic_")
    }
    held_templates = {
        (row.get("source") or {}).get("template_id")
        for row in held
        if row["source_kind"].startswith("naturalistic_")
    }
    train_groups = {row["split_group"] for row in train}
    held_groups = {row["split_group"] for row in held}
    return {
        "exact_user_overlap": len(train_users & held_users),
        "exact_user_raw_overlap": len(train_pairs & held_pairs),
        "naturalistic_template_overlap": len(train_templates & held_templates),
        "group_overlap": len(train_groups & held_groups),
        "train_rows": len(train),
        "heldout_rows": len(held),
        "heldout_fraction": round(len(held) / len(rows), 4),
    }


def build_summary(rows: Sequence[Dict[str, Any]], targets: Dict[str, Any]) -> Dict[str, Any]:
    split_counts = Counter(row["split"] for row in rows)
    source_split = {
        source: dict(Counter(row["split"] for row in rows if row["source_kind"] == source))
        for source in sorted({row["source_kind"] for row in rows})
    }
    operator_split = {
        operator: dict(Counter(row["split"] for row in rows if row["repair"]["gold_operator"] == operator))
        for operator in sorted({row["repair"]["gold_operator"] for row in rows})
    }
    checks = _overlap_checks(rows)
    if any(
        checks[key] != 0
        for key in (
            "exact_user_overlap",
            "exact_user_raw_overlap",
            "naturalistic_template_overlap",
            "group_overlap",
        )
    ):
        raise AssertionError(f"grouped split leaked: {checks}")
    return {
        "dataset": DATASET_VERSION,
        "source_dataset": SOURCE_DATASET,
        "total": len(rows),
        "split_counts": dict(split_counts),
        "split_by_source": source_split,
        "split_by_operator": operator_split,
        "group_targets": targets,
        "leakage_checks": checks,
        "notes": [
            "Rows and expected values are unchanged from v0.2; only split/group metadata was rewritten.",
            "Naturalistic groups are template ids; v0.1/synthetic groups are normalized user text.",
            "Heldout is a group split, not an item-level SHA-256 split.",
            "This still does not prove paraphrase generalization: many heldout rows share a numeric-parameterized phrasing with train. v0.3 must add paraphrases.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=SOURCE_DATASET)
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--summary", default=DEFAULT_SUMMARY)
    args = parser.parse_args()

    source_path = ROOT / args.source
    rows = _load_source_rows(source_path)
    if len(rows) != 265:
        raise RuntimeError(f"expected 265 v0.2 rows, got {len(rows)}")
    ids = [row["repair_id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise RuntimeError("repair_id values are not unique in v0.2")

    result = build_grouped_split(rows)
    # Remove the temporary source-split field before writing.
    for row in rows:
        row.pop("_v02_split", None)
    summary = build_summary(rows, result["targets"])

    output = ROOT / args.out
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    summary_path = ROOT / args.summary
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"wrote {output} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
