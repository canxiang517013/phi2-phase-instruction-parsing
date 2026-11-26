#!/usr/bin/env python3
"""Evaluation, metrics, and 3-D trajectory visualization for the 3v3 game."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

from src.training.game_3v3_env import Game3v3Env


def _mean(values: Sequence[float]) -> float:
    arr = np.asarray([v for v in values if np.isfinite(v)], dtype=float)
    return float(np.mean(arr)) if arr.size else float("nan")


def select_red_actions(actor, obs: np.ndarray, n_red: int, device: str) -> np.ndarray:
    import torch

    with torch.no_grad():
        obs_t = torch.tensor(obs[:n_red], dtype=torch.float32, device=device)
        mean = actor.net(obs_t)
        actions = torch.tanh(mean).cpu().numpy().astype(np.float32)
    return actions


def run_episode(
    env: Game3v3Env,
    actor=None,
    device: str = "cpu",
    record: bool = False,
    seed: Optional[int] = None,
) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]]]:
    if seed is not None:
        env.seed = int(seed)
        env.reset_index = -1
    obs, _ = env.reset()
    history: List[Dict[str, Any]] = []
    positions: List[np.ndarray] = []
    active_trace: List[np.ndarray] = []
    capture_trace: List[Dict[str, Any]] = []
    escape_trace: List[Dict[str, Any]] = []
    red_rewards: List[float] = []

    for _ in range(env.episode_len):
        if actor is None:
            red_actions = env.rule_actions()[: env.n_red]
        else:
            red_actions = select_red_actions(actor, obs, env.n_red, device)
        all_actions = env.rule_actions()
        all_actions[: env.n_red] = red_actions
        obs, rewards, terminated, truncated, info = env.step(all_actions)
        red_rewards.append(float(np.mean(rewards[: env.n_red])))
        history.append({
            "t": info["t"],
            "collision_count": info["collision_count"],
            "boundary_violation_count": info["boundary_violation_count"],
            "min_inter_uav_distance": info["min_inter_uav_distance"],
            "formation_error_red": info["formation_error_red"],
            "formation_error_blue": info["formation_error_blue"],
            "communication_messages": info["communication_messages"],
            "energy_proxy": info["energy_proxy"],
        })
        capture_trace.extend(info["capture_events"])
        escape_trace.extend(info["escape_events"])
        if record:
            positions.append(np.asarray(info["positions"], dtype=np.float32))
            active_trace.append(np.asarray(info["active"], dtype=bool))
        if terminated or truncated:
            break

    min_distances = [h["min_inter_uav_distance"] for h in history if np.isfinite(h["min_inter_uav_distance"])]
    metrics = {
        "outcome": info["outcome"],
        "winner": info["winner"],
        "termination_reason": info["termination_reason"],
        "red_win": int(info["outcome"] == "red_wins"),
        "blue_win": int(info["outcome"] == "blue_wins"),
        "capture_count": int(info["capture_count"]),
        "escape_count": int(info["escape_count"]),
        "episode_steps": int(info["t"]),
        "capture_time": (
            float(np.mean([e["step"] for e in capture_trace])) if capture_trace else float("nan")
        ),
        "mean_red_reward": _mean(red_rewards),
        "mean_team_reward": _mean(red_rewards),
        "min_inter_uav_distance": float(np.min(min_distances)) if min_distances else float("nan"),
        "collision_count": int(info["episode_collision_count"]),
        "boundary_violations": int(info["episode_boundary_violations"]),
        "formation_error_red": _mean([h["formation_error_red"] for h in history]),
        "formation_error_blue": _mean([h["formation_error_blue"] for h in history]),
        "communication_messages": int(info["communication_messages"]),
        "energy_proxy": float(info["energy_proxy"]),
        "capture_events": capture_trace,
        "escape_events": escape_trace,
    }
    trajectory = None
    if record:
        trajectory = {
            "positions": np.asarray(positions, dtype=np.float32),
            "active": np.asarray(active_trace, dtype=bool),
            "teams": env.team.copy(),
            "capture_events": capture_trace,
            "escape_events": escape_trace,
            "safe_zone_center": env.safe_center.copy(),
            "safe_zone_radius": env.safe_radius,
            "safe_zone_z_range": [env.safe_z_min, env.safe_z_max],
            "arena_xy": env.arena_xy,
            "outcome": info["outcome"],
        }
    return metrics, trajectory


def evaluate(
    env: Game3v3Env,
    actor,
    episodes: int,
    device: str = "cpu",
    record_first: bool = True,
) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]], List[Dict[str, Any]]]:
    rows: List[Dict[str, Any]] = []
    trajectory = None
    for episode in range(int(episodes)):
        metrics, traj = run_episode(
            env, actor=actor, device=device, record=record_first and episode == 0,
            seed=int(env.seed) + episode,
        )
        metrics["episode"] = episode
        rows.append(metrics)
        if traj is not None:
            trajectory = traj

    numeric_keys = [
        "red_win", "blue_win", "capture_count", "escape_count", "episode_steps",
        "capture_time", "min_inter_uav_distance",
        "collision_count", "boundary_violations", "formation_error_red",
        "formation_error_blue", "communication_messages", "energy_proxy",
    ]
    summary: Dict[str, Any] = {
        "episodes": int(episodes),
        "capture_success_rate": float(np.mean([r["red_win"] for r in rows])) if rows else 0.0,
        "escape_success_rate": float(np.mean([r["blue_win"] for r in rows])) if rows else 0.0,
        "mean_capture_time": _mean([r["capture_time"] for r in rows]),
        "mean_team_reward": _mean([r["mean_team_reward"] for r in rows]),
        "min_inter_uav_distance": _mean([r["min_inter_uav_distance"] for r in rows]),
        "collision_rate": float(np.mean([r["collision_count"] > 0 for r in rows])) if rows else 0.0,
        "boundary_violation_rate": float(np.mean([r["boundary_violations"] > 0 for r in rows])) if rows else 0.0,
        "formation_error_red": _mean([r["formation_error_red"] for r in rows]),
        "formation_error_blue": _mean([r["formation_error_blue"] for r in rows]),
        "communication_cost": _mean([r["communication_messages"] for r in rows]),
        "energy_proxy": _mean([r["energy_proxy"] for r in rows]),
        "outcome_counts": {
            outcome: int(np.sum([r["outcome"] == outcome for r in rows]))
            for outcome in sorted({r["outcome"] for r in rows})
        },
    }
    for key in numeric_keys:
        summary[f"mean_{key}"] = _mean([r[key] for r in rows])
    return summary, trajectory, rows


def _json_safe(value: Any) -> Any:
    """Replace NaN/Inf by None so eval JSON stays valid JSON."""
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, (np.floating, float)) and not np.isfinite(value):
        return None
    if isinstance(value, np.generic):
        return value.item()
    return value


def write_evaluation(
    out_dir: Path,
    summary: Dict[str, Any],
    rows: List[Dict[str, Any]],
    trajectory: Optional[Dict[str, Any]],
    title: str = "3v3 evaluation",
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "eval_summary.json").write_text(
        json.dumps(_json_safe(summary), ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    safe_rows = [_json_safe(row) for row in rows]
    with (out_dir / "eval_episodes.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        fieldnames = [
            "episode", "outcome", "winner", "termination_reason", "capture_count",
            "escape_count", "episode_steps", "capture_time", "mean_red_reward",
            "min_inter_uav_distance", "collision_count", "boundary_violations",
            "formation_error_red", "formation_error_blue", "communication_messages",
            "energy_proxy",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(safe_rows)
    if trajectory is not None:
        np.savez_compressed(out_dir / "trajectory_3d.npz", **trajectory)
        plot_trajectory(trajectory, out_dir / "trajectory_3d.png", title=title)


def plot_trajectory(trajectory: Dict[str, Any], path: Path, title: str = "3v3 trajectory") -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    except ModuleNotFoundError:
        print("[plot] matplotlib is not installed; skipping trajectory plot")
        return

    positions = trajectory["positions"]
    teams = trajectory["teams"]
    colors = ["#D62728" if t == 0 else "#1F77B4" for t in teams]
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection="3d")
    for i in range(positions.shape[1]):
        ax.plot(
            positions[:, i, 0], positions[:, i, 1], positions[:, i, 2],
            color=colors[i], linewidth=1.8,
            label=f"{'Red' if teams[i] == 0 else 'Blue'}_{i % 3 + 1}",
        )
        ax.scatter(
            positions[0, i, 0], positions[0, i, 1], positions[0, i, 2],
            color=colors[i], marker="o", s=35,
        )
        ax.scatter(
            positions[-1, i, 0], positions[-1, i, 1], positions[-1, i, 2],
            color=colors[i], marker="x", s=45,
        )

    center = trajectory["safe_zone_center"]
    radius = trajectory["safe_zone_radius"]
    z0, z1 = trajectory["safe_zone_z_range"]
    theta = np.linspace(0, 2 * np.pi, 80)
    for z in (z0, z1):
        ax.plot(center[0] + radius * np.cos(theta), center[1] + radius * np.sin(theta),
                np.full_like(theta, z), color="#2CA02C", linestyle="--", linewidth=1.2)
    for angle in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        x = center[0] + radius * np.cos(angle)
        y = center[1] + radius * np.sin(angle)
        ax.plot([x, x], [y, y], [z0, z1], color="#2CA02C", linestyle=":", linewidth=0.8)

    for event in trajectory["capture_events"]:
        p = event["position"]
        ax.scatter(p[0], p[1], p[2], color="#D62728", marker="*", s=140)
    for event in trajectory["escape_events"]:
        p = event["position"]
        ax.scatter(p[0], p[1], p[2], color="#1F77B4", marker="P", s=100)

    arena = trajectory["arena_xy"]
    ax.set_xlim(-arena, arena)
    ax.set_ylim(-arena, arena)
    ax.set_zlim(0, 65)
    ax.set_xlabel("East (m)")
    ax.set_ylabel("North (m)")
    ax.set_zlabel("Up (m)")
    ax.set_title(f"{title} | outcome={trajectory['outcome']}")
    ax.legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
