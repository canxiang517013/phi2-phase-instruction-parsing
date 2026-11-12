#!/usr/bin/env python3
"""Configuration loading and validation for the 3v3 pursuit-evasion game."""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any, Dict, Mapping

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CONFIG: Dict[str, Any] = {
    "seed": 20261103,
    "dynamics": {
        "model": "double_integrator",
        "integration_method": "semi_implicit_euler",
        "coordinate_frame": "ENU",
        "dt": 0.1,
        "max_speed": 15.0,
        "max_vertical_speed": 8.0,
        "accel_max": 3.0,
        "actuator_tau": 0.2,
    },
    "game": {
        "game_type": "general_sum",
        "n_red": 3,
        "n_blue": 3,
        "red_role": "pursuer",
        "blue_role": "evader",
        "red_policy": "mappo",
        "blue_policy": "rule_based",
        "opponent_update_mode": "fixed",
        "self_play_enabled": False,
        "episode_len": 600,
        "arena_xy": 120.0,
        "min_altitude": 5.0,
        "max_altitude": 60.0,
        "capture_radius": 15.0,
        "capture_hold_steps": 1,
        "capture_assignment": "any_to_any",
        "safe_zone_center": [85.0, 85.0],
        "safe_zone_radius": 12.0,
        "safe_zone_z_range": [5.0, 55.0],
        "termination_mode": "capture_or_escape_or_timeout",
        "simultaneous_event_priority": "safety_first",
        "collision_distance": 2.0,
        "red_rule_speed_factor": 0.95,
        "blue_rule_speed_factor": 0.2,
        "initial_positions": {
            "red": [[40.0, 40.0, 20.0], [48.0, 40.0, 20.0], [32.0, 40.0, 20.0]],
            "blue": [[60.0, 60.0, 20.0], [68.0, 60.0, 20.0], [52.0, 60.0, 20.0]],
        },
        "initial_position_jitter": 0.0,
    },
    "perception": {
        "enabled": True,
        "observation_mode": "local",
        "sensing_radius": 100.0,
        "horizontal_fov_deg": 360.0,
        "vertical_fov_deg": 180.0,
        "detection_probability": 1.0,
        "max_observed_agents": 5,
        "observation_noise_std": 0.0,
    },
    "communication": {
        "enabled": False,
        "communication_radius": 200.0,
        "communication_delay": 0.0,
        "packet_loss_rate": 0.0,
        "topology": "distance_based",
        "information_update_rate": 10.0,
        "observation_staleness_limit": 0.5,
    },
    "game_reward": {
        "w_capture": 10.0,
        "w_escape": 10.0,
        "w_distance_progress": 0.5,
        "w_team_cooperation": 0.2,
        "w_formation": 0.2,
        "w_collision": 10.0,
        "w_boundary": 5.0,
        "w_energy": 0.01,
        "reward_sharing_mode": "team",
        "reward_clip": 100.0,
    },
    "training": {
        "episodes": 200,
        "gamma": 0.99,
        "gae_lambda": 0.95,
        "actor_lr": 0.0001,
        "critic_lr": 0.0003,
        "clip_param": 0.2,
        "ppo_epochs": 4,
        "minibatch_size": 256,
        "entropy_coef": 0.002,
        "max_grad_norm": 1.0,
        "value_clip": 0.0,
        "reward_normalization": True,
        "log_std_init": -0.5,
        "critic_hidden": 256,
        "device": "cpu",
        "training_mode": "centralized_training",
        "parameter_sharing": "within_team",
        "critic_mode": "centralized",
        "rollout_length": 600,
        "self_play_enabled": False,
        "opponent_pool_size": 5,
        "opponent_sampling_mode": "uniform",
    },
    "evaluation": {
        "eval_interval": 50,
        "eval_episodes": 50,
        "capture_success_rate": True,
        "escape_success_rate": True,
        "mean_capture_time": True,
        "mean_team_reward": True,
        "min_inter_uav_distance": True,
        "collision_rate": True,
        "boundary_violation_rate": True,
        "formation_error": True,
        "communication_cost": True,
        "energy_proxy": True,
    },
    "visualization": {
        "enabled": True,
        "trajectory_episode": 0,
        "show_safe_zone": True,
        "show_boundary": True,
    },
}


def _deep_update(base: Dict[str, Any], override: Mapping[str, Any]) -> Dict[str, Any]:
    for key, value in override.items():
        if isinstance(value, Mapping) and isinstance(base.get(key), dict):
            _deep_update(base[key], value)
        else:
            base[key] = copy.deepcopy(value)
    return base


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_config(cfg: Mapping[str, Any]) -> None:
    dynamics = cfg["dynamics"]
    game = cfg["game"]
    perception = cfg["perception"]
    communication = cfg["communication"]
    reward = cfg["game_reward"]
    training = cfg["training"]

    _require(dynamics["model"] == "double_integrator", "only double_integrator is supported")
    _require(
        dynamics["integration_method"] in {"semi_implicit_euler", "euler"},
        "integration_method must be semi_implicit_euler or euler",
    )
    _require(dynamics["coordinate_frame"] == "ENU", "coordinate_frame must be ENU")
    _require(dynamics["dt"] > 0.0, "dt must be positive")
    _require(dynamics["accel_max"] > 0.0, "accel_max must be positive")
    _require(dynamics["actuator_tau"] >= 0.0, "actuator_tau must be non-negative")
    _require(dynamics["max_speed"] > 0.0, "max_speed must be positive")
    _require(dynamics["max_vertical_speed"] > 0.0, "max_vertical_speed must be positive")

    _require(game["n_red"] > 0 and game["n_blue"] > 0, "n_red and n_blue must be positive")
    _require(
        game["red_policy"] in {"mappo", "rule_based"}
        and game["blue_policy"] in {"mappo", "rule_based"},
        "policy must be mappo or rule_based",
    )
    _require(game["episode_len"] > 0, "episode_len must be positive")
    _require(game["arena_xy"] > 0.0, "arena_xy must be positive")
    _require(0.0 <= game["min_altitude"] < game["max_altitude"], "invalid altitude bounds")
    _require(game["capture_radius"] > 0.0, "capture_radius must be positive")
    _require(game["capture_hold_steps"] >= 1, "capture_hold_steps must be >= 1")
    _require(
        game["capture_assignment"] == "any_to_any",
        "only any_to_any capture assignment is supported",
    )
    _require(
        game["termination_mode"] == "capture_or_escape_or_timeout",
        "unsupported termination_mode",
    )
    _require(
        game["simultaneous_event_priority"] == "safety_first",
        "only safety_first event priority is supported",
    )
    _require(game["collision_distance"] > 0.0, "collision_distance must be positive")
    _require(
        0.0 <= game["red_rule_speed_factor"] <= 1.0,
        "red_rule_speed_factor must be in [0,1]",
    )
    _require(
        0.0 <= game["blue_rule_speed_factor"] <= 1.0,
        "blue_rule_speed_factor must be in [0,1]",
    )
    _require(
        game["safe_zone_z_range"][0] < game["safe_zone_z_range"][1],
        "safe_zone_z_range must be increasing",
    )
    _require(
        game["min_altitude"] <= game["safe_zone_z_range"][0]
        and game["safe_zone_z_range"][1] <= game["max_altitude"],
        "safe zone z range must be inside arena altitude bounds",
    )
    _require(
        len(game["safe_zone_center"]) == 2,
        "safe_zone_center must be [x, y]",
    )
    _require(
        max(abs(game["safe_zone_center"][0]), abs(game["safe_zone_center"][1]))
        + game["safe_zone_radius"]
        <= game["arena_xy"],
        "safe zone must be inside the horizontal arena",
    )
    red_pos = game["initial_positions"]["red"]
    blue_pos = game["initial_positions"]["blue"]
    _require(len(red_pos) == game["n_red"], "red initial positions count mismatch")
    _require(len(blue_pos) == game["n_blue"], "blue initial positions count mismatch")
    for team, positions in (("red", red_pos), ("blue", blue_pos)):
        for pos in positions:
            _require(len(pos) == 3, f"{team} initial position must have 3 coordinates")
            _require(
                abs(pos[0]) <= game["arena_xy"] and abs(pos[1]) <= game["arena_xy"],
                f"{team} initial position outside horizontal arena",
            )
            _require(
                game["min_altitude"] <= pos[2] <= game["max_altitude"],
                f"{team} initial position outside altitude bounds",
            )

    _require(perception["max_observed_agents"] >= 1, "max_observed_agents must be >= 1")
    _require(0.0 < perception["detection_probability"] <= 1.0, "invalid detection_probability")
    _require(perception["sensing_radius"] > 0.0, "sensing_radius must be positive")
    _require(0.0 <= perception["observation_noise_std"], "observation_noise_std must be >= 0")
    _require(
        0.0 <= communication["packet_loss_rate"] <= 1.0,
        "packet_loss_rate must be in [0, 1]",
    )
    _require(communication["information_update_rate"] > 0.0, "information_update_rate must be positive")
    _require(communication["communication_delay"] >= 0.0, "communication_delay must be >= 0")
    _require(
        communication["observation_staleness_limit"] >= 0.0,
        "observation_staleness_limit must be >= 0",
    )

    for key, value in reward.items():
        if key == "reward_sharing_mode":
            _require(value in {"team", "individual"}, "reward_sharing_mode must be team or individual")
        elif key == "reward_clip":
            _require(float(value) >= 0.0, "reward_clip must be >= 0")
        else:
            _require(float(value) >= 0.0, f"reward weight {key} must be >= 0")

    _require(training["rollout_length"] > 0, "rollout_length must be positive")
    _require(training["rollout_length"] <= game["episode_len"], "rollout_length cannot exceed episode_len")
    _require(training["minibatch_size"] > 0, "minibatch_size must be positive")
    _require(training["ppo_epochs"] > 0, "ppo_epochs must be positive")
    _require(training["gamma"] > 0.0 and training["gamma"] <= 1.0, "gamma must be in (0,1]")
    _require(0.0 < training["gae_lambda"] <= 1.0, "gae_lambda must be in (0,1]")
    _require(training["parameter_sharing"] == "within_team", "parameter_sharing must be within_team")
    _require(training["critic_mode"] == "centralized", "critic_mode must be centralized")
    _require(not training["self_play_enabled"], "self-play is intentionally out of scope for phase 1")


def load_config(path: str | Path | None = None, overrides: Mapping[str, Any] | None = None) -> Dict[str, Any]:
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    if path is not None:
        config_path = Path(path)
        if config_path.suffix.lower() != ".json":
            raise ValueError(
                "This project stores runtime configs as JSON; provide a .json file "
                "to avoid adding a PyYAML dependency."
            )
        if not config_path.is_absolute():
            config_path = ROOT / config_path
        with config_path.open(encoding="utf-8") as handle:
            _deep_update(cfg, json.load(handle))
    if overrides:
        _deep_update(cfg, overrides)
    validate_config(cfg)
    return cfg


def save_config(cfg: Mapping[str, Any], path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
