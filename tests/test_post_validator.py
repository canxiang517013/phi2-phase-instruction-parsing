"""Tests for the SafePlan semantic post-validator (audit release, 2026-11-25).

Rules: PV-1..4 (utterance-command consistency) + PV-6a/6c (operator-command
consistency).  The 11/23 PV-5 is intentionally absent.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "common"))
from post_validator import check, extract_user_ids, extract_user_target, extract_user_formation  # noqa: E402

RAW = json.dumps({"mode": "single-agent", "uav_ids": [1], "target": [13.1, -2.1, 17.3]})
USER = "UAV 1 and 5, assemble into a triangle and head to (13.1, -2.1, 17.3)."


def _p(op, cmd):
    return {"operator": op, "corrected_command": cmd, "action": None}


def test_extractors():
    assert extract_user_ids(USER) == [1, 5]
    assert extract_user_ids("UAV 1, 2 and 3, form a line.") == [1, 2, 3]
    assert extract_user_formation(USER) == "triangle"
    assert extract_user_target(USER) == [13.1, -2.1, 17.3]
    assert extract_user_target("go to (1, 2, 3) then (4, 5, 6)") is None


def test_consistent_proposal_passes():
    assert check(USER, RAW, _p("ID_REPAIR", {
        "mode": "swarm", "formation": "triangle", "uav_ids": [1, 5], "target": [13.1, -2.1, 17.3]})) == []


def test_multi_uav_utterance_with_single_agent_command():
    got = check(USER, RAW, _p("ID_REPAIR", {
        "mode": "single-agent", "formation": "free", "uav_ids": [1, 5], "target": [13.1, -2.1, 17.3]}))
    assert got == ["PV-1 mode-vs-utterance", "PV-3 formation-match"]


def test_wrong_id_set_and_wrong_target():
    assert "PV-2 id-set-match" in check(USER, RAW, _p("ID_REPAIR", {
        "mode": "swarm", "formation": "triangle", "uav_ids": [1], "target": [13.1, -2.1, 17.3]}))
    assert "PV-4 target-match" in check(USER, RAW, _p("ID_REPAIR", {
        "mode": "swarm", "formation": "triangle", "uav_ids": [1, 5], "target": [13.1, -2.1, 5.0]}))


def test_two_coordinate_triples_do_not_trigger_pv4():
    assert check("UAV 1 go to (1, 2, 3) then (4, 5, 6).", RAW,
                 _p("ID_REPAIR", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [4, 5, 6]})) == []


def test_illegal_operator_label_is_rejected():
    assert check(USER, RAW, _p("HOIST", {
        "mode": "swarm", "formation": "triangle", "uav_ids": [1, 5], "target": [13.1, -2.1, 17.3]})) == [
        "PV-6a illegal-operator"]


def test_clamp_must_change_the_target():
    raw = json.dumps({"mode": "single-agent", "uav_ids": [1], "target": [400.0, 0.0, 5.0]})
    assert check("UAV 1 head to (400, 0, 5).", raw,
                 _p("CLAMP", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [400.0, 0.0, 5.0]})) == [
        "PV-6c clamp-without-target-change"]
    assert check("UAV 1 hold position.", raw,
                 _p("CLAMP", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [300.0, 0.0, 5.0]})) == []


def test_drop_with_command_is_not_a_violation():
    assert check("UAV 1 head to (1, 2, 3).", RAW,
                 _p("DROP", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [1, 2, 3]})) == []


def test_non_dict_proposal_is_ignored():
    assert check(USER, RAW, None) == []
