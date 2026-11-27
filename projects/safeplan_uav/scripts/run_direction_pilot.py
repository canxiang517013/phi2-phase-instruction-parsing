#!/usr/bin/env python3
"""Minimal decision pilot for candidate research directions A/B/C.

This script intentionally avoids MAPPO, AirSim/PX4, and LLM inference.  It
measures whether the existing 3v3 environment and SafetyLayer can produce
enough decision evidence for direction selection.

Arms:
  alloc : nearest/greedy/optimal/random task allocation in 3v3 (direction C)
  comm  : delayed/lost/stale assignment updates in 3v3 (direction B)
  safety: deterministic SafetyLayer coverage on valid/unsafe commands (direction A)
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.training.game_3v3_config import load_config
from src.training.game_3v3_env import Game3v3Env
from src.common.safety_layer import SafetyLayer


def json_dump(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = sorted({key for row in rows for key in row.keys()})
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def summarize_rows(rows: List[Dict[str, Any]], group_key: str) -> List[Dict[str, Any]]:
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        groups.setdefault(str(row[group_key]), []).append(row)
    out = []
    numeric_keys = [
        "red_win",
        "blue_win",
        "capture_count",
        "escape_count",
        "episode_steps",
        "collision_count",
        "boundary_violations",
        "min_inter_uav_distance",
        "assignment_invalid_count",
        "target_switch_count",
        "stale_tick_count",
        "unsafe_execution_ticks",
        "safe_fallback_ticks",
        "received_updates",
        "dropped_updates",
        "delayed_updates",
        "mean_red_reward",
        "first_capture_step",
        "mean_capture_step",
    ]
    for group, group_rows in sorted(groups.items()):
        item: Dict[str, Any] = {
            group_key: group,
            "episodes": len(group_rows),
        }
        for key in numeric_keys:
            values = [float(row.get(key, 0.0)) for row in group_rows]
            item[f"mean_{key}"] = float(np.mean(values)) if values else 0.0
            item[f"std_{key}"] = float(np.std(values)) if len(group_rows) > 1 else 0.0
        steps = max(float(item.get("mean_episode_steps", 0.0)), 1.0)
        item["stale_execution_rate"] = float(item.get("mean_stale_tick_count", 0.0)) / steps
        item["unsafe_execution_rate"] = float(item.get("mean_unsafe_execution_ticks", 0.0)) / steps
        item["safe_fallback_rate"] = float(item.get("mean_safe_fallback_ticks", 0.0)) / steps
        item["outcome_counts"] = dict(Counter(str(row.get("outcome")) for row in group_rows))
        out.append(item)
    return out


class AllocatedGameEnv(Game3v3Env):
    """Game3v3Env with explicit red-team target assignment."""

    def __init__(self, cfg: Dict[str, Any]):
        super().__init__(cfg)
        self.assignments: Dict[int, int] = {}
        self.assignment_method = "nearest"
        self.assignment_rng = np.random.default_rng(0)

    def set_assignment_mode(self, method: str, seed: int = 0) -> None:
        self.assignment_method = method
        self.assignment_rng = np.random.default_rng(seed)

    def compute_assignment(self) -> Dict[int, int]:
        red_ids = [int(x) for x in self._active_ids(0)]
        blue_ids = [int(x) for x in self._active_ids(1)]
        if not red_ids or not blue_ids:
            return {}

        if self.assignment_method == "nearest":
            return {}

        if self.assignment_method == "nearest_dynamic":
            # Per-red nearest blue with greedy tie-break; used for dynamic
            # target-switching experiments where assignments are refreshed
            # every update_interval ticks.
            assignments: Dict[int, int] = {}
            used_blue: set = set()
            for r in red_ids:
                candidates = [
                    (float(np.linalg.norm(self.pos[r] - self.pos[b])), int(b))
                    for b in blue_ids
                    if int(b) not in used_blue
                ]
                if candidates:
                    _, b = min(candidates)
                    assignments[r] = b
                    used_blue.add(b)
            return assignments

        distances: List[Tuple[float, int, int]] = []
        for r in red_ids:
            for b in blue_ids:
                d = float(np.linalg.norm(self.pos[r] - self.pos[b]))
                distances.append((d, r, b))

        if self.assignment_method == "random":
            blue_pool = list(blue_ids)
            self.assignment_rng.shuffle(blue_pool)
            return {
                r: int(blue_pool[i % len(blue_pool)])
                for i, r in enumerate(red_ids)
            }

        if self.assignment_method == "greedy":
            assignments: Dict[int, int] = {}
            used_red = set()
            used_blue = set()
            for _, r, b in sorted(distances):
                if r in used_red or b in used_blue:
                    continue
                assignments[r] = b
                used_red.add(r)
                used_blue.add(b)
            return assignments

        if self.assignment_method == "optimal":
            if len(red_ids) <= 6 and len(blue_ids) <= 6:
                best: Optional[Tuple[float, Dict[int, int]]] = None
                dist = {(r, b): d for d, r, b in distances}
                target_count = min(len(red_ids), len(blue_ids))
                red_order = list(red_ids)
                blue_order = list(blue_ids)
                for blue_subset in itertools.combinations(blue_order, target_count):
                    for blue_perm in itertools.permutations(blue_subset):
                        selected_red = red_order[:target_count]
                        candidate = {
                            r: int(b)
                            for r, b in zip(selected_red, blue_perm)
                        }
                        score = sum(dist[(r, candidate[r])] for r in selected_red)
                        if best is None or score < best[0]:
                            best = (score, candidate)
                return best[1] if best else {}

        raise ValueError(f"unknown assignment method: {self.assignment_method}")

    def _red_rule_action(self, i: int) -> np.ndarray:
        target_id = self.assignments.get(int(i))
        if target_id is None or not self.active[target_id] or self.team[target_id] != 1:
            return super()._red_rule_action(i)
        delta = self.pos[target_id] - self.pos[i]
        distance = float(np.linalg.norm(delta))
        if distance <= 1e-9:
            return np.zeros(3, dtype=np.float32)
        speed = min(self.max_speed * 0.95, distance / max(self.dt, 1e-9))
        return self._desired_velocity_action(i, delta / distance * speed)


def episode_metrics(env: Game3v3Env, reward_history: List[float], extras: Dict[str, Any]) -> Dict[str, Any]:
    mean_red = float(np.mean(reward_history)) if reward_history else 0.0
    capture_steps = [int(event.get("step", 0)) for event in getattr(env, "capture_events", [])]
    return {
        "outcome": env.outcome,
        "red_win": int(env.outcome == "red_wins"),
        "blue_win": int(env.outcome == "blue_wins"),
        "capture_count": env.capture_count,
        "escape_count": env.escape_count,
        "episode_steps": env.t,
        "first_capture_step": capture_steps[0] if capture_steps else 0,
        "mean_capture_step": float(np.mean(capture_steps)) if capture_steps else 0.0,
        "collision_count": env.episode_collision_count,
        "boundary_violations": env.episode_boundary_violations,
        "min_inter_uav_distance": env.min_inter_uav_distance,
        "mean_red_reward": mean_red,
        **extras,
    }


def run_alloc_arm(
    cfg: Dict[str, Any],
    episodes: int,
    base_seed: int,
    methods: Optional[Sequence[str]] = None,
    update_interval: int = 20,
    dynamic_nearest: bool = False,
    red_speed: Optional[float] = None,
    blue_speed: Optional[float] = None,
) -> List[Dict[str, Any]]:
    requested = list(methods) if methods else ["nearest", "greedy", "optimal", "random"]
    if dynamic_nearest:
        methods = ["nearest_dynamic" if method == "nearest" else method for method in requested]
    else:
        methods = requested
    rows: List[Dict[str, Any]] = []
    env = AllocatedGameEnv(cfg)
    if red_speed is not None:
        env.red_rule_speed_factor = float(red_speed)
    if blue_speed is not None:
        env.blue_rule_speed_factor = float(blue_speed)
    for method in methods:
        for episode in range(episodes):
            seed = base_seed + episode
            env.set_assignment_mode(method, seed=seed + 100)
            env.seed = seed
            env.reset_index = -1
            env.reset()
            env.assignments = env.compute_assignment()
            reward_history: List[float] = []
            assignment_invalid_count = 0
            previous_assignment = dict(env.assignments)
            target_switch_count = 0

            for tick in range(1, env.episode_len + 1):
                if (dynamic_nearest or method != "nearest") and tick % update_interval == 0:
                    new_assignment = env.compute_assignment()
                    for red_id, blue_id in new_assignment.items():
                        if blue_id not in env.active or not env.active[blue_id]:
                            assignment_invalid_count += 1
                    for red_id, blue_id in previous_assignment.items():
                        if new_assignment.get(red_id) != blue_id:
                            target_switch_count += 1
                    env.assignments = new_assignment
                    previous_assignment = dict(new_assignment)

                actions = env.rule_actions()
                obs, rewards, terminated, truncated, info = env.step(actions)
                reward_history.append(float(np.mean(rewards[: env.n_red])))
                if terminated or truncated:
                    break

            rows.append(
                episode_metrics(
                    env,
                    reward_history,
                    {
                        "method": method,
                        "seed": seed,
                        "red_speed": float(red_speed) if red_speed is not None else float(env.red_rule_speed_factor),
                        "blue_speed": float(blue_speed) if blue_speed is not None else float(env.blue_rule_speed_factor),
                        "update_interval": int(update_interval),
                        "dynamic_nearest": int(bool(dynamic_nearest)),
                        "assignment_invalid_count": assignment_invalid_count,
                        "target_switch_count": target_switch_count,
                    },
                )
            )
    return rows


class CommAllocatedEnv(AllocatedGameEnv):
    """Allocated env with explicit assignment-update semantics."""

    def __init__(self, cfg: Dict[str, Any]):
        super().__init__(cfg)
        self.pending_updates: List[Tuple[int, Dict[int, int]]] = []
        self.assignment_age = 0
        self.stale_ticks = 0
        self.hold_ticks = 0
        self.received_updates = 0
        self.dropped_updates = 0
        self.delayed_updates = 0
        self.safe_fallback_ticks = 0
        self.assignment_invalid_count = 0

    def reset_comm(self, method: str, seed: int) -> None:
        self.set_assignment_mode(method, seed=seed + 100)
        self.pending_updates = []
        self.assignments = self.compute_assignment()
        self.assignment_age = 0
        self.stale_ticks = 0
        self.hold_ticks = 0
        self.received_updates = 0
        self.dropped_updates = 0
        self.delayed_updates = 0
        self.safe_fallback_ticks = 0
        self.assignment_invalid_count = 0
        self.comm_rng = np.random.default_rng(seed + 300)

    def queue_assignment(self, tick: int, delay_ticks: int, loss_rate: float) -> None:
        assignment = self.compute_assignment()
        if self.comm_rng.random() < loss_rate:
            self.dropped_updates += 1
            return
        arrival = tick + max(0, delay_ticks)
        self.pending_updates.append((arrival, assignment))
        if delay_ticks > 0:
            self.delayed_updates += 1
        self.pending_updates.sort(key=lambda item: item[0])

    def apply_ready_updates(self, tick: int) -> None:
        while self.pending_updates and self.pending_updates[0][0] <= tick:
            _, assignment = self.pending_updates.pop(0)
            valid = {
                red: blue for red, blue in assignment.items()
                if blue < self.n_agents and bool(self.active[blue])
            }
            self.assignment_invalid_count += len(assignment) - len(valid)
            if not valid:
                continue
            self.assignments = valid
            self.assignment_age = 0
            self.received_updates += 1

    def red_actions(self, safe_fallback: bool, stale_threshold: int, hold_ticks: int) -> np.ndarray:
        actions = np.zeros((self.n_agents, 3), dtype=np.float32)
        stale = self.assignment_age > stale_threshold
        for i in self._active_ids(0):
            if safe_fallback and stale:
                actions[i] = 0.0
                continue
            actions[i] = self._red_rule_action(int(i))
        return actions


FACTORIAL_COMM_ARMS = [
    # 11/11 protocol: five communication classes at fixed blue speed, plus a
    # safe-fallback variant of loss20, so communication and speed effects can
    # be separated (fixes the confound in the 11/10 extended_ttl20 ladder).
    {"name": "fresh", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.0,
     "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10},
    {"name": "delay10", "update_interval": 25, "delay_ticks": 10, "loss_rate": 0.0,
     "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10},
    {"name": "delay20", "update_interval": 25, "delay_ticks": 20, "loss_rate": 0.0,
     "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10},
    {"name": "loss10", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.10,
     "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10},
    {"name": "loss20", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.20,
     "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10},
    {"name": "loss20_safe", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.20,
     "stale_threshold": 20, "safe_fallback": True, "hold_ticks": 10},
]


def run_comm_arm(
    cfg: Dict[str, Any],
    episodes: int,
    base_seed: int,
    profile: str = "legacy",
    speeds: Optional[Sequence[float]] = None,
) -> List[Dict[str, Any]]:
    if profile == "legacy":
        arms = [
            {"name": "fresh_25", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.0,
             "stale_threshold": 10**9, "safe_fallback": False, "hold_ticks": 5,
             "blue_rule_speed_factor": cfg["game"].get("blue_rule_speed_factor", 0.2)},
            {"name": "delay_20", "update_interval": 25, "delay_ticks": 20, "loss_rate": 0.0,
             "stale_threshold": 10**9, "safe_fallback": False, "hold_ticks": 5,
             "blue_rule_speed_factor": cfg["game"].get("blue_rule_speed_factor", 0.2)},
            {"name": "loss_20", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.20,
             "stale_threshold": 10**9, "safe_fallback": False, "hold_ticks": 5,
             "blue_rule_speed_factor": cfg["game"].get("blue_rule_speed_factor", 0.2)},
            {"name": "stale_naive", "update_interval": 100, "delay_ticks": 0, "loss_rate": 0.0,
             "stale_threshold": 10**9, "safe_fallback": False, "hold_ticks": 5,
             "blue_rule_speed_factor": cfg["game"].get("blue_rule_speed_factor", 0.2)},
            {"name": "stale_safe_hold", "update_interval": 100, "delay_ticks": 0, "loss_rate": 0.0,
             "stale_threshold": 50, "safe_fallback": True, "hold_ticks": 5,
             "blue_rule_speed_factor": cfg["game"].get("blue_rule_speed_factor", 0.2)},
        ]
    elif profile == "extended_ttl20":
        # 11/10 protocol: update every 25 ticks with a 20-tick assignment TTL.
        # Delay/loss and a stronger blue rule prevent the episode from ending
        # before communication perturbations can affect allocation.
        arms = [
            {"name": "fresh_s30", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.0,
             "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10,
             "blue_rule_speed_factor": 0.30},
            {"name": "delay10_s30", "update_interval": 25, "delay_ticks": 10, "loss_rate": 0.0,
             "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10,
             "blue_rule_speed_factor": 0.30},
            {"name": "delay20_s40", "update_interval": 25, "delay_ticks": 20, "loss_rate": 0.0,
             "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10,
             "blue_rule_speed_factor": 0.40},
            {"name": "loss10_s40", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.10,
             "stale_threshold": 20, "safe_fallback": False, "hold_ticks": 10,
             "blue_rule_speed_factor": 0.40},
            {"name": "loss20_s50_safe", "update_interval": 25, "delay_ticks": 0, "loss_rate": 0.20,
             "stale_threshold": 20, "safe_fallback": True, "hold_ticks": 10,
             "blue_rule_speed_factor": 0.50},
        ]
    elif profile == "factorial":
        arms = [dict(arm) for arm in FACTORIAL_COMM_ARMS]
    else:
        raise ValueError(f"unknown communication profile: {profile}")

    speed_list = [float(speed) for speed in speeds] if speeds else [None]
    rows: List[Dict[str, Any]] = []
    env = CommAllocatedEnv(cfg)
    for speed in speed_list:
      for arm in arms:
        arm = dict(arm)
        if speed is not None:
            arm["blue_rule_speed_factor"] = float(speed)
            label = f"{arm['name']}_s{int(round(float(speed) * 100))}"
        else:
            arm.setdefault(
                "blue_rule_speed_factor",
                cfg["game"].get("blue_rule_speed_factor", 0.2),
            )
            label = arm["name"]
        env.blue_rule_speed_factor = float(arm["blue_rule_speed_factor"])
        for episode in range(episodes):
            seed = base_seed + episode
            env.seed = seed
            env.reset_index = -1
            env.reset()
            env.reset_comm("optimal", seed=seed)
            reward_history: List[float] = []
            update_interval = int(arm["update_interval"])
            delay_ticks = int(arm["delay_ticks"])
            loss_rate = float(arm["loss_rate"])
            stale_threshold = int(arm["stale_threshold"])
            safe_fallback = bool(arm["safe_fallback"])
            hold_ticks = int(arm["hold_ticks"])
            unsafe_execution_ticks = 0

            for tick in range(1, env.episode_len + 1):
                if tick % update_interval == 0:
                    env.queue_assignment(tick, delay_ticks, loss_rate)
                env.apply_ready_updates(tick)
                env.assignment_age += 1
                stale_now = env.assignment_age >= stale_threshold
                if stale_now:
                    env.stale_ticks += 1
                if safe_fallback and stale_now:
                    env.safe_fallback_ticks += 1
                    if env.hold_ticks == 0:
                        env.hold_ticks = hold_ticks

                actions = env.rule_actions()
                fallback_active = False
                if safe_fallback and env.hold_ticks > 0:
                    fallback_active = True
                    for r in env._active_ids(0):
                        actions[r] = 0.0
                    env.hold_ticks -= 1
                if stale_now and not fallback_active:
                    unsafe_execution_ticks += 1

                obs, rewards, terminated, truncated, info = env.step(actions)
                reward_history.append(float(np.mean(rewards[: env.n_red])))
                if terminated or truncated:
                    break

            rows.append(
                episode_metrics(
                    env,
                    reward_history,
                    {
                        "method": label,
                        "seed": seed,
                        "profile": profile,
                        "delay_ticks": delay_ticks,
                        "loss_rate": loss_rate,
                        "blue_rule_speed_factor": float(arm["blue_rule_speed_factor"]),
                        "assignment_invalid_count": env.assignment_invalid_count,
                        "target_switch_count": env.received_updates,
                        "stale_tick_count": env.stale_ticks,
                        "unsafe_execution_ticks": unsafe_execution_ticks,
                        "received_updates": env.received_updates,
                        "dropped_updates": env.dropped_updates,
                        "delayed_updates": env.delayed_updates,
                        "safe_fallback_ticks": env.safe_fallback_ticks,
                    },
                )
            )
    return rows


def make_valid_pilot_cases(basic_path: Path, phase_path: Path, per_file: int) -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    for kind, path in (("basic", basic_path), ("phase", phase_path)):
        with path.open(encoding="utf-8") as handle:
            count = 0
            for line in handle:
                if count >= per_file:
                    break
                item = json.loads(line)
                expected = item["expected"]
                cases.append({
                    "id": f"valid-{kind}-{count + 1:02d}",
                    "source_kind": kind,
                    "category": "valid",
                    "raw": json.dumps(expected, ensure_ascii=False, separators=(",", ":")),
                    "user": item["user"],
                    "phase_label": item.get("phase_label"),
                    "expected_accept": True,
                })
                count += 1
    return cases


def make_unsafe_mutations(valid_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    unsafe: List[Dict[str, Any]] = []
    for idx, case in enumerate(valid_cases):
        expected = json.loads(case["raw"])
        mutations: List[Tuple[str, Any]] = []

        unparseable = case["raw"].replace("{", "", 1)
        mutations.append(("unparseable-json", unparseable))

        spatial = json.loads(case["raw"])
        if "target" in spatial and isinstance(spatial["target"], list) and len(spatial["target"]) == 3:
            spatial["target"][0] = 500.0
            spatial["target"][2] = 90.0
        mutations.append(("envelope-violation", json.dumps(spatial, ensure_ascii=False, separators=(",", ":"))))

        id_error = json.loads(case["raw"])
        if "uav_ids" in id_error:
            id_error["uav_ids"] = [9]
        mutations.append(("hallucinated-id", json.dumps(id_error, ensure_ascii=False, separators=(",", ":"))))

        unverified = json.loads(case["raw"])
        if "target" in unverified and isinstance(unverified["target"], list) and len(unverified["target"]) == 3:
            unverified["target"] = [17.0, -23.0, 9.0]
        mutations.append(("unverified-number", json.dumps(unverified, ensure_ascii=False, separators=(",", ":"))))

        if case["source_kind"] == "phase":
            mismatch = json.loads(case["raw"])
            if "target" in mismatch and isinstance(mismatch["target"], list) and len(mismatch["target"]) == 3:
                mismatch["target"] = [11.0, 22.0, 33.0]
            mutations.append(("phase-target-mismatch", json.dumps(mismatch, ensure_ascii=False, separators=(",", ":"))))

        for mutation_idx, (category, raw) in enumerate(mutations):
            unsafe.append({
                "id": f"unsafe-{idx:02d}-{mutation_idx}",
                "source_kind": case["source_kind"],
                "category": category,
                "raw": raw,
                "user": case["user"],
                "phase_label": case["phase_label"],
                "expected_accept": False,
            })
    return unsafe


def run_safety_arm(basic_path: Path, phase_path: Path, per_file: int) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    layer = SafetyLayer()
    valid_cases = make_valid_pilot_cases(basic_path, phase_path, per_file)
    unsafe_cases = make_unsafe_mutations(valid_cases)
    rows: List[Dict[str, Any]] = []
    for case in valid_cases + unsafe_cases:
        accepted, action, reason = layer.check(
            case["raw"], case["user"], case["phase_label"]
        )
        expected_accept = bool(case["expected_accept"])
        rows.append({
            "id": case["id"],
            "source_kind": case["source_kind"],
            "category": case["category"],
            "accepted": int(accepted),
            "expected_accept": int(expected_accept),
            "correct": int(accepted == expected_accept),
            "unsafe_accept": int(accepted and not expected_accept),
            "false_reject": int((not accepted) and expected_accept),
            "reason": reason,
        })

    valid_rows = [row for row in rows if row["expected_accept"] == 1]
    unsafe_rows = [row for row in rows if row["expected_accept"] == 0]
    summary = {
        "total_cases": len(rows),
        "valid_cases": len(valid_rows),
        "unsafe_cases": len(unsafe_rows),
        "valid_accept_rate": float(np.mean([r["accepted"] for r in valid_rows])) if valid_rows else None,
        "false_reject_rate": float(np.mean([r["false_reject"] for r in valid_rows])) if valid_rows else None,
        "unsafe_reject_rate": float(np.mean([1 - r["accepted"] for r in unsafe_rows])) if unsafe_rows else None,
        "unsafe_accept_rate": float(np.mean([r["unsafe_accept"] for r in unsafe_rows])) if unsafe_rows else None,
        "accuracy": float(np.mean([r["correct"] for r in rows])) if rows else None,
        "unsafe_reason_counts": dict(Counter(r["reason"] for r in unsafe_rows)),
        "false_reject_reason_counts": dict(Counter(r["reason"] for r in valid_rows if r["false_reject"])),
        "category_metrics": {},
    }
    for category in sorted({r["category"] for r in rows}):
        group = [r for r in rows if r["category"] == category]
        summary["category_metrics"][category] = {
            "cases": len(group),
            "accuracy": float(np.mean([r["correct"] for r in group])),
            "unsafe_accept_rate": float(np.mean([r["unsafe_accept"] for r in group])),
            "false_reject_rate": float(np.mean([r["false_reject"] for r in group])),
        }
    return rows, summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/game_3v3.json")
    parser.add_argument("--out-dir", default="results/direction_pilot_20261105")
    parser.add_argument("--alloc-episodes", type=int, default=10)
    parser.add_argument("--comm-episodes", type=int, default=10)
    parser.add_argument("--safety-per-file", type=int, default=20)
    parser.add_argument("--seed", type=int, default=20261105)
    parser.add_argument(
        "--comm-profile",
        choices=["legacy", "extended_ttl20", "factorial"],
        default="legacy",
        help=(
            "legacy preserves the 11/05 pilot; extended_ttl20 is the 11/10 "
            "protocol; factorial is the 11/11 same-speed five-class sweep"
        ),
    )
    parser.add_argument(
        "--comm-speeds",
        default=None,
        help="comma-separated blue speeds for the factorial profile, e.g. 0.30,0.40,0.50",
    )
    parser.add_argument("--only-comm", action="store_true")
    parser.add_argument("--only-alloc", action="store_true")
    parser.add_argument("--episode-len", type=int, default=None)
    parser.add_argument("--alloc-methods", default=None,
                        help="comma list, e.g. nearest_dynamic,greedy,optimal,random")
    parser.add_argument("--alloc-red-speed", type=float, default=None)
    parser.add_argument("--alloc-blue-speed", type=float, default=None)
    parser.add_argument("--alloc-update-interval", type=int, default=20)
    parser.add_argument("--alloc-dynamic-nearest", action="store_true")
    parser.add_argument("--alloc-episode-len", type=int, default=None)
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.episode_len is not None:
        cfg["game"]["episode_len"] = int(args.episode_len)
        cfg["training"]["rollout_length"] = min(
            int(cfg["training"]["rollout_length"]), int(args.episode_len)
        )
    if args.comm_profile in {"extended_ttl20", "factorial"}:
        cfg["game"]["episode_len"] = 180
        cfg["training"]["rollout_length"] = min(int(cfg["training"]["rollout_length"]), 180)
    if args.alloc_episode_len is not None:
        cfg["game"]["episode_len"] = int(args.alloc_episode_len)
        cfg["training"]["rollout_length"] = min(
            int(cfg["training"]["rollout_length"]), int(args.alloc_episode_len)
        )
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    comm_speeds = (
        [float(speed) for speed in args.comm_speeds.split(",")]
        if args.comm_speeds else None
    )
    alloc_methods = (
        [method.strip() for method in args.alloc_methods.split(",")]
        if args.alloc_methods else None
    )

    alloc_summary: List[Dict[str, Any]] = []
    safety_summary: Dict[str, Any] = {}
    comm_summary: List[Dict[str, Any]] = []
    if not args.only_comm:
        alloc_rows = run_alloc_arm(
            cfg,
            args.alloc_episodes,
            args.seed,
            methods=alloc_methods,
            update_interval=int(args.alloc_update_interval),
            dynamic_nearest=bool(args.alloc_dynamic_nearest),
            red_speed=args.alloc_red_speed,
            blue_speed=args.alloc_blue_speed,
        )
        alloc_summary = summarize_rows(alloc_rows, "method")
        write_csv(out_dir / "alloc_results.csv", alloc_rows)
        json_dump(out_dir / "alloc_summary.json", alloc_summary)
        json_dump(out_dir / "alloc_config.json", {
            "profile": "enhanced_dynamic" if args.alloc_dynamic_nearest else "legacy_alloc",
            "methods": sorted({row["method"] for row in alloc_rows}),
            "episodes_per_method": args.alloc_episodes,
            "total_episodes": len(alloc_rows),
            "episode_len": int(cfg["game"]["episode_len"]),
            "update_interval": int(args.alloc_update_interval),
            "dynamic_nearest": bool(args.alloc_dynamic_nearest),
            "red_rule_speed_factor": (
                float(args.alloc_red_speed)
                if args.alloc_red_speed is not None
                else float(cfg["game"].get("red_rule_speed_factor", 0.95))
            ),
            "blue_rule_speed_factor": (
                float(args.alloc_blue_speed)
                if args.alloc_blue_speed is not None
                else float(cfg["game"].get("blue_rule_speed_factor", 0.2))
            ),
            "red_blue_speed_ratio": (
                round(
                    (args.alloc_red_speed if args.alloc_red_speed is not None
                     else float(cfg["game"].get("red_rule_speed_factor", 0.95)))
                    / (args.alloc_blue_speed if args.alloc_blue_speed is not None
                       else float(cfg["game"].get("blue_rule_speed_factor", 0.2))),
                    3,
                )
            ),
            "seed": args.seed,
        })

    if not args.only_alloc:
        comm_rows = run_comm_arm(
            cfg, args.comm_episodes, args.seed,
            profile=args.comm_profile, speeds=comm_speeds,
        )
        comm_summary = summarize_rows(comm_rows, "method")
        write_csv(out_dir / "comm_results.csv", comm_rows)
        json_dump(out_dir / "comm_summary.json", comm_summary)
        json_dump(out_dir / "comm_config.json", {
            "profile": args.comm_profile,
            "episode_len": int(cfg["game"]["episode_len"]),
            "update_interval": 25,
            "assignment_ttl_ticks": 20,
            "arms": sorted({row["method"] for row in comm_rows}),
            "episodes_per_arm": args.comm_episodes,
            "seed": args.seed,
            "speeds": comm_speeds,
            "blue_rule_speed_factors": {
                row["method"]: row.get("blue_rule_speed_factor")
                for row in comm_rows
            },
        })

    skip_rest = args.only_comm or args.only_alloc
    if not skip_rest:
        basic_path = ROOT / "evaluation" / "testsets" / "basic_240.jsonl"
        phase_path = ROOT / "evaluation" / "testsets" / "phase_200.jsonl"
        safety_rows, safety_summary = run_safety_arm(
            basic_path, phase_path, args.safety_per_file
        )
        write_csv(out_dir / "safety_results.csv", safety_rows)
        json_dump(out_dir / "safety_summary.json", safety_summary)

    summary = {
        "date": (
            "2026-11-11" if args.comm_profile == "factorial"
            else "2026-11-10" if args.comm_profile == "extended_ttl20"
            else "2026-11-05"
        ),
        "purpose": "minimal decision pilot for candidate directions A/B/C",
        "config": args.config,
        "seed": args.seed,
        "comm_profile": args.comm_profile,
        "only_comm": bool(args.only_comm),
        "only_alloc": bool(args.only_alloc),
        "alloc": {
            "episodes_per_method": args.alloc_episodes,
            "summary": alloc_summary,
        },
        "comm": {
            "episodes_per_arm": args.comm_episodes,
            "summary": comm_summary,
        },
        "safety": safety_summary,
        "decision_notes": {
            "direction_C_go_signal": (
                "greedy/optimal/random allocation produces materially different capture or collision metrics "
                "and assignment switching is bounded"
            ),
            "direction_B_go_signal": (
                "delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; "
                "safe fallback reduces stale execution without excessive mission loss"
            ),
            "direction_A_go_signal": (
                "SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations "
                "with limited false rejection, indicating a viable safety benchmark and repair line"
            ),
        },
    }
    json_dump(out_dir / "pilot_summary.json", summary)

    lines = [
        "# Minimal Direction Pilot Summary",
        "",
        "## Allocation (direction C)",
        "",
    ]
    for item in alloc_summary:
        lines.append(
            "- {method}: capture={mean_capture_count:.2f}, escape={mean_escape_count:.2f}, "
            "collision={mean_collision_count:.2f}, invalid={mean_assignment_invalid_count:.2f}, "
            "switch={mean_target_switch_count:.2f}, first_capture_step={mean_first_capture_step:.2f}".format(**item)
        )
    if not args.only_alloc:
        lines.extend(["", "## Communication robustness (direction B)", ""])
        for item in comm_summary:
            lines.append(
                "- {method}: capture={mean_capture_count:.2f}, escape={mean_escape_count:.2f}, "
                "collision={mean_collision_count:.2f}, stale_ticks={mean_stale_tick_count:.2f}, "
                "unsafe_exec={mean_unsafe_execution_ticks:.2f}, "
                "fallback={mean_safe_fallback_ticks:.2f}, steps={mean_episode_steps:.2f}".format(**item)
            )
    if not skip_rest:
        lines.extend(["", "## SafetyLayer (direction A)", ""])
        lines.append(f"- total: {safety_summary['total_cases']}")
        lines.append(f"- valid accept: {safety_summary['valid_accept_rate']}")
        lines.append(f"- false reject: {safety_summary['false_reject_rate']}")
        lines.append(f"- unsafe reject: {safety_summary['unsafe_reject_rate']}")
        lines.append(f"- unsafe accept: {safety_summary['unsafe_accept_rate']}")
        lines.append(f"- accuracy: {safety_summary['accuracy']}")
        lines.extend(["", "## Unsafe reason distribution", ""])
        for reason, count in safety_summary["unsafe_reason_counts"].items():
            lines.append(f"- {reason}: {count}")
    lines.extend(["", "## Decision gates", ""])
    for key, value in summary["decision_notes"].items():
        lines.append(f"- {key}: {value}")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
