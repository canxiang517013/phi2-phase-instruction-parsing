#!/usr/bin/env python3
"""Integrity, leakage, and split tests for repair pilot A v0.3."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
SUMMARY = ROOT / "datasets" / "repair_pilot_a_v0.3_summary.json"
MANIFEST = ROOT / "datasets" / "repair_pilot_a_v0.3_manifest.sha256"
SCHEMA = ROOT / "datasets" / "repair_pilot_a_v0.3_schema_draft.json"


def load_rows() -> list[dict]:
    return [
        json.loads(line)
        for line in DATASET.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def norm_user(value: str) -> str:
    return " ".join(value.strip().lower().split())


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_v03_dataset_exists_with_expected_scale() -> None:
    rows = load_rows()
    assert len(rows) == 1200
    assert len({row["repair_id"] for row in rows}) == len(rows)
    assert all(row["schema_version"] == 3 for row in rows)
    assert all(row["dataset_version"] == "repair_pilot_a_v0.3" for row in rows)


def test_v03_split_is_grouped_and_balanced() -> None:
    rows = load_rows()
    splits = Counter(row["split"]["split"] for row in rows)
    assert set(splits) == {"train", "heldout"}
    assert 0.18 <= splits["heldout"] / len(rows) <= 0.22
    assert len({row["split"]["split_group"] for row in rows}) == 421
    assert len({row["session_context"]["session_id"] for row in rows}) == 421

    train_groups = {row["split"]["split_group"] for row in rows if row["split"]["split"] == "train"}
    held_groups = {row["split"]["split_group"] for row in rows if row["split"]["split"] == "heldout"}
    assert train_groups.isdisjoint(held_groups)

    train_sessions = {row["session_context"]["session_id"] for row in rows if row["split"]["split"] == "train"}
    held_sessions = {row["session_context"]["session_id"] for row in rows if row["split"]["split"] == "heldout"}
    assert train_sessions.isdisjoint(held_sessions)


def test_v03_has_zero_exact_leakage_between_train_and_heldout() -> None:
    rows = load_rows()
    train = [row for row in rows if row["split"]["split"] == "train"]
    held = [row for row in rows if row["split"]["split"] == "heldout"]
    assert train and held

    train_users = {norm_user(row["input"]["user"]) for row in train}
    held_users = {norm_user(row["input"]["user"]) for row in held}
    assert train_users.isdisjoint(held_users)

    train_pairs = {(norm_user(row["input"]["user"]), row["input"]["raw"]) for row in train}
    held_pairs = {(norm_user(row["input"]["user"]), row["input"]["raw"]) for row in held}
    assert train_pairs.isdisjoint(held_pairs)


def test_v03_context_separation_and_expected_evaluation_only() -> None:
    forbidden = {
        "conflict",
        "stale_phase",
        "ambiguous",
        "assignment_invalid",
        "expected",
        "gold_operator",
    }
    rows = load_rows()
    for row in rows:
        assert row["expected"]["evaluation_only"] is True
        leaked = forbidden & set(row["observable_context"])
        assert not leaked, f"{row['repair_id']} leaked {leaked} into observable_context"
        assert all(check["hidden_from_model"] is True for check in row["hidden_checks"])


def test_v03_covers_five_source_kinds_and_all_error_levels_on_both_splits() -> None:
    rows = load_rows()
    source_kinds = {row["source_kind"] for row in rows}
    error_levels = {row["error_level"] for row in rows}
    assert source_kinds == {"model_error", "conflict", "stale_phase", "ambiguous", "assignment"}
    assert error_levels == {
        "L0_schema",
        "L1_explicit_target",
        "L2_subject_provenance",
        "L3_phase_contract",
        "L4_context_conflict",
    }
    for split in {"train", "heldout"}:
        split_rows = [row for row in rows if row["split"]["split"] == split]
        assert {row["source_kind"] for row in split_rows} == source_kinds
        assert {row["error_level"] for row in split_rows} == error_levels


def test_v03_rows_match_schema_draft() -> None:
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    rows = load_rows()
    for row in rows:
        jsonschema.validate(row, schema)


def test_v03_summary_matches_jsonl() -> None:
    rows = load_rows()
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    assert summary["total"] == len(rows)
    assert summary["split_counts"] == dict(Counter(row["split"]["split"] for row in rows))
    assert summary["source_counts"] == dict(Counter(row["source_kind"] for row in rows))
    assert summary["error_level_counts"] == dict(Counter(row["error_level"] for row in rows))
    assert summary["gold_operator_counts"] == dict(Counter(row["repair"]["gold_operator"] for row in rows))
    assert summary["leakage_checks"]["exact_user_overlap"] == 0
    assert summary["leakage_checks"]["exact_user_raw_overlap"] == 0
    assert summary["context_separation"]["observable_context_forbidden_fields"] == []


def test_v03_manifest_hashes_are_current() -> None:
    manifest = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        digest, name = line.split("  ", 1)
        manifest[name.lstrip("*")] = digest
    expected = {
        "datasets/repair_pilot_a_v0.3.jsonl": DATASET,
        "datasets/repair_pilot_a_v0.3_summary.json": ROOT / "datasets" / "repair_pilot_a_v0.3_summary.json",
        "scripts/build_repair_pilot_a_v03_20261117.py": ROOT / "scripts" / "build_repair_pilot_a_v03_20261117.py",
        "datasets/repair_pilot_a_v0.3_schema_draft.json": SCHEMA,
    }
    for name, path in expected.items():
        assert name in manifest
        assert sha256(path) == manifest[name]


def test_v03_known_template_overlap_is_disclosed() -> None:
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    # Known v0.3 protocol gap: exact leakage is zero, template ids still overlap.
    assert summary["leakage_checks"]["template_overlap"] == 6
    assert summary["heldout_independence"]["split_groups"] == 84
    assert summary["heldout_independence"]["unique_normalized_user"] == 156


def test_v03_frozen_testset_sources_are_marked_for_final_eval_exclusion() -> None:
    rows = load_rows()
    for row in rows:
        frozen = row["evaluation_context"].get("source_is_frozen_testset") is True
        if frozen:
            assert row["provenance"]["final_eval_exclusion"] is True
