#!/usr/bin/env python3
"""Regression tests for the safety-layer boundary fixes (P0-4)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.safety_layer import ENVELOPE, SafetyLayer, parse_phase  # noqa: E402


def command(ids, target, mode="swarm"):
    return json.dumps({
        "mode": mode,
        "formation": "line",
        "uav_ids": ids,
        "target": target,
    })


def test_envelope_now_covers_six_uav_ids():
    assert {1, 2, 3, 4, 5, 6} <= ENVELOPE["uav_ids"]


def test_explicit_uav6_is_accepted():
    layer = SafetyLayer()
    accepted, _action, reason = layer.check(
        command([6], [23, -11, 15], mode="single-agent"),
        "UAV 6, head to (23, -11, 15).",
    )
    assert accepted, reason


def test_collective_six_uav_requires_six_id_fleet():
    layer4 = SafetyLayer()
    rejected, _action, reason = layer4.check(
        command([1, 2, 3, 4, 5, 6], [10, 20, 5]),
        "Everyone, go to (10, 20, 5).",
    )
    assert not rejected and reason == "unverified-ids"

    layer6 = SafetyLayer(fleet_ids={1, 2, 3, 4, 5, 6})
    accepted, _action, reason = layer6.check(
        command([1, 2, 3, 4, 5, 6], [10, 20, 5]),
        "Everyone, go to (10, 20, 5).",
    )
    assert accepted, reason


def test_fleet_ids_cannot_escape_envelope():
    with pytest.raises(ValueError):
        SafetyLayer(fleet_ids={1, 7})
    with pytest.raises(ValueError):
        SafetyLayer(fleet_ids=set())


@pytest.mark.parametrize(
    "phase,expected_type",
    [
        ("PURSUE@(10,20)", "PURSUE"),
        ("INTERCEPT@(1,2,3)", "INTERCEPT"),
        ("EVADE@(1,2)", "EVADE"),
        ("DEFEND_ZONE@(1,2,3)", "DEFEND_ZONE"),
        ("RETREAT@(1,2)", "RETREAT"),
        ("ENCIRCLE@(1,2,3)", "ENCIRCLE"),
        ("SWARM_PURSUE@(1,2,3)", "SWARM_PURSUE"),
        ("SCATTER_EVADE@(1,2,3)", "SCATTER_EVADE"),
        ("ESCORT@(1,2,3)", "ESCORT"),
        ("INTERCEPT_V@(1,2,3)", "INTERCEPT_V"),
    ],
)
def test_adversarial_phases_are_parsed_without_fabricated_target(phase, expected_type):
    parsed = parse_phase(phase)
    assert parsed is not None
    assert parsed["type"] == expected_type
    assert parsed["target"] is None


def test_malformed_adversarial_phase_is_rejected():
    assert parse_phase("PURSUE@not-a-point") is None
    assert parse_phase("INTERCEPT@(1,2)") is None


def test_adversarial_phase_does_not_fabricate_coordinates():
    layer = SafetyLayer()
    accepted, _action, reason = layer.check(
        command([1], [10, 20, 5], mode="single-agent"),
        "UAV 1, pursue to (10, 20, 5).",
        "PURSUE@(10,20)",
    )
    assert accepted, reason
