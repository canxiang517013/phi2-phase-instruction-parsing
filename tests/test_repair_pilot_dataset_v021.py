#!/usr/bin/env python3
"""Integrity and leakage tests for repair-pilot dataset A v0.2.1."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.repair_operators import RepairCase  # noqa: E402


def load(path: str):
    return [
        json.loads(line)
        for line in (ROOT / path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def user_key(row):
    return " ".join(str(row["user"]).split()).strip().lower()


def test_v021_counts_and_split_are_grouped():
    rows = load("datasets/repair_pilot_a_v0.2.1.jsonl")
    assert len(rows) == 265
    assert len({row["repair_id"] for row in rows}) == 265
    assert all(row["dataset_version"] == "repair_pilot_a_v0.2.1" for row in rows)
    assert all(row["split_method"] == "grouped_template_or_user_v1" for row in rows)
    assert Counter(row["split"] for row in rows) == {"train": 210, "heldout": 55}
    assert all(row["split_group"] for row in rows)


def test_v021_content_is_preserved_from_v02():
    old = {row["repair_id"]: row for row in load("datasets/repair_pilot_a_v0.2.jsonl")}
    rows = load("datasets/repair_pilot_a_v0.2.1.jsonl")
    for row in rows:
        source = old[row["repair_id"]]
        for key in (
            "source_kind", "system", "user", "phase_label", "raw",
            "expected", "context", "before", "repair",
        ):
            assert row[key] == source[key], f"{row['repair_id']}: {key} changed"
        assert row["source"]["v02_split"] == source["split"]


def test_v021_has_no_exact_user_or_template_overlap():
    rows = load("datasets/repair_pilot_a_v0.2.1.jsonl")
    train = [row for row in rows if row["split"] == "train"]
    held = [row for row in rows if row["split"] == "heldout"]

    assert not ({user_key(row) for row in train} & {user_key(row) for row in held})
    assert not (
        {(user_key(row), row["raw"]) for row in train}
        & {(user_key(row), row["raw"]) for row in held}
    )
    assert not (
        {
            (row.get("source") or {}).get("template_id")
            for row in train
            if row["source_kind"].startswith("naturalistic_")
        }
        & {
            (row.get("source") or {}).get("template_id")
            for row in held
            if row["source_kind"].startswith("naturalistic_")
        }
    )
    assert not (
        {row["split_group"] for row in train}
        & {row["split_group"] for row in held}
    )


def test_v021_covers_all_sources_and_operators_in_both_splits():
    rows = load("datasets/repair_pilot_a_v0.2.1.jsonl")
    sources = {row["source_kind"] for row in rows}
    operators = {row["repair"]["gold_operator"] for row in rows}
    for split in ("train", "heldout"):
        split_rows = [row for row in rows if row["split"] == split]
        assert {row["source_kind"] for row in split_rows} == sources
        assert {row["repair"]["gold_operator"] for row in split_rows} == operators


def test_v021_repair_case_interface_still_excludes_expected():
    row = load("datasets/repair_pilot_a_v0.2.1.jsonl")[0]
    case = RepairCase(
        raw=row["raw"],
        user=row["user"],
        phase_label=row.get("phase_label"),
        context=row["context"],
    )
    assert "expected" not in case.__dict__
    assert "expected" in row
