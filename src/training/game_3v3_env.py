#!/usr/bin/env python3
"""Pure-Python 3v3 3-D pursuit-evasion environment.

The environment is intentionally independent from the ROS referee/PX4 bridge:
it provides the same game semantics in ENU coordinates for training and tests.
Red agents are pursuers; blue agents are evaders.  Only red actions are learned
by MAPPO in phase 1; blue actions come from a deterministic rule policy.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np


def _safe_norm(vec: np.ndarray) -> float:
    return float(np.linalg.norm(vec))


def _normalize(vec: np.ndarray, fallback: Optional[np.ndarray] = None) -> np.ndarray:
    norm = _safe_norm(vec)
    if norm <= 1e-9:
        if fallback is None:
            return np.zeros_like(vec, dtype=np.float32)
        return np.asarray(fallback, dtype=np.float32)
    return (vec / norm).astype(np.float32)


def _wrap_pi(angle: float) -> float:
    return (angle + math.pi) % (2.0 * math.pi) - math.pi


class Game3v3Env:
    """Six-agent 3-D general-sum game with configurable perception/communication."""

    def __init__(self, cfg: Mapping[str, Any]):
        self.cfg = cfg
        self.game = cfg["game"]
        self.dynamics = cfg["dynamics"]
        self.perception_cfg = cfg["perception"]
        self.communication_cfg = cfg["communication"]
        self.reward_cfg = cfg["game_reward"]

        self.n_red = int(self.game["n_red"])
        self.n_blue = int(self.game["n_blue"])
        self.n_agents = self.n_red + self.n_blue
        self.red_ids = np.arange(self.n_red, dtype=np.int64)
        self.blue_ids = np.arange(self.n_red, self.n_agents, dtype=np.int64)
        self.team = np.asarray([0] * self.n_red + [1] * self.n_blue, dtype=np.int64)

        self.dt = float(self.dynamics["dt"])
        self.max_speed = float(self.dynamics["max_speed"])
        self.max_vertical_speed = float(self.dynamics["max_vertical_speed"])
        self.accel_max = float(self.dynamics["accel_max"])
        self.actuator_tau = float(self.dynamics["actuator_tau"])
        self.integration_method = str(self.dynamics["integration_method"])

        self.episode_len = int(self.game["episode_len"])
        self.arena_xy = float(self.game["arena_xy"])
        self.min_altitude = float(self.game["min_altitude"])
        self.max_altitude = float(self.game["max_altitude"])
        self.alt_span = max(self.max_altitude - self.min_altitude, 1e-6)
        self.capture_radius = float(self.game["capture_radius"])
        self.capture_hold_steps = int(self.game["capture_hold_steps"])
        self.collision_distance = float(self.game["collision_distance"])
        self.red_rule_speed_factor = float(self.game.get("red_rule_speed_factor", 0.95))
        self.blue_rule_speed_factor = float(self.game.get("blue_rule_speed_factor", 0.25))
        self.safe_center = np.asarray(self.game["safe_zone_center"], dtype=np.float32)
        self.safe_radius = float(self.game["safe_zone_radius"])
        self.safe_z_min, self.safe_z_max = [
            float(v) for v in self.game["safe_zone_z_range"]
        ]

        self.seed = int(cfg.get("seed", 0))
        self.reset_index = -1
        self.rng = np.random.default_rng(self.seed)
        self._initial_positions = {
            "red": np.asarray(self.game["initial_positions"]["red"], dtype=np.float32),
            "blue": np.asarray(self.game["initial_positions"]["blue"], dtype=np.float32),
        }
        self.initial_pair_distances = {
            team: self._pairwise_distances(self._initial_positions[team])
            for team in ("red", "blue")
        }

        self.max_observed = int(self.perception_cfg["max_observed_agents"])
        self.self_dim = 8
        self.goal_dim = 4
        self.slot_dim = 9
        self.context_dim = 5
        self.obs_dim = self.self_dim + self.goal_dim + self.slot_dim * self.max_observed + self.context_dim
        self.state_dim = (
            self.n_agents * 3 * 2
            + self.n_agents * 2
            + self.n_agents * 3
            + 1
            + 1
            + 1
            + 2
            + 1
            + 2
        )
        self.action_dim = 3

        self.comm_interval = max(
            1,
            int(round(1.0 / (float(self.communication_cfg["information_update_rate"]) * self.dt))),
        )
        self.comm_delay_steps = max(
            0,
            int(round(float(self.communication_cfg["communication_delay"]) / self.dt)),
        )

        self.pos = np.zeros((self.n_agents, 3), dtype=np.float32)
        self.vel = np.zeros((self.n_agents, 3), dtype=np.float32)
        self.accel = np.zeros((self.n_agents, 3), dtype=np.float32)
        self.active = np.ones(self.n_agents, dtype=bool)
        self.captured = np.zeros(self.n_agents, dtype=bool)
        self.escaped = np.zeros(self.n_agents, dtype=bool)
        self.capture_hold = np.zeros(self.n_agents, dtype=np.int64)
        self.t = 0
        self.capture_count = 0
        self.escape_count = 0
        self.capture_events: List[Dict[str, Any]] = []
        self.escape_events: List[Dict[str, Any]] = []
        self.outcome = "ongoing"
        self.winner: Optional[str] = None
        self.termination_reason: Optional[str] = None
        self.episode_collision_count = 0
        self.episode_boundary_violations = 0
        self.episode_energy = 0.0
        self.episode_comm_messages = 0
        self.min_inter_uav_distance = float("inf")
        self.reward_components_history: List[Dict[str, Dict[str, float]]] = []
        self.history: List[np.ndarray] = []
        self.comm_state = np.zeros((self.n_agents, 6), dtype=np.float32)
        self.comm_lost = np.zeros(self.n_agents, dtype=bool)
        self.last_observed_indices: List[List[int]] = [[] for _ in range(self.n_agents)]
        self.reset()

    # ------------------------------------------------------------------
    # Geometry / helpers
    # ------------------------------------------------------------------
    def _pairwise_distances(self, positions: np.ndarray) -> np.ndarray:
        n = positions.shape[0]
        out = np.zeros((n, n), dtype=np.float32)
        for i in range(n):
            for j in range(i + 1, n):
                d = float(np.linalg.norm(positions[i] - positions[j]))
                out[i, j] = out[j, i] = d
        return out

    def _alt_mid(self) -> float:
        return 0.5 * (self.safe_z_min + self.safe_z_max)

    def _safe_target(self) -> np.ndarray:
        return np.array([self.safe_center[0], self.safe_center[1], self._alt_mid()], dtype=np.float32)

    def _active_ids(self, team: Optional[int] = None) -> np.ndarray:
        ids = np.arange(self.n_agents)
        if team is not None:
            ids = ids[self.team == team]
        return ids[self.active[ids]]

    def _nearest_active(self, i: int, opponent: bool = True) -> Optional[int]:
        own_team = int(self.team[i])
        candidates = self._active_ids(1 - own_team if opponent else own_team)
        candidates = candidates[candidates != i]
        if candidates.size == 0:
            return None
        distances = np.linalg.norm(self.pos[candidates] - self.pos[i], axis=1)
        return int(candidates[int(np.argmin(distances))])

    def _nearest_red_distance(self, i: int) -> float:
        reds = self._active_ids(0)
        if reds.size == 0:
            return float("inf")
        return float(np.min(np.linalg.norm(self.pos[reds] - self.pos[i], axis=1)))

    def _team_near_distances(self, team: int) -> np.ndarray:
        if team == 0:
            blues = self._active_ids(1)
            out = np.full(self.n_red, float("inf"), dtype=np.float32)
            if blues.size == 0:
                return out
            for i in self._active_ids(0):
                out[i] = float(np.min(np.linalg.norm(self.pos[blues] - self.pos[i], axis=1)))
            return out
        out = np.full(self.n_blue, float("inf"), dtype=np.float32)
        for i in self._active_ids(1):
            out[i - self.n_red] = float(
                np.linalg.norm(self.pos[i] - self._safe_target())
            )
        return out

    def _in_safe_zone(self, pos: np.ndarray) -> bool:
        horizontal = float(np.linalg.norm(pos[:2] - self.safe_center))
        return (
            horizontal <= self.safe_radius
            and self.safe_z_min <= float(pos[2]) <= self.safe_z_max
        )

    def _in_fov(self, i: int, j: int) -> bool:
        if not bool(self.perception_cfg["enabled"]):
            return False
        horizontal_fov = float(self.perception_cfg["horizontal_fov_deg"])
        vertical_fov = float(self.perception_cfg["vertical_fov_deg"])
        delta = self.pos[j] - self.pos[i]
        horizontal_dist = float(np.linalg.norm(delta[:2]))
        if horizontal_fov < 359.9:
            heading = math.atan2(float(self.vel[i, 1]), float(self.vel[i, 0]))
            if _safe_norm(self.vel[i]) < 0.1:
                heading = 0.0
            bearing = math.atan2(float(delta[1]), float(delta[0]))
            if abs(_wrap_pi(bearing - heading)) > math.radians(horizontal_fov) * 0.5:
                return False
        if vertical_fov < 179.9 and horizontal_dist > 1e-9:
            vertical_angle = math.atan2(float(delta[2]), horizontal_dist)
            if abs(vertical_angle) > math.radians(vertical_fov) * 0.5:
                return False
        return True

    def _can_sense(self, i: int, j: int) -> bool:
        if not bool(self.perception_cfg["enabled"]):
            return False
        distance = float(np.linalg.norm(self.pos[j] - self.pos[i]))
        if distance > float(self.perception_cfg["sensing_radius"]):
            return False
        if not self._in_fov(i, j):
            return False
        probability = float(self.perception_cfg["detection_probability"])
        return probability >= 1.0 or bool(self.rng.random() < probability)

    def _can_communicate(self, i: int, j: int) -> bool:
        if not bool(self.communication_cfg["enabled"]):
            return False
        if int(self.team[i]) != int(self.team[j]):
            return False
        if float(self.communication_cfg["communication_delay"]) > float(
            self.communication_cfg["observation_staleness_limit"]
        ):
            return False
        if bool(self.comm_lost[j]):
            return False
        return float(np.linalg.norm(self.pos[j] - self.pos[i])) <= float(
            self.communication_cfg["communication_radius"]
        )

    # ------------------------------------------------------------------
    # Reset / observations / state
    # ------------------------------------------------------------------
    def reset(self) -> Tuple[np.ndarray, np.ndarray]:
        self.reset_index += 1
        self.rng = np.random.default_rng(np.random.SeedSequence([self.seed, self.reset_index]))
        jitter = float(self.game.get("initial_position_jitter", 0.0))
        self.pos = np.vstack([
            self._initial_positions["red"],
            self._initial_positions["blue"],
        ]).astype(np.float32)
        if jitter > 0.0:
            self.pos += self.rng.normal(0.0, jitter, size=self.pos.shape).astype(np.float32)
        self.pos[:, 0] = np.clip(self.pos[:, 0], -self.arena_xy, self.arena_xy)
        self.pos[:, 1] = np.clip(self.pos[:, 1], -self.arena_xy, self.arena_xy)
        self.pos[:, 2] = np.clip(self.pos[:, 2], self.min_altitude, self.max_altitude)
        self.vel = np.zeros((self.n_agents, 3), dtype=np.float32)
        self.accel = np.zeros((self.n_agents, 3), dtype=np.float32)
        self.active = np.ones(self.n_agents, dtype=bool)
        self.captured = np.zeros(self.n_agents, dtype=bool)
        self.escaped = np.zeros(self.n_agents, dtype=bool)
        self.capture_hold = np.zeros(self.n_agents, dtype=np.int64)
        self.t = 0
        self.capture_count = 0
        self.escape_count = 0
        self.capture_events = []
        self.escape_events = []
        self.outcome = "ongoing"
        self.winner = None
        self.termination_reason = None
        self.episode_collision_count = 0
        self.episode_boundary_violations = 0
        self.episode_energy = 0.0
        self.episode_comm_messages = 0
        self.min_inter_uav_distance = float("inf")
        self.reward_components_history = []
        self.history = []
        self.comm_state = np.concatenate([self.pos, self.vel], axis=1).astype(np.float32)
        self.comm_lost = np.zeros(self.n_agents, dtype=bool)
        self.last_observed_indices = [[] for _ in range(self.n_agents)]
        self.history.append(self.comm_state.copy())
        return self.obs(), self.global_state()

    def obs(self) -> np.ndarray:
        observations = []
        self.last_observed_indices = [[] for _ in range(self.n_agents)]
        for i in range(self.n_agents):
            own = np.concatenate([
                self.pos[i] / np.array([self.arena_xy, self.arena_xy, self.alt_span], dtype=np.float32),
                self.vel[i] / np.array([self.max_speed, self.max_speed, self.max_vertical_speed], dtype=np.float32),
                [1.0, 0.0] if self.team[i] == 0 else [0.0, 1.0],
            ]).astype(np.float32)

            if self.team[i] == 0:
                target_id = self._nearest_active(i, opponent=True)
                if target_id is None:
                    goal_pos = self.pos[i]
                else:
                    goal_pos = self.pos[target_id]
            else:
                goal_pos = self._safe_target()
            goal_delta = goal_pos - self.pos[i]
            goal = np.concatenate([
                goal_delta / np.array([self.arena_xy, self.arena_xy, self.alt_span], dtype=np.float32),
                [float(np.linalg.norm(goal_delta)) / self.arena_xy],
            ]).astype(np.float32)

            candidates = [
                j for j in range(self.n_agents)
                if j != i and self.active[j] and (self._can_sense(i, j) or self._can_communicate(i, j))
            ]
            candidates.sort(key=lambda j: float(np.linalg.norm(self.pos[j] - self.pos[i])))
            slots = []
            for j in candidates[: self.max_observed]:
                use_comm = (
                    bool(self.communication_cfg["enabled"])
                    and int(self.team[i]) == int(self.team[j])
                    and self._can_communicate(i, j)
                )
                if use_comm:
                    other_pos = self.comm_state[j, :3]
                    other_vel = self.comm_state[j, 3:6]
                else:
                    other_pos = self.pos[j]
                    other_vel = self.vel[j]
                rel_pos = (other_pos - self.pos[i]) / np.array(
                    [self.arena_xy, self.arena_xy, self.alt_span], dtype=np.float32
                )
                rel_vel = (other_vel - self.vel[i]) / np.array(
                    [self.max_speed, self.max_speed, self.max_vertical_speed], dtype=np.float32
                )
                slots.append(np.concatenate([
                    rel_pos,
                    rel_vel,
                    [1.0 if self.team[i] == self.team[j] else -1.0],
                    [1.0],
                    [1.0],
                ]))
                self.last_observed_indices[i].append(j)
            while len(slots) < self.max_observed:
                slots.append(np.zeros(self.slot_dim, dtype=np.float32))
            observed = np.concatenate(slots).astype(np.float32)

            context = np.array([
                float(self.t) / max(float(self.episode_len), 1.0),
                float(np.sum(self.active & (self.team == 0))) / max(self.n_red, 1),
                float(np.sum(self.active & (self.team == 1))) / max(self.n_blue, 1),
                float(self.capture_count) / max(self.n_blue, 1),
                float(self.escape_count) / max(self.n_blue, 1),
            ], dtype=np.float32)
            observation = np.concatenate([own, goal, observed, context]).astype(np.float32)
            noise = float(self.perception_cfg["observation_noise_std"])
            if noise > 0.0:
                observation[: self.self_dim] += self.rng.normal(0.0, noise, self.self_dim)
                observation[self.self_dim : self.self_dim + self.goal_dim] += self.rng.normal(
                    0.0, noise, self.goal_dim
                )
                start = self.self_dim + self.goal_dim
                for k in range(self.max_observed):
                    idx = start + k * self.slot_dim
                    observation[idx : idx + 6] += self.rng.normal(0.0, noise, 6)
            observations.append(observation)
        return np.asarray(observations, dtype=np.float32)

    def global_state(self) -> np.ndarray:
        pos = self.pos / np.array([self.arena_xy, self.arena_xy, self.alt_span], dtype=np.float32)
        vel = self.vel / np.array(
            [self.max_speed, self.max_speed, self.max_vertical_speed], dtype=np.float32
        )
        onehot = np.zeros((self.n_agents, 2), dtype=np.float32)
        onehot[np.arange(self.n_agents), self.team] = 1.0
        return np.concatenate([
            pos.reshape(-1),
            vel.reshape(-1),
            onehot.reshape(-1),
            self.active.astype(np.float32),
            self.captured.astype(np.float32),
            self.escaped.astype(np.float32),
            [float(self.t) / max(float(self.episode_len), 1.0)],
            [float(self.capture_count) / max(self.n_blue, 1)],
            [float(self.escape_count) / max(self.n_blue, 1)],
            self.safe_center / self.arena_xy,
            [self.safe_radius / self.arena_xy],
            [self.safe_z_min / self.alt_span, self.safe_z_max / self.alt_span],
        ]).astype(np.float32)

    # ------------------------------------------------------------------
    # Rule policies
    # ------------------------------------------------------------------
    def _desired_velocity_action(self, i: int, desired_velocity: np.ndarray) -> np.ndarray:
        desired = np.asarray(desired_velocity, dtype=np.float32)
        accel = (desired - self.vel[i]) / max(self.dt, 1e-9)
        return np.clip(accel / self.accel_max, -1.0, 1.0).astype(np.float32)

    def _red_rule_action(self, i: int) -> np.ndarray:
        target_id = self._nearest_active(i, opponent=True)
        if target_id is None:
            return np.zeros(3, dtype=np.float32)
        delta = self.pos[target_id] - self.pos[i]
        distance = float(np.linalg.norm(delta))
        if distance <= 1e-9:
            return np.zeros(3, dtype=np.float32)
        speed = min(self.max_speed * self.red_rule_speed_factor, distance / max(self.dt, 1e-9))
        return self._desired_velocity_action(i, delta / distance * speed)

    def _blue_rule_action(self, i: int) -> np.ndarray:
        if self._in_safe_zone(self.pos[i]):
            return np.zeros(3, dtype=np.float32)
        safe_dir = _normalize(self._safe_target() - self.pos[i])
        nearest_red = self._nearest_active(i, opponent=True)
        away = np.zeros(3, dtype=np.float32)
        if nearest_red is not None:
            away = _normalize(self.pos[i] - self.pos[nearest_red])
        separation = np.zeros(3, dtype=np.float32)
        for j in self._active_ids(1):
            if j == i:
                continue
            delta = self.pos[i] - self.pos[j]
            distance = float(np.linalg.norm(delta))
            if 1e-6 < distance < 2.0 * self.collision_distance:
                separation += delta / (distance * distance)
        desired = 0.75 * safe_dir + 0.9 * away + 0.35 * _normalize(separation)
        desired = _normalize(desired, fallback=safe_dir)
        target = self._safe_target()
        distance_to_safe = float(np.linalg.norm(target - self.pos[i]))
        speed = min(self.max_speed * self.blue_rule_speed_factor, distance_to_safe / max(self.dt, 1e-9))
        return self._desired_velocity_action(i, desired * speed)

    def rule_actions(self) -> np.ndarray:
        actions = np.zeros((self.n_agents, 3), dtype=np.float32)
        for i in self._active_ids(0):
            actions[i] = self._red_rule_action(i)
        for i in self._active_ids(1):
            actions[i] = self._blue_rule_action(i)
        return actions

    # ------------------------------------------------------------------
    # Step / game rules
    # ------------------------------------------------------------------
    def _apply_boundary(self) -> Tuple[int, np.ndarray]:
        violations = np.zeros(self.n_agents, dtype=np.int64)
        out = (np.abs(self.pos[:, 0]) > self.arena_xy) | (np.abs(self.pos[:, 1]) > self.arena_xy)
        out |= (self.pos[:, 2] < self.min_altitude) | (self.pos[:, 2] > self.max_altitude)
        violations[out] = 1
        for i in np.where(out)[0]:
            if self.pos[i, 0] > self.arena_xy:
                self.pos[i, 0] = self.arena_xy
                self.vel[i, 0] = min(self.vel[i, 0], 0.0)
            elif self.pos[i, 0] < -self.arena_xy:
                self.pos[i, 0] = -self.arena_xy
                self.vel[i, 0] = max(self.vel[i, 0], 0.0)
            if self.pos[i, 1] > self.arena_xy:
                self.pos[i, 1] = self.arena_xy
                self.vel[i, 1] = min(self.vel[i, 1], 0.0)
            elif self.pos[i, 1] < -self.arena_xy:
                self.pos[i, 1] = -self.arena_xy
                self.vel[i, 1] = max(self.vel[i, 1], 0.0)
            if self.pos[i, 2] > self.max_altitude:
                self.pos[i, 2] = self.max_altitude
                self.vel[i, 2] = min(self.vel[i, 2], 0.0)
            elif self.pos[i, 2] < self.min_altitude:
                self.pos[i, 2] = self.min_altitude
                self.vel[i, 2] = max(self.vel[i, 2], 0.0)
        return int(np.sum(violations)), violations

    def _limit_velocity(self) -> None:
        horizontal = np.linalg.norm(self.vel[:, :2], axis=1, keepdims=True)
        factor = np.minimum(1.0, self.max_speed / np.maximum(horizontal, 1e-9))
        self.vel[:, :2] *= factor
        self.vel[:, 2] = np.clip(self.vel[:, 2], -self.max_vertical_speed, self.max_vertical_speed)

    def _collision_pairs(self) -> Tuple[List[Tuple[int, int]], float]:
        pairs: List[Tuple[int, int]] = []
        min_distance = float("inf")
        ids = self._active_ids()
        for a_idx, i in enumerate(ids):
            for j in ids[a_idx + 1:]:
                d = float(np.linalg.norm(self.pos[i] - self.pos[j]))
                min_distance = min(min_distance, d)
                if d < self.collision_distance:
                    pairs.append((int(i), int(j)))
        return pairs, min_distance

    def _formation_error(self, team: int) -> float:
        ids = self._active_ids(team)
        if ids.size < 2:
            return 0.0
        initial = self.initial_pair_distances["red" if team == 0 else "blue"]
        local = np.array([i if team == 0 else i - self.n_red for i in ids])
        errors = []
        for a_idx, i in enumerate(ids):
            for j in ids[a_idx + 1:]:
                actual = float(np.linalg.norm(self.pos[i] - self.pos[j]))
                desired = float(initial[local[a_idx], j if team == 0 else j - self.n_red])
                errors.append(abs(actual - desired))
        return float(np.mean(errors) / self.arena_xy) if errors else 0.0

    def _compute_rewards(
        self,
        actions: np.ndarray,
        prev_red_dist: np.ndarray,
        prev_blue_safe_dist: np.ndarray,
        capture_events: List[Dict[str, Any]],
        escape_events: List[Dict[str, Any]],
        collision_pairs: List[Tuple[int, int]],
        boundary_violations: np.ndarray,
    ) -> Tuple[np.ndarray, Dict[str, Dict[str, float]]]:
        cfg = self.reward_cfg
        red_comp = {
            "capture": float(len(capture_events)) * float(cfg["w_capture"]),
            "escape": 0.0,
            "progress": 0.0,
            "cooperation": 0.0,
            "formation": 0.0,
            "collision": 0.0,
            "boundary": 0.0,
            "energy": 0.0,
        }
        blue_comp = {
            "capture": 0.0,
            "escape": float(len(escape_events)) * float(cfg["w_escape"]),
            "progress": 0.0,
            "cooperation": 0.0,
            "formation": 0.0,
            "collision": 0.0,
            "boundary": 0.0,
            "energy": 0.0,
        }

        curr_red = self._team_near_distances(0)
        curr_blue = self._team_near_distances(1)
        red_progress = np.zeros(self.n_red, dtype=np.float32)
        blue_progress = np.zeros(self.n_blue, dtype=np.float32)
        for k, i in enumerate(self._active_ids(0)):
            if np.isfinite(prev_red_dist[i]) and np.isfinite(curr_red[i]):
                red_progress[i] = prev_red_dist[i] - curr_red[i]
        for k, i in enumerate(self._active_ids(1)):
            if np.isfinite(prev_blue_safe_dist[i - self.n_red]) and np.isfinite(curr_blue[i - self.n_red]):
                blue_progress[i - self.n_red] = prev_blue_safe_dist[i - self.n_red] - curr_blue[i - self.n_red]
        red_comp["progress"] = float(np.mean(red_progress)) * float(cfg["w_distance_progress"])
        blue_comp["progress"] = float(np.mean(blue_progress)) * float(cfg["w_distance_progress"])

        red_dists = curr_red[np.isfinite(curr_red)]
        blue_dists = curr_blue[np.isfinite(curr_blue)]
        if red_dists.size:
            red_comp["cooperation"] = -float(np.std(red_dists)) / self.arena_xy * float(cfg["w_team_cooperation"])
        if blue_dists.size:
            blue_comp["cooperation"] = -float(np.std(blue_dists)) / self.arena_xy * float(cfg["w_team_cooperation"])
        red_comp["formation"] = -self._formation_error(0) * float(cfg["w_formation"])
        blue_comp["formation"] = -self._formation_error(1) * float(cfg["w_formation"])

        red_collisions = sum(1 for i, j in collision_pairs if self.team[i] == 0 or self.team[j] == 0)
        blue_collisions = sum(1 for i, j in collision_pairs if self.team[i] == 1 or self.team[j] == 1)
        red_comp["collision"] = -float(red_collisions) * float(cfg["w_collision"])
        blue_comp["collision"] = -float(blue_collisions) * float(cfg["w_collision"])
        red_comp["boundary"] = -float(np.sum(boundary_violations[self.red_ids])) * float(cfg["w_boundary"])
        blue_comp["boundary"] = -float(np.sum(boundary_violations[self.blue_ids])) * float(cfg["w_boundary"])
        red_comp["energy"] = -float(np.mean(np.sum(actions[self.red_ids] ** 2, axis=1))) * float(cfg["w_energy"])
        blue_comp["energy"] = -float(np.mean(np.sum(actions[self.blue_ids] ** 2, axis=1))) * float(cfg["w_energy"])

        rewards = np.zeros(self.n_agents, dtype=np.float32)
        if cfg["reward_sharing_mode"] == "team":
            red_total = sum(red_comp.values())
            blue_total = sum(blue_comp.values())
            rewards[self.red_ids] = red_total
            rewards[self.blue_ids] = blue_total
        else:
            for i in range(self.n_red):
                rewards[i] = (
                    red_progress[i] * float(cfg["w_distance_progress"])
                    - float(np.sum(actions[i] ** 2)) * float(cfg["w_energy"])
                    - float(boundary_violations[i]) * float(cfg["w_boundary"])
                )
                if any(event["red"] == i for event in capture_events):
                    rewards[i] += float(cfg["w_capture"])
            if red_dists.size:
                rewards[self.red_ids] += red_comp["cooperation"] / max(self.n_red, 1)
                rewards[self.red_ids] += red_comp["formation"] / max(self.n_red, 1)
            for i in self.blue_ids:
                rewards[i] = (
                    blue_progress[i - self.n_red] * float(cfg["w_distance_progress"])
                    - float(np.sum(actions[i] ** 2)) * float(cfg["w_energy"])
                    - float(boundary_violations[i]) * float(cfg["w_boundary"])
                )
                if any(event["blue"] == i for event in escape_events):
                    rewards[i] += float(cfg["w_escape"])
            if blue_dists.size:
                rewards[self.blue_ids] += blue_comp["cooperation"] / max(self.n_blue, 1)
                rewards[self.blue_ids] += blue_comp["formation"] / max(self.n_blue, 1)
            for i, j in collision_pairs:
                rewards[i] -= float(cfg["w_collision"])
                rewards[j] -= float(cfg["w_collision"])
        clip = float(cfg["reward_clip"])
        if clip > 0.0:
            rewards = np.clip(rewards, -clip, clip)
        return rewards.astype(np.float32), {"red": red_comp, "blue": blue_comp}

    def step(
        self, actions: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, bool, bool, Dict[str, Any]]:
        actions = np.asarray(actions, dtype=np.float32)
        if actions.shape != (self.n_agents, 3):
            raise ValueError(f"actions must have shape {(self.n_agents, 3)}, got {actions.shape}")
        actions = np.clip(actions, -1.0, 1.0)
        self.t += 1
        prev_red = self._team_near_distances(0)
        prev_blue = self._team_near_distances(1)

        accel_cmd = actions * self.accel_max
        if self.actuator_tau > 0.0:
            alpha = 1.0 - math.exp(-self.dt / self.actuator_tau)
            self.accel += alpha * (accel_cmd - self.accel)
        else:
            self.accel = accel_cmd.copy()
        accel_norm = np.linalg.norm(self.accel, axis=1, keepdims=True)
        self.accel *= np.minimum(1.0, self.accel_max / np.maximum(accel_norm, 1e-9))
        self.episode_energy += float(np.sum(self.accel ** 2) * self.dt)

        if self.integration_method == "euler":
            self.pos += self.vel * self.dt
            self.vel += self.accel * self.dt
        else:
            self.vel += self.accel * self.dt
            self.pos += self.vel * self.dt
        self._limit_velocity()
        boundary_count, boundary_violations = self._apply_boundary()
        self.episode_boundary_violations += boundary_count

        state = np.concatenate([self.pos, self.vel], axis=1).astype(np.float32)
        self.history.append(state.copy())
        if self.t % self.comm_interval == 0:
            index = max(0, len(self.history) - 1 - self.comm_delay_steps)
            self.comm_state = self.history[index].copy()
            self.episode_comm_messages += int(
                np.sum(self.team[:, None] == self.team[None, :]) // 2
            ) if bool(self.communication_cfg["enabled"]) else 0
        if bool(self.communication_cfg["enabled"]):
            self.comm_lost = self.rng.random(self.n_agents) < float(
                self.communication_cfg["packet_loss_rate"]
            )
        else:
            self.comm_lost.fill(False)

        collision_pairs, min_distance = self._collision_pairs()
        self.episode_collision_count += len(collision_pairs)
        self.min_inter_uav_distance = min(self.min_inter_uav_distance, min_distance)
        collision_pair_set = {frozenset(pair) for pair in collision_pairs}

        escape_events: List[Dict[str, Any]] = []
        for i in self._active_ids(1):
            if self._in_safe_zone(self.pos[i]):
                self.active[i] = False
                self.escaped[i] = True
                self.escape_count += 1
                event = {"step": int(self.t), "blue": int(i), "position": self.pos[i].tolist()}
                self.escape_events.append(event)
                escape_events.append(event)

        capture_events: List[Dict[str, Any]] = []
        for b in self._active_ids(1):
            red_near = [
                r for r in self._active_ids(0)
                if float(np.linalg.norm(self.pos[r] - self.pos[b])) <= self.capture_radius
            ]
            blocked = any(frozenset((r, int(b))) in collision_pair_set for r in red_near)
            if red_near and not blocked:
                self.capture_hold[b] += 1
            else:
                self.capture_hold[b] = 0
            if self.capture_hold[b] >= self.capture_hold_steps:
                red = min(red_near, key=lambda r: float(np.linalg.norm(self.pos[r] - self.pos[b])))
                self.active[b] = False
                self.captured[b] = True
                self.capture_count += 1
                event = {
                    "step": int(self.t),
                    "red": int(red),
                    "blue": int(b),
                    "distance": float(np.linalg.norm(self.pos[red] - self.pos[b])),
                    "position": self.pos[b].tolist(),
                }
                self.capture_events.append(event)
                capture_events.append(event)

        rewards, components = self._compute_rewards(
            actions, prev_red, prev_blue, capture_events, escape_events,
            collision_pairs, boundary_violations,
        )
        self.reward_components_history.append(components)

        active_blue = int(np.sum(self.active & (self.team == 1)))
        active_red = int(np.sum(self.active & (self.team == 0)))
        terminated = active_blue == 0
        truncated = (not terminated) and self.t >= self.episode_len
        if terminated:
            if self.capture_count == self.n_blue:
                self.outcome = "red_wins"
                self.winner = "red"
                self.termination_reason = "all_blue_captured"
            else:
                self.outcome = "blue_wins"
                self.winner = "blue"
                self.termination_reason = "blue_escape"
        elif truncated:
            self.outcome = "blue_wins" if self.capture_count < self.n_blue else "red_wins"
            self.winner = "blue" if self.outcome == "blue_wins" else "red"
            self.termination_reason = "timeout"

        info = {
            "t": int(self.t),
            "outcome": self.outcome,
            "winner": self.winner,
            "termination_reason": self.termination_reason,
            "capture_count": int(self.capture_count),
            "escape_count": int(self.escape_count),
            "active_red": active_red,
            "active_blue": active_blue,
            "capture_events": capture_events,
            "escape_events": escape_events,
            "collision_count": int(len(collision_pairs)),
            "episode_collision_count": int(self.episode_collision_count),
            "boundary_violation_count": int(boundary_count),
            "episode_boundary_violations": int(self.episode_boundary_violations),
            "min_inter_uav_distance": float(min_distance),
            "energy_proxy": float(self.episode_energy),
            "communication_messages": int(self.episode_comm_messages),
            "formation_error_red": float(self._formation_error(0)),
            "formation_error_blue": float(self._formation_error(1)),
            "reward_components": components,
            "positions": self.pos.tolist(),
            "velocities": self.vel.tolist(),
            "active": self.active.tolist(),
            "captured": self.captured.tolist(),
            "escaped": self.escaped.tolist(),
        }
        return self.obs(), rewards, terminated, truncated, info
