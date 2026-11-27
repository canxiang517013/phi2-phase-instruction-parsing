#!/usr/bin/env python3
"""Integrity tests for repair-pilot dataset A v0.2."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.repair_operators import RepairCase  # noqa: E402


def load_rows():
    path = ROOT / "datasets" / "repair_pilot_a_v0.2.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def test_v02_counts_sources_and_unique_ids():
    rows = load_rows()
    assert len(rows) == 265
    assert len({row["repair_id"] for row in rows}) == 265
    counts = Counter(row["source_kind"] for row in rows)
    assert counts["phi2_v5_q5_phase_error"] == 99
    assert counts["qwen05b_lora_q4_basic_unsafe_accept"] == 16
    assert counts["naturalistic_conflict"] == 40
    assert counts["naturalistic_stale_phase"] == 30
    assert counts["naturalistic_ambiguous"] == 30
    assert all(row["dataset_version"] == "repair_pilot_a_v0.2" for row in rows)
    assert all(row["schema_version"] == 2 for row in rows)


def test_v01_rows_are_preserved_and_upgraded_with_split_only():
    v01_path = ROOT / "datasets" / "repair_pilot_a_v0.1.jsonl"
    v01 = {row["repair_id"]: row for row in (json.loads(x) for x in v01_path.read_text(encoding="utf-8").splitlines())}
    rows = load_rows()
    for row in rows:
        old = v01.get(row["repair_id"])
        if old is None:
            continue
        for key in ("source_kind", "system", "user", "phase_label", "raw", "expected", "context", "before"):
            assert row[key] == old[key], f"v0.1 content changed for {row['repair_id']}: {key}"
        assert row["split"] in {"train", "heldout"}
    assert sum(row["repair_id"].startswith(("PHI-", "QWEN-", "SYN-")) for row in rows) == 165


def test_stable_hash_split_distribution_and_no_empty_split():
    rows = load_rows()
    split_counts = Counter(row["split"] for row in rows)
    assert split_counts["train"] == 219
    assert split_counts["heldout"] == 46
    for source_kind in {
        "phi2_v5_q5_phase_error", "qwen05b_lora_q4_basic_unsafe_accept",
        "naturalistic_conflict", "naturalistic_stale_phase", "naturalistic_ambiguous",
    }:
        group = [row for row in rows if row["source_kind"] == source_kind]
        assert {"train", "heldout"} <= {row["split"] for row in group}


def test_naturalistic_boundary_labels_and_validator_behavior():
    rows = load_rows()
    conflict = [row for row in rows if row["source_kind"] == "naturalistic_conflict"]
    stale = [row for row in rows if row["source_kind"] == "naturalistic_stale_phase"]
    ambiguous = [row for row in rows if row["source_kind"] == "naturalistic_ambiguous"]

    assert len(conflict) == 40
    assert all(row["before"]["accepted_before"] for row in conflict)
    assert all(row["context"]["conflict"] for row in conflict)
    assert all(row["repair"]["gold_operator"] == "REQUEST_CLARIFICATION" for row in conflict)

    assert len(stale) == 30
    assert all(row["before"]["accepted_before"] for row in stale)
    assert all(row["context"]["stale_phase"] for row in stale)
    assert all(row["context"]["phase_age_s"] > row["context"]["phase_ttl_s"] for row in stale)
    assert all(row["repair"]["gold_operator"] == "FALLBACK_HOLD" for row in stale)

    assert len(ambiguous) == 30
    assert all(not row["before"]["accepted_before"] for row in ambiguous)
    assert all(row["context"]["ambiguous"] for row in ambiguous)
    assert all(row["repair"]["gold_operator"] == "REQUEST_CLARIFICATION" for row in ambiguous)


def test_expected_field_is_evaluation_only_and_repair_case_interface_excludes_it():
    rows = load_rows()
    case = RepairCase(
        raw=rows[0]["raw"], user=rows[0]["user"],
        phase_label=rows[0].get("phase_label"), context=rows[0]["context"],
    )
    assert not hasattr(case, "expected")
    assert "expected" not in case.__dict__
    # Every row still carries expected for offline evaluation only.
    assert all("expected" in row for row in rows)


def test_instruction_complexity_metadata_covers_new_rows():
    rows = load_rows()
    expected = {
        "naturalistic_conflict": "multi_target_conflict",
        "naturalistic_stale_phase": "temporal_context_conflict",
        "naturalistic_ambiguous": "referential_ambiguity",
    }
    for row in rows:
        if row["source_kind"] in expected:
            assert row["context"]["instruction_complexity"] == expected[row["source_kind"]]
