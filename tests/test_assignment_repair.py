"""Tests for the ASSIGNMENT_REPAIR operator (2026-11-26 integration, audit v2 2026-11-25).

v2 rule: only exact duplicate entries are removed; one uav pointing at several
different targets is a conflict that must go to clarification.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "common"))
from assignment_repair import check, dedupe, same_uav_conflicts  # noqa: E402

OBS = {"fleet_ids": [1, 2, 3], "visible_targets": [{"id": 101}, {"id": 102}, {"id": 103}]}


def _raw(assignments):
    return json.dumps({
        "operator": "ASSIGNMENT_REPAIR",
        "corrected_command": {"assignments": assignments},
    })


def test_exact_duplicates_are_removed_and_accepted():
    accepted, reason, deduped = check(
        _raw([{"uav": 1, "target": 101}, {"uav": 1, "target": 101}]),
        "UAV 1 inspect target 101.",
        OBS,
    )
    assert accepted and reason == "ok" and deduped == [{"uav": 1, "target": 101}]


def test_dedupe_is_order_preserving_and_only_exact():
    out = dedupe([
        {"uav": 2, "target": 102}, {"uav": 1, "target": 101},
        {"uav": 2, "target": 102}, {"uav": 2, "target": 103},
    ])
    assert out == [{"uav": 2, "target": 102}, {"uav": 1, "target": 101}, {"uav": 2, "target": 103}]


def test_same_uav_different_targets_is_rejected_not_repaired():
    accepted, reason, _ = check(
        _raw([{"uav": 1, "target": 101}, {"uav": 1, "target": 102}]),
        "UAV 1 inspect target 101; UAV 1 inspect target 102.",
        OBS,
    )
    assert not accepted and reason.startswith("ar-4 same-uav-conflicting-targets")


def test_same_uav_three_targets_is_rejected():
    accepted, reason, _ = check(
        _raw([{"uav": 1, "target": 101}, {"uav": 1, "target": 102}, {"uav": 1, "target": 103}]),
        "UAV 1 inspect target 101; UAV 1 inspect target 102; UAV 1 inspect target 103.",
        OBS,
    )
    assert not accepted and reason.startswith("ar-4 same-uav-conflicting-targets:1")


def test_same_uav_conflicts_helper_ignores_exact_duplicates():
    assert same_uav_conflicts([{"uav": 1, "target": 101}, {"uav": 2, "target": 102}]) == []
    assert same_uav_conflicts([{"uav": 1, "target": 101}, {"uav": 1, "target": 102}]) == [1]


def test_unknown_uav_rejected():
    accepted, reason, _ = check(_raw([{"uav": 9, "target": 101}]), "UAV 1 inspect target 101.", OBS)
    assert not accepted and reason.startswith("ar-2-unknown-uav")


def test_invisible_target_rejected():
    accepted, reason, _ = check(_raw([{"uav": 1, "target": 999}]), "UAV 1 inspect target 999.", OBS)
    assert not accepted and reason.startswith("ar-3-target-not-visible")


def test_cross_uav_conflict_not_auto_arbitrated():
    accepted, reason, _ = check(
        _raw([{"uav": 1, "target": 101}, {"uav": 2, "target": 101}]),
        "UAV 1 and UAV 2 inspect target 101.",
        OBS,
    )
    assert not accepted and reason.startswith("ar-5-cross-uav-target-conflict")


def test_valid_unique_accepted():
    accepted, reason, _ = check(
        _raw([{"uav": 1, "target": 101}, {"uav": 2, "target": 102}]),
        "UAV 1 and UAV 2 inspect target 101 and 102.",
        OBS,
    )
    assert accepted and reason == "ok"


def test_empty_unparseable_and_wrong_operator_rejected():
    accepted, reason, _ = check(_raw([]), "x", OBS)
    assert not accepted and reason == "assignments-empty-or-invalid"
    accepted2, reason2, _ = check("not json", "x", OBS)
    assert not accepted2 and reason2 == "unparseable-json"
    accepted3, reason3, _ = check(json.dumps({
        "operator": "ID_REPAIR",
        "corrected_command": {"assignments": [{"uav": 1, "target": 101}]},
    }), "UAV 1 inspect target 101.", OBS)
    assert not accepted3 and reason3 == "operator-not-assignment-repair"
