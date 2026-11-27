#!/usr/bin/env python3
"""Tests for extended communication-pilot arms."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.run_direction_pilot import run_alloc_arm, run_comm_arm  # noqa: E402
from src.training.game_3v3_config import load_config  # noqa: E402


def test_extended_ttl20_has_five_arms_and_explicit_unsafe_metric():
    cfg = load_config("configs/game_3v3.json")
    cfg["game"]["episode_len"] = 60
    cfg["training"]["rollout_length"] = 60
    rows = run_comm_arm(cfg, episodes=1, base_seed=123, profile="extended_ttl20")
    assert len(rows) == 5
    assert {row["method"] for row in rows} == {
        "fresh_s30", "delay10_s30", "delay20_s40",
        "loss10_s40", "loss20_s50_safe",
    }
    for row in rows:
        assert row["profile"] == "extended_ttl20"
        assert row["stale_tick_count"] >= 0
        assert 0 <= row["unsafe_execution_ticks"] <= row["stale_tick_count"]
        assert row["blue_rule_speed_factor"] in {0.30, 0.40, 0.50}

    safe_row = next(row for row in rows if row["method"] == "loss20_s50_safe")
    assert safe_row["safe_fallback_ticks"] >= 0
    assert safe_row["unsafe_execution_ticks"] == 0


def test_legacy_comm_profile_remains_reproducible():
    cfg = load_config("configs/game_3v3.json")
    cfg["game"]["episode_len"] = 60
    cfg["training"]["rollout_length"] = 60
    rows = run_comm_arm(cfg, episodes=1, base_seed=123, profile="legacy")
    assert len(rows) == 5
    assert {row["method"] for row in rows} == {
        "fresh_25", "delay_20", "loss_20", "stale_naive", "stale_safe_hold",
    }


def test_factorial_profile_renders_speed_suffixed_labels():
    cfg = load_config("configs/game_3v3.json")
    cfg["game"]["episode_len"] = 60
    cfg["training"]["rollout_length"] = 60
    rows = run_comm_arm(
        cfg, episodes=1, base_seed=123, profile="factorial", speeds=(0.30, 0.50),
    )
    # 6 arms x 2 speeds = 12 episodes
    assert len(rows) == 12
    labels = {row["method"] for row in rows}
    assert {"fresh_s30", "loss20_s30", "fresh_s50", "loss20_safe_s50"} <= labels
    for row in rows:
        assert 0 <= row["unsafe_execution_ticks"] <= row["stale_tick_count"]
        if row["method"].endswith("_safe"):
            assert row["unsafe_execution_ticks"] == 0


def test_alloc_arm_dynamic_nearest_and_speed_override():
    cfg = load_config("configs/game_3v3.json")
    cfg["game"]["episode_len"] = 60
    cfg["training"]["rollout_length"] = 60
    rows = run_alloc_arm(
        cfg, episodes=1, base_seed=123,
        methods=["nearest_dynamic", "greedy"],
        update_interval=25, dynamic_nearest=True,
        red_speed=0.95, blue_speed=0.95,
    )
    assert len(rows) == 2
    by_method = {row["method"]: row for row in rows}
    assert "nearest_dynamic" in by_method and "greedy" in by_method
    for row in rows:
        assert row["red_speed"] == 0.95 and row["blue_speed"] == 0.95
        assert row["update_interval"] == 25
        assert row["dynamic_nearest"] == 1
        assert row["target_switch_count"] >= 0
