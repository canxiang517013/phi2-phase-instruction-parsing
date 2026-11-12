#!/usr/bin/env python3
"""Tests for the pure-Python 3v3 3-D pursuit-evasion environment."""
from __future__ import annotations

import importlib.util
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from src.training.experiment_core_3d import Rollout, SquashedGaussianActor, CentralizedCritic, ppo_update  # noqa: E402
from src.training.formation_3d_profiles import (  # noqa: E402
    FORMATION_PROFILES,
    apply_formation_profile,
)
from src.training.game_3v3_config import load_config, validate_config  # noqa: E402
from src.training.game_3v3_env import Game3v3Env  # noqa: E402


def game_env(overrides: dict | None = None) -> Game3v3Env:
    cfg = load_config("configs/game_3v3.json", overrides=overrides)
    return Game3v3Env(cfg)


def game_env_with_seed(seed: int) -> Game3v3Env:
    return game_env({"seed": seed})


def test_config_defaults_and_observation_dimensions():
    env = game_env()
    obs, state = env.reset()
    assert env.n_red == 3 and env.n_blue == 3 and env.n_agents == 6
    assert obs.shape == (env.n_agents, env.obs_dim)
    assert state.shape == (env.state_dim,)
    assert env.action_dim == 3
    assert np.all(np.isfinite(obs)) and np.all(np.isfinite(state))
    assert np.all(obs[:, -env.context_dim:] >= -1e-6)
    assert np.all(obs[:, -env.context_dim:] <= 1.0 + 1e-6)


def test_reset_is_reproducible_for_fixed_seed():
    env_a = game_env_with_seed(12345)
    env_b = game_env_with_seed(12345)
    obs_a, state_a = env_a.reset()
    obs_b, state_b = env_b.reset()
    assert np.allclose(obs_a, obs_b)
    assert np.allclose(state_a, state_b)
    for _ in range(5):
        actions = env_a.rule_actions()
        actions_b = env_b.rule_actions()
        assert np.allclose(actions, actions_b)
        oa, ra, ta, tr, ia = env_a.step(actions)
        ob, rb, tb, trb, ib = env_b.step(actions_b)
        assert np.allclose(oa, ob)
        assert np.allclose(ra, rb)
        assert ta == tb and tr == trb


def test_initial_positions_inside_bounds_and_separated():
    env = game_env()
    env.reset()
    positions = env.pos
    assert np.all(np.abs(positions[:, :2]) <= env.arena_xy + 1e-6)
    assert np.all(positions[:, 2] >= env.min_altitude)
    assert np.all(positions[:, 2] <= env.max_altitude)
    distances = [
        float(np.linalg.norm(positions[i] - positions[j]))
        for i in range(env.n_agents)
        for j in range(i + 1, env.n_agents)
    ]
    assert min(distances) > env.collision_distance


def test_capture_uses_3d_euclidean_distance():
    env = game_env(overrides={
        "game": {
            "initial_positions": {
                "red": [[0.0, 0.0, 20.0], [100.0, 0.0, 20.0], [-100.0, 0.0, 20.0]],
                "blue": [[10.0, 0.0, 20.0], [100.0, 100.0, 20.0], [-100.0, -100.0, 20.0]],
            },
        },
        "perception": {"horizontal_fov_deg": 360.0, "vertical_fov_deg": 180.0},
    })
    env.reset()
    actions = np.zeros((env.n_agents, 3), dtype=np.float32)
    _, rewards, terminated, truncated, info = env.step(actions)
    assert info["capture_count"] == 1
    assert bool(env.captured[3])
    assert not bool(env.captured[4]) and not bool(env.captured[5])
    assert info["capture_events"][0]["red"] == 0
    assert not terminated and not truncated
    assert np.all(rewards[:3] == rewards[0])
    assert np.all(rewards[3:] == rewards[3])


def test_capture_fails_when_only_horizontal_distance_is_short():
    env = game_env(overrides={
        "game": {
            "initial_positions": {
                "red": [[0.0, 0.0, 20.0], [100.0, 0.0, 20.0], [-100.0, 0.0, 20.0]],
                "blue": [[10.0, 0.0, 40.0], [100.0, 100.0, 20.0], [-100.0, -100.0, 20.0]],
            },
        },
    })
    env.reset()
    _, _, _, _, info = env.step(np.zeros((env.n_agents, 3), dtype=np.float32))
    assert info["capture_count"] == 0
    assert float(np.linalg.norm(env.pos[0] - env.pos[3])) > env.capture_radius


def test_safe_zone_is_a_vertical_cylinder():
    env = game_env(overrides={
        "game": {
            "initial_positions": {
                "red": [[-100.0, -100.0, 20.0], [-90.0, -100.0, 20.0], [-100.0, -90.0, 20.0]],
                "blue": [[85.0, 85.0, 20.0], [86.0, 85.0, 20.0], [85.0, 86.0, 20.0]],
            },
        },
    })
    env.reset()
    assert all(env._in_safe_zone(env.pos[i]) for i in env.blue_ids)
    _, _, terminated, _, info = env.step(np.zeros((env.n_agents, 3), dtype=np.float32))
    assert info["escape_count"] == 3
    assert terminated and info["outcome"] == "blue_wins"

    env2 = game_env(overrides={
        "game": {
            "initial_positions": {
                "red": [[-100.0, -100.0, 20.0], [-90.0, -100.0, 20.0], [-100.0, -90.0, 20.0]],
                "blue": [[85.0, 85.0, 57.0], [86.0, 85.0, 20.0], [85.0, 86.0, 20.0]],
            },
        },
    })
    env2.reset()
    assert not env2._in_safe_zone(env2.pos[3])
    assert env2._in_safe_zone(env2.pos[4])


def test_collision_has_priority_over_capture():
    env = game_env(overrides={
        "game": {
            "initial_positions": {
                "red": [[0.0, 0.0, 20.0], [100.0, 0.0, 20.0], [-100.0, 0.0, 20.0]],
                "blue": [[1.0, 0.0, 20.0], [100.0, 100.0, 20.0], [-100.0, -100.0, 20.0]],
            },
        },
    })
    env.reset()
    _, rewards, _, _, info = env.step(np.zeros((env.n_agents, 3), dtype=np.float32))
    assert info["collision_count"] >= 1
    assert info["capture_count"] == 0
    assert info["episode_collision_count"] >= 1
    assert rewards[0] < 0 and rewards[3] < 0


def test_timeout_truncates_and_blue_wins_without_capture():
    env = game_env(overrides={
        "game": {
            "episode_len": 3,
            "initial_positions": {
                "red": [[0.0, 0.0, 20.0], [8.0, 0.0, 20.0], [-8.0, 0.0, 20.0]],
                "blue": [[-100.0, -100.0, 20.0], [-92.0, -100.0, 20.0], [-100.0, -92.0, 20.0]],
            },
        },
        "game_reward": {"w_boundary": 0.0, "w_collision": 0.0},
        "training": {"rollout_length": 3},
    })
    env.reset()
    actions = np.zeros((env.n_agents, 3), dtype=np.float32)
    for _ in range(3):
        _, _, terminated, truncated, info = env.step(actions)
    assert not terminated and truncated
    assert info["outcome"] == "blue_wins"
    assert info["termination_reason"] == "timeout"


def test_team_reward_sharing_and_reward_components_are_logged():
    env = game_env()
    env.reset()
    actions = env.rule_actions()
    _, rewards, _, _, info = env.step(actions)
    assert np.all(rewards[:3] == rewards[0])
    assert np.all(rewards[3:] == rewards[3])
    assert set(info["reward_components"]) == {"red", "blue"}
    assert all(
        key in info["reward_components"]["red"]
        for key in ["capture", "escape", "progress", "cooperation", "formation", "collision", "boundary", "energy"]
    )


def test_unobservable_opponents_are_masked_out():
    env = game_env(overrides={
        "perception": {
            "enabled": True,
            "sensing_radius": 100.0,
            "horizontal_fov_deg": 60.0,
            "vertical_fov_deg": 180.0,
            "detection_probability": 1.0,
            "max_observed_agents": 5,
            "observation_noise_std": 0.0,
        },
        "communication": {"enabled": False},
        "game": {
            "initial_positions": {
                "red": [[0.0, 0.0, 20.0], [80.0, 0.0, 20.0], [-80.0, 0.0, 20.0]],
                "blue": [[20.0, 0.0, 20.0], [-20.0, 0.0, 20.0], [100.0, 100.0, 20.0]],
            },
        },
    })
    env.reset()
    env.obs()
    observed = env.last_observed_indices[0]
    assert 3 in observed  # blue in front of the +x heading
    assert 4 not in observed  # blue behind the +x heading is not leaked


def test_communication_can_share_teammate_state_without_sensor_fov():
    env = game_env(overrides={
        "perception": {
            "enabled": True,
            "sensing_radius": 10.0,
            "horizontal_fov_deg": 30.0,
            "vertical_fov_deg": 30.0,
            "detection_probability": 1.0,
            "max_observed_agents": 5,
            "observation_noise_std": 0.0,
        },
        "communication": {
            "enabled": True,
            "communication_radius": 100.0,
            "communication_delay": 0.0,
            "packet_loss_rate": 0.0,
        },
        "game": {
            "initial_positions": {
                "red": [[0.0, 0.0, 20.0], [0.0, -20.0, 20.0], [80.0, 0.0, 20.0]],
                "blue": [[100.0, 100.0, 20.0], [110.0, 100.0, 20.0], [90.0, 100.0, 20.0]],
            },
        },
    })
    env.reset()
    env.obs()
    assert 1 in env.last_observed_indices[0]  # teammate behind the +x FOV


def test_rule_policy_can_complete_a_short_episode_without_nan():
    env = game_env(overrides={"game": {"episode_len": 50}, "training": {"rollout_length": 50}})
    obs, state = env.reset()
    for _ in range(50):
        actions = env.rule_actions()
        obs, rewards, terminated, truncated, info = env.step(actions)
        assert actions.shape == (env.n_agents, 3)
        assert rewards.shape == (env.n_agents,)
        assert np.all(np.isfinite(obs)) and np.all(np.isfinite(rewards))
        if terminated or truncated:
            break
    assert info["outcome"] in {"red_wins", "blue_wins"}
    assert np.all(np.isfinite(env.pos)) and np.all(np.isfinite(env.vel))


def test_mappo_update_runs_on_3v3_rollout():
    from src.training.train_game_3v3 import build_rollout  # local import avoids CLI side effects

    cfg = load_config("configs/game_3v3.json")
    cfg = dict(cfg)
    cfg["training"] = dict(cfg["training"])
    cfg["training"].update({
        "rollout_length": 4,
        "episodes": 1,
        "device": "cpu",
        "minibatch_size": 4,
        "ppo_epochs": 1,
    })
    env = Game3v3Env(cfg)
    actor = SquashedGaussianActor(env.obs_dim, log_std_init=-0.5)
    critic = CentralizedCritic(env.state_dim, n_agents=env.n_red, hidden=32)
    actor_optimizer = __import__("torch").optim.Adam(actor.parameters(), lr=1e-4)
    critic_optimizer = __import__("torch").optim.Adam(critic.parameters(), lr=1e-4)
    rollout, info, reward = build_rollout(env, actor, critic, cfg["training"], "cpu")
    assert rollout.observations.shape == (4, env.n_red, env.obs_dim)
    assert rollout.states.shape == (4, env.state_dim)
    assert rollout.actions.shape == (4, env.n_red, 3)
    assert rollout.rewards.shape == (4, env.n_red)
    assert np.all(np.isfinite(rollout.observations))
    losses = ppo_update(
        actor, critic, actor_optimizer, critic_optimizer, rollout,
        0.002, {**cfg["training"], "n_agents": env.n_red},
    )
    assert all(np.isfinite(value) for value in losses.values())


def test_legacy_formation_env_still_runs():
    path = ROOT / "src" / "training" / "experiment_core_3d.py"
    spec = importlib.util.spec_from_file_location("experiment_core_3d_game_test", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["experiment_core_3d_game_test"] = module
    spec.loader.exec_module(module)
    cfg = dict(module.BASE_CFG)
    cfg.update({"episodes": 1, "episode_len": 10, "device": "cpu"})
    env = module.MovingLeaderFormationEnv3D(cfg)
    env.reset()
    obs, rewards, terminated, truncated, info = env.step(np.zeros((4, 3), dtype=np.float32))
    assert obs.shape == (4, 20)
    assert rewards.shape == (4,)
    assert not terminated and not truncated


@pytest.mark.parametrize("profile_name", sorted(FORMATION_PROFILES))
def test_formation_profiles_keep_tetrahedral_slots_in_envelope(profile_name):
    cfg = apply_formation_profile(
        {
            "min_altitude": 2.0,
            "leader_start": [0.0, 0.0, 40.0],
            "leader_target": [200.0, 200.0, 45.0],
            "formation_threshold": 25.0,
            "follow_error_threshold": 30.0,
            "terminal_follow_error_threshold": 30.0,
            "start_position_bounds": [-120, 120, -120, 120, 2, 100],
        },
        profile_name,
    )
    radius = float(cfg["formation_radius"])
    offset = radius / math.sqrt(3.0)
    for point in (cfg["leader_start"], cfg["leader_target"]):
        assert point[2] - offset >= cfg["min_altitude"]
        assert point[2] + offset <= cfg["safety_envelope"]["z_max"]
    assert cfg["safety_envelope"]["z_max"] <= cfg["max_altitude"]


def test_safe60_profile_uses_20m_radius_inside_60m_ceiling():
    cfg = apply_formation_profile(
        {
            "min_altitude": 2.0,
            "leader_start": [0.0, 0.0, 40.0],
            "leader_target": [200.0, 200.0, 45.0],
            "formation_threshold": 25.0,
            "follow_error_threshold": 30.0,
            "terminal_follow_error_threshold": 30.0,
            "start_position_bounds": [-120, 120, -120, 120, 2, 100],
        },
        "safe60",
    )
    assert cfg["formation_radius"] == pytest.approx(20.0)
    assert cfg["safety_envelope"]["z_max"] == pytest.approx(60.0)
    assert cfg["leader_target"][2] + cfg["formation_radius"] / math.sqrt(3.0) == pytest.approx(56.547, abs=1e-3)


def test_invalid_profile_rejects_unreachable_tetrahedron():
    bad = dict(FORMATION_PROFILES["safe60"])
    bad["formation_radius"] = 60.0
    from src.training.formation_3d_profiles import validate_formation_profile

    with pytest.raises(ValueError, match="above the safety ceiling"):
        validate_formation_profile({
            "formation_radius": 60.0,
            "min_altitude": 2.0,
            "max_altitude": 100.0,
            "safety_envelope": {"z_max": 60.0},
            "leader_start": [0.0, 0.0, 40.0],
            "leader_target": [200.0, 200.0, 45.0],
            "formation_threshold": 25.0,
            "follow_error_threshold": 30.0,
            "terminal_follow_error_threshold": 30.0,
        })
