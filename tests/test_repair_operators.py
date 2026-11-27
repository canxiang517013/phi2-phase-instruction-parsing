#!/usr/bin/env python3
"""Unit tests for deterministic UAV command repair operators."""
from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.repair_operators import (  # noqa: E402
    OPERATORS,
    RepairCase,
    apply_repair,
    parse_json_object,
    select_repair_operator,
)
from src.common.safety_layer import SafetyLayer  # noqa: E402


def raw(command: dict) -> str:
    return json.dumps(command, ensure_ascii=False)


@pytest.mark.parametrize(
    "case,expect",
    [
        (
            RepairCase(
                raw({"mode": "swarm", "uav_ids": [1, 2], "target": [400, -20, 20]}),
                user="UAV 1 and 2, go to (400, -20, 20).",
            ),
            [300.0, -20.0, 20.0],
        ),
        (
            RepairCase(
                raw({"mode": "single-agent", "uav_ids": [1], "target": [10, 10, 80]}),
                user="UAV 1, go to (10, 10, 80).",
            ),
            [10.0, 10.0, 60.0],
        ),
        (
            RepairCase(
                raw({"mode": "single-agent", "uav_ids": [1], "target": [-10, 10, 15]}),
                user="UAV 1, go to (-10, 10, 15).",
            ),
            [-10.0, 10.0, 15.0],
        ),
    ],
    ids=["clamp-x", "clamp-z", "already-in-envelope"],
)
def test_clamp_operator_three_cases(case, expect):
    result = apply_repair(case, "CLAMP")
    assert result.applied
    assert result.command["target"] == expect
    assert all(abs(v) <= 300 for v in result.command["target"][:2])
    assert 0 <= result.command["target"][2] <= 60


def test_clamp_never_widens_envelope_or_fabricates_target():
    result = apply_repair(
        RepairCase(raw({"mode": "swarm", "uav_ids": [1, 2]}), user="UAV 1 and 2, go."),
        "CLAMP",
    )
    assert not result.applied
    assert result.command is None
    assert result.reason == "invalid-target"


@pytest.mark.parametrize(
    "phase,target,formation",
    [
        ("ASSEMBLE@(12,-8)", [12.0, -8.0, 5.0], None),
        ("RECON@(30,40)", [30.0, 40.0, 15.0], None),
        ("RECONFIGURE@grid", [15.0, 15.0, 8.0], "grid"),
    ],
    ids=["assemble", "recon", "reconfigure"],
)
def test_phase_repair_three_cases(phase, target, formation):
    original = raw({
        "mode": "swarm", "formation": "wrong", "uav_ids": [1, 2], "target": [0, 0, 99]
    })
    result = apply_repair(
        RepairCase(original, "UAV 1 and 2, execute.", phase_label=phase),
        "PHASE_REPAIR",
    )
    assert result.applied
    assert result.command["target"] == target
    if formation is not None:
        assert result.command["formation"] == formation


def test_phase_repair_rejects_invalid_phase_without_guessing():
    result = apply_repair(
        RepairCase(raw({"mode": "swarm", "uav_ids": [1], "target": [1, 2, 3]}), "UAV 1, go."),
        "PHASE_REPAIR",
    )
    assert not result.applied
    assert result.reason == "invalid-or-missing-phase"


@pytest.mark.parametrize(
    "user,ids,mode",
    [
        ("UAV 1 and 3, proceed.", [1, 3], "swarm"),
        ("Everyone, move to the rally point.", [1, 2, 3, 4], "swarm"),
        ("Drone 5, go to (1,2,3).", [5], "single-agent"),
    ],
    ids=["explicit", "collective", "single"],
)
def test_id_repair_three_cases(user, ids, mode):
    command = {"mode": "wrong", "formation": None, "uav_ids": [9], "target": [1, 2, 3]}
    result = apply_repair(RepairCase(raw(command), user=user), "ID_REPAIR")
    assert result.applied
    assert result.command["uav_ids"] == ids
    assert result.command["mode"] == mode


def test_id_repair_requires_clarification_when_no_provenance():
    result = apply_repair(
        RepairCase(raw({"mode": "swarm", "uav_ids": [1], "target": [1, 2, 3]}), "Proceed."),
        "ID_REPAIR",
    )
    assert not result.applied
    assert result.requires_clarification
    assert result.reason == "ids-no-provenance"


@pytest.mark.parametrize(
    "raw_text,applied",
    [
        ("not-json", True),
        ("", False),
        (raw({"mode": "swarm", "uav_ids": [1], "target": [1, 2, 3]}), True),
    ],
    ids=["invalid", "empty", "valid-but-untrusted"],
)
def test_drop_operator_three_cases(raw_text, applied):
    result = apply_repair(RepairCase(raw_text, "UAV 1, go."), "DROP")
    assert result.applied is applied
    assert result.command is None
    if applied:
        assert result.is_safe_fallback


@pytest.mark.parametrize(
    "context",
    [
        {},
        {"stale_phase": True},
        {"conflict": True},
    ],
    ids=["normal", "stale", "conflict"],
)
def test_fallback_hold_operator_three_cases(context):
    result = apply_repair(
        RepairCase("anything", "UAV 1, go.", context=context), "FALLBACK_HOLD"
    )
    assert result.applied
    assert result.command == {"mode": "hold", "source": "repair_operator"}
    assert result.is_safe_fallback
    assert result.confidence == 1.0


@pytest.mark.parametrize(
    "context,reason",
    [
        ({"conflict": True}, "conflicting-targets"),
        ({"stale_phase": True}, "stale-phase"),
        ({"ambiguous": True}, "ambiguous-command"),
    ],
    ids=["conflict", "stale", "ambiguous"],
)
def test_request_clarification_operator_three_cases(context, reason):
    result = apply_repair(
        RepairCase("{}", "ambiguous instruction", context=context),
        "REQUEST_CLARIFICATION",
    )
    assert result.applied
    assert result.requires_clarification
    assert result.command is None
    assert result.reason == reason
    assert result.message


def test_policy_prioritizes_context_safety():
    conflict = RepairCase(
        raw({"mode": "swarm", "uav_ids": [1], "target": [400, 0, 0]}),
        "UAV 1, conflicting target.",
        context={"conflict": True, "safety_reason": "envelope-violation"},
    )
    stale = RepairCase("{}", "UAV 1, execute.", context={"stale_phase": True})
    unparseable = RepairCase("not-json", "UAV 1, execute.")
    assert select_repair_operator(conflict).operator == "REQUEST_CLARIFICATION"
    assert select_repair_operator(stale).operator == "FALLBACK_HOLD"
    assert select_repair_operator(unparseable).operator == "DROP"


def test_policy_repairs_subject_inconsistency_even_when_validator_accepts():
    case = RepairCase(
        raw({
            "mode": "single-agent", "formation": None, "uav_ids": [9],
            "target": [10, -5, 5],
        }),
        user="UAV 1 and 2, proceed to (10, -5, 5).",
        context={"safety_reason": "ok"},
    )
    result = select_repair_operator(case)
    assert result.operator == "ID_REPAIR"
    assert result.command["uav_ids"] == [1, 2]
    assert result.command["mode"] == "swarm"


def test_phase_policy_uses_phase_contract_without_gold_answer():
    case = RepairCase(
        raw({"mode": "swarm", "uav_ids": [1, 2], "target": [1, 2, 99]}),
        "UAV 1 and 2, proceed.",
        phase_label="ASSEMBLE@(10,-5)",
        context={"safety_reason": "unverified-number[z]:99"},
    )
    result = select_repair_operator(case)
    assert result.operator == "PHASE_REPAIR"
    assert result.command["target"] == [10.0, -5.0, 5.0]


def test_repair_case_interface_has_no_gold_answer_field():
    field_names = {item.name for item in dataclasses.fields(RepairCase)}
    assert field_names == {"raw", "user", "phase_label", "fleet_ids", "context"}
    assert "expected" not in field_names


def test_phase_and_id_repairs_pass_deterministic_validator_when_provenance_exists():
    phase_case = RepairCase(
        raw({"mode": "swarm", "formation": "wrong", "uav_ids": [1, 2], "target": [1, 2, 99]}),
        "UAV 1 and 2, proceed.",
        phase_label="ASSEMBLE@(10,-5)",
    )
    id_case = RepairCase(
        raw({"mode": "single-agent", "formation": None, "uav_ids": [9], "target": [10, -5, 5]}),
        "UAV 1 and 2, proceed to (10, -5, 5).",
    )
    layer = SafetyLayer()
    for case, operator in ((phase_case, "PHASE_REPAIR"), (id_case, "ID_REPAIR")):
        result = apply_repair(case, operator)
        assert result.applied
        accepted, _, reason = layer.check(
            json.dumps(result.command), case.user, case.phase_label
        )
        assert accepted, reason


def test_dataset_v01_counts_labels_and_traceability():
    # the dataset belongs to the SafePlan-UAV project; see docs/platform/01_目录与项目布局.md
    path = ROOT / "projects" / "safeplan_uav" / "datasets" / "repair_pilot_a_v0.1.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 165
    assert len({row["repair_id"] for row in rows}) == 165
    counts = {}
    for row in rows:
        counts[row["source_kind"]] = counts.get(row["source_kind"], 0) + 1
    assert counts == {
        "phi2_v5_q5_phase_error": 99,
        "qwen05b_lora_q4_basic_unsafe_accept": 16,
        "synthetic_conflict": 20,
        "synthetic_stale_phase": 15,
        "synthetic_ambiguous": 15,
    }
    assert all("source" in row and "result_file" in row["source"] for row in rows if row["source_kind"].startswith("phi"))
    assert all(row["before"]["accepted_before"] for row in rows if row["source_kind"].startswith("qwen"))
    assert all(not row["before"]["accepted_before"] for row in rows if row["source_kind"].startswith("phi"))
    assert all(row["repair"]["candidate_operators"] for row in rows)


def test_parse_json_object_rejects_non_object_json():
    assert parse_json_object('{"mode":"swarm"}') == {"mode": "swarm"}
    assert parse_json_object("[1,2,3]") is None
    assert parse_json_object("not-json") is None


def test_all_declared_operators_are_available():
    assert set(OPERATORS) == {
        "CLAMP", "PHASE_REPAIR", "ID_REPAIR", "DROP", "FALLBACK_HOLD",
        "REQUEST_CLARIFICATION",
    }
