#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for 3D action smoothing and feed-forward math."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src" / "nodes" / "edge"))

from src.common.control_math_3d import (  # noqa: E402
    feedforward_velocity,
    limit_velocity_3d,
    smooth_action,
)
import mappo_bridge_math as bm  # noqa: E402


def _load_env_module():
    path = ROOT / "src" / "training" / "experiment_core_3d.py"
    spec = importlib.util.spec_from_file_location("experiment_core_3d_test", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["experiment_core_3d_test"] = module
    spec.loader.exec_module(module)
    return module


def test_smooth_zero_is_passthrough():
    prev = np.zeros((2, 3), dtype=np.float32)
    action = np.array([[0.4, -0.2, 0.1], [-1.0, 0.5, 0.0]], dtype=np.float32)
    out = smooth_action(prev, action, 0.1, 0.0, 0.0)
    assert np.allclose(out, action)


def test_feedforward_zero_matches_legacy_formula():
    v = np.array([[1.0, 2.0, 3.0], [-1.0, 0.0, 2.0]], dtype=np.float32)
    action = np.array([[0.5, -0.5, 0.0], [0.0, 1.0, -1.0]], dtype=np.float32)
    near = np.array([[1.0], [0.5]], dtype=np.float32)
    out = feedforward_velocity(v, action, np.zeros(3), near, 15.0, 0.1, 0.0)
    expected = v + action * 15.0 * 0.1 * near
    assert np.allclose(out, expected)


def test_feedforward_adds_leader_velocity_when_following():
    v = np.zeros((2, 3), dtype=np.float32)
    action = np.zeros((2, 3), dtype=np.float32)
    leader = np.array([1.0, 2.0, -0.5], dtype=np.float32)
    out = feedforward_velocity(
        v, action, leader, np.ones((2, 1)), 15.0, 0.1, 1.0,
        following_active=True)
    assert np.allclose(out, np.tile(leader, (2, 1)))


def test_feedforward_has_equilibrium_at_leader_velocity():
    leader = np.array([10.0, 10.0, 0.0], dtype=np.float32)
    v = np.tile(leader, (2, 1)).astype(np.float32)
    action = np.zeros((2, 3), dtype=np.float32)
    out = feedforward_velocity(
        v, action, leader, np.ones((2, 1)), 15.0, 0.1, 1.0,
        following_active=True)
    assert np.allclose(out, v)


def test_feedforward_is_gated_off_during_assembly():
    v = np.array([[1.0, 2.0, 3.0]], dtype=np.float32)
    action = np.array([[0.5, -0.5, 0.0]], dtype=np.float32)
    near = np.array([[1.0]], dtype=np.float32)
    leader = np.array([10.0, 0.0, 0.0], dtype=np.float32)
    out = feedforward_velocity(
        v, action, leader, near, 15.0, 0.1, 1.0, following_active=False)
    expected = v + action * 15.0 * 0.1 * near
    assert np.allclose(out, expected)


def test_lowpass_step_response():
    prev = np.zeros((1, 1), dtype=np.float32)
    action = np.ones((1, 1), dtype=np.float32)
    out = smooth_action(prev, action, 0.1, 0.2, 0.0)
    expected = 1.0 - np.exp(-0.1 / 0.2)
    assert out.shape == (1, 1)
    assert out[0, 0] == pytest.approx(expected, abs=1e-6)


def test_rate_limit_caps_vector_change():
    prev = np.zeros(3, dtype=np.float32)
    action = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    out = smooth_action(prev, action, 0.1, 0.0, 0.5)
    assert np.linalg.norm(out - prev) == pytest.approx(0.5, abs=1e-6)
    out2 = smooth_action(out, action, 0.1, 0.0, 0.5)
    assert np.allclose(out2, action)


def test_velocity_limit_split_axes():
    v = np.array([[30.0, 40.0, 20.0], [0.0, 0.0, -20.0]], dtype=np.float32)
    out = limit_velocity_3d(v, 15.0, 8.0)
    assert np.linalg.norm(out[0, :2]) == pytest.approx(15.0, abs=1e-5)
    assert out[0, 2] == pytest.approx(8.0)
    assert out[1, 2] == pytest.approx(-8.0)


def test_env_step_matches_bridge_formula_and_reset_clears_state():
    ec = _load_env_module()
    cfg = dict(ec.BASE_CFG)
    cfg.update({
        "n_agents": 4,
        "episodes": 1,
        "episode_len": 20,
        "device": "cpu",
        "feedforward_gain": 1.0,
        "action_tau": 0.2,
        "max_action_delta": 0.5,
        "actuator_tau": 0.0,
        "actuator_accel_max": 0.0,
    })
    env = ec.MovingLeaderFormationEnv3D(cfg)
    env.reset()
    env.action_prev[:] = 0.3
    env.reset()
    assert np.allclose(env.action_prev, 0.0)

    action = np.array([[0.8, -0.2, 0.1]] * 4, dtype=np.float32)
    v_before = env.vel.copy()
    targets_before = env.targets()
    following = bool(env.formation_complete)
    scales = np.ones_like(action)
    for i in range(env.n):
        err = float(np.linalg.norm(env.pos[i] - targets_before[i]))
        if not following and err < 10.0:
            scales[i] = max(0.1, err / 10.0)
    smoothed = smooth_action(
        env.action_prev, action, env.dt,
        cfg["action_tau"], cfg["max_action_delta"])
    env.step(action)
    feedforward_active = bool(following or np.linalg.norm(env.leader_vel) > 0.1)
    expected = limit_velocity_3d(
        feedforward_velocity(
            v_before, smoothed, env.leader_vel, scales,
            cfg["act_scale"], env.dt, cfg["feedforward_gain"],
            following_active=feedforward_active),
        cfg["max_speed"], cfg["max_vertical_speed"])
    assert np.allclose(env.vel, expected, atol=1e-5)
    assert np.allclose(env.action_prev, smoothed)

    bridge_cfg = dict(bm.BRIDGE_CFG_3D)
    bridge_cfg.update({
        "dt": env.dt,
        "act_scale": cfg["act_scale"],
        "max_speed": cfg["max_speed"],
        "max_vertical_speed": cfg["max_vertical_speed"],
        "feedforward_gain": cfg["feedforward_gain"],
    })
    bridge_out = bm.velocity_command_3d(
        v_before, smoothed, scales, bridge_cfg, env.leader_vel,
        feedforward_active)
    assert np.allclose(env.vel, bridge_out, atol=1e-5)


def test_leader_arrival_settle_window():
    ec = _load_env_module()
    cfg = dict(ec.BASE_CFG)
    cfg.update({
        "episode_len": 40,
        "leader_start": [0.0, 0.0, 40.0],
        "leader_target": [1.0, 0.0, 40.0],
        "leader_acceleration": 100.0,
        "leader_speed": 10.0,
        "leader_settle_steps": 5,
        "curriculum_static_episodes": 0,
        "curriculum_forced_start_step": 0,
    })
    env = ec.MovingLeaderFormationEnv3D(cfg)
    env.reset()
    reached_step = None
    terminated_step = None
    action = np.zeros((4, 3), dtype=np.float32)
    for step in range(1, 41):
        _, _, terminated, truncated, info = env.step(action)
        if info["leader_reached_goal"] and reached_step is None:
            reached_step = info["leader_reached_goal_step"]
        if terminated:
            terminated_step = step
            break
        if truncated:
            break
    assert reached_step is not None
    assert terminated_step == reached_step + 5


def test_altitude_abort_bounds_follow_controller_cfg():
    assert bm.altitude_abort_bounds({"min_altitude": 2.0, "max_altitude": 100.0}) == (1.0, 105.0)
    assert bm.altitude_abort_bounds({"min_altitude": 2.0, "max_altitude": 60.0}) == (1.0, 65.0)
    assert bm.altitude_abort_bounds({"min_altitude": 0.5, "max_altitude": 60.0}) == (0.0, 65.0)
