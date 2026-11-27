"""Tests for the hard split-leakage assertion (2026-11-25).

The frozen v0.3 / v0.4 generators only assert the four exact-leakage classes.
These tests pin the reusable assertion to the frozen datasets (so the known
template overlap stays disclosed) and check every leakage class on synthetic rows.
"""
import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "common"))
from split_leakage_audit import (  # noqa: E402
    EXACT_KEYS,
    SplitLeakageError,
    assert_split_disjoint,
    leakage_report,
    violations,
)

# the frozen datasets live in the SafePlan-UAV project; see docs/platform/01_目录与项目布局.md
DATASETS = ROOT / "projects" / "safeplan_uav" / "datasets"

V03_OVERLAP = [
    "ambiguous_reference_v1",
    "duplicate_assignment_v1",
    "legacy_phi2_v5_q5_phase_error",
    "model_schema_v1",
    "model_subject_v1",
    "model_target_v1",
]


def _load(name):
    with (DATASETS / name).open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _row(rid, split, template, user, raw, group=None, session=None):
    return {"repair_id": rid, "split": {"split": split, "split_group": group or f"g-{rid}"},
            "session_context": {"session_id": session or f"s-{rid}"},
            "provenance": {"template_id": template}, "input": {"user": user, "raw": raw}}


def test_frozen_v03_matches_the_disclosed_template_overlap():
    rows = _load("repair_pilot_a_v0.3.jsonl")
    report = leakage_report(rows)
    assert report["rows"] == {"train": 946, "heldout": 254}
    assert [report[key] for key in EXACT_KEYS] == [0, 0, 0, 0]
    assert report["template_overlap"] == 6
    assert report["template_overlap_ids"] == V03_OVERLAP
    summary = json.loads((DATASETS / "repair_pilot_a_v0.3_summary.json").read_text(encoding="utf-8"))
    assert summary["leakage_checks"]["template_overlap_ids"] == report["template_overlap_ids"]


def test_frozen_v03_fails_the_hard_assertion_by_default():
    rows = _load("repair_pilot_a_v0.3.jsonl")
    with pytest.raises(SplitLeakageError) as excinfo:
        assert_split_disjoint(rows)
    assert "template_overlap=6" in str(excinfo.value)
    # An explicit allowance is the only way a template-overlapping split can pass.
    assert assert_split_disjoint(rows, max_template_overlap=6)["template_overlap"] == 6
    with pytest.raises(SplitLeakageError):
        assert_split_disjoint(rows, max_template_overlap=5)


def test_frozen_v04_heldout_has_no_unseen_template():
    rows = _load("repair_pilot_a_v0.4.jsonl")
    report = leakage_report(rows)
    assert report["rows"] == {"train": 1586, "heldout": 160}
    assert [report[key] for key in EXACT_KEYS] == [0, 0, 0, 0]
    assert report["template_overlap"] == 8
    assert report["heldout_template_count"] == 8
    assert report["heldout_rows_on_unseen_templates"] == 0
    with pytest.raises(SplitLeakageError):
        assert_split_disjoint(rows)


def test_disjoint_split_passes_without_touching_rows():
    rows = [_row("t1", "train", "A", "UAV 1 go to (1, 2, 3)", "{a}"),
            _row("t2", "train", "B", "UAV 2 go to (4, 5, 6)", "{b}"),
            _row("h1", "heldout", "C", "UAV 3 go to (7, 8, 9)", "{c}"),
            _row("h2", "heldout", "D", "UAV 4 hold.", "{d}")]
    before = copy.deepcopy(rows)
    report = assert_split_disjoint(rows, name="synthetic")
    assert rows == before
    assert violations(report) == []
    assert report["heldout_rows_on_unseen_templates"] == 2


@pytest.mark.parametrize("mutate", [
    pytest.param(lambda r: {**r, "provenance": {"template_id": "A"}}, id="template"),
    pytest.param(lambda r: {**r, "input": {"user": "UAV 1 go to (1, 2, 3)", "raw": "{z}"}}, id="exact-user"),
    pytest.param(lambda r: {**r, "input": {"user": "uAV 1 go to(1, 2, 3)", "raw": "{z}"}}, id="exact-user-after-normalisation"),
    pytest.param(lambda r: {**r, "split": {"split": "heldout", "split_group": "g-t1"}}, id="split-group"),
    pytest.param(lambda r: {**r, "session_context": {"session_id": "s-t1"}}, id="session"),
])
def test_each_leakage_class_is_caught(mutate):
    rows = [_row("t1", "train", "A", "UAV 1 go to (1, 2, 3)", "{a}"),
            _row("h1", "heldout", "C", "UAV 3 go to (7, 8, 9)", "{c}")]
    assert assert_split_disjoint(rows)["template_overlap"] == 0
    with pytest.raises(SplitLeakageError):
        assert_split_disjoint([rows[0], mutate(rows[1])])


def test_pair_overlap_needs_both_user_and_raw():
    rows = [_row("t1", "train", "A", "UAV 1 go to (1, 2, 3)", "{a}"),
            _row("h1", "heldout", "C", "UAV 9 hold.", "{a}")]
    assert assert_split_disjoint(rows)["exact_user_raw_overlap"] == 0


def test_missing_template_id_is_rejected_rather_than_skipped():
    # A row without a template id would otherwise silently escape the template check.
    with pytest.raises(ValueError):
        leakage_report([_row("t1", "train", "A", "UAV 1 go to (1, 2, 3)", "{a}"),
                        {**_row("h1", "heldout", "C", "UAV 3 go to (7, 8, 9)", "{c}"), "provenance": {}}])


def test_unassigned_row_is_rejected():
    with pytest.raises(ValueError):
        leakage_report([_row("x", "validate", "A", "u", "r")])
