#!/usr/bin/env python3
"""Train red-team MAPPO against a fixed rule-based blue team in the 3v3 game."""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

# Windows 下 torch 与 MKL 可能各自携带 libiomp5md.dll；此开关只影响重复运行时
# 的加载策略，不改变数值算法。项目测试环境同样使用该设置。
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import torch  # noqa: E402
import torch.optim as optim  # noqa: E402

try:
    from torch.utils.tensorboard import SummaryWriter  # noqa: E402
except ImportError:
    class SummaryWriter:  # type: ignore[override]
        """No-op fallback when tensorboard is not installed."""

        def __init__(self, *args, **kwargs):
            print("WARNING: tensorboard is not installed; TensorBoard logging is disabled.")

        def add_scalar(self, *args, **kwargs):
            return None

        def close(self):
            return None

from src.training.experiment_core_3d import (  # noqa: E402
    CentralizedCritic,
    Rollout,
    RunningStat,
    SquashedGaussianActor,
    ppo_update,
    set_global_seed,
)
from src.training.game_3v3_config import load_config, save_config, validate_config  # noqa: E402
from src.training.game_3v3_env import Game3v3Env  # noqa: E402
from src.training.game_3v3_eval import _json_safe, evaluate, write_evaluation  # noqa: E402


def build_rollout(
    env: Game3v3Env,
    actor: SquashedGaussianActor,
    critic: CentralizedCritic,
    cfg: Dict[str, Any],
    device: str,
) -> Tuple[Rollout, Dict[str, Any], float]:
    obs, state = env.reset()
    observations: List[np.ndarray] = []
    states: List[np.ndarray] = []
    actions: List[np.ndarray] = []
    log_probs: List[np.ndarray] = []
    rewards: List[np.ndarray] = []
    values: List[np.ndarray] = []
    terminated_flags: List[bool] = []
    episode_rewards: List[float] = []
    final_info: Dict[str, Any] = {}
    last_terminated = False
    rollout_length = int(cfg["rollout_length"])

    for _ in range(rollout_length):
        obs_red = obs[: env.n_red]
        obs_t = torch.tensor(obs_red, dtype=torch.float32, device=device)
        state_t = torch.tensor(state[None, :], dtype=torch.float32, device=device)
        with torch.no_grad():
            red_actions_t, logp_t = actor.sample_action(obs_t)
            values_t = critic(state_t)[0]
        red_actions = red_actions_t.cpu().numpy().astype(np.float32)
        all_actions = env.rule_actions()
        all_actions[: env.n_red] = red_actions
        next_obs, reward_vec, terminated, truncated, info = env.step(all_actions)
        next_state = env.global_state()

        observations.append(obs_red.copy())
        states.append(state.copy())
        actions.append(red_actions.copy())
        log_probs.append(logp_t.cpu().numpy().astype(np.float32))
        rewards.append(reward_vec[: env.n_red].copy())
        values.append(values_t.cpu().numpy().astype(np.float32))
        terminated_flags.append(bool(terminated))
        episode_rewards.append(float(np.mean(reward_vec[: env.n_red])))
        final_info = info
        last_terminated = bool(terminated)
        obs, state = next_obs, next_state
        if terminated or truncated:
            break

    rollout = Rollout(
        observations=np.asarray(observations, dtype=np.float32),
        states=np.asarray(states, dtype=np.float32),
        actions=np.asarray(actions, dtype=np.float32),
        old_log_probs=np.asarray(log_probs, dtype=np.float32),
        rewards=np.asarray(rewards, dtype=np.float32),
        values=np.asarray(values, dtype=np.float32),
        terminated=np.asarray(terminated_flags, dtype=bool),
        last_state=state,
        last_terminated=last_terminated,
    )
    return rollout, final_info, float(np.sum(episode_rewards))


def plot_training_history(history: List[Dict[str, Any]], out_dir: Path) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ModuleNotFoundError:
        print("[plot] matplotlib is not installed; skipping training curves")
        return

    if not history:
        return
    episodes = np.asarray([h["episode"] for h in history])
    red_reward = np.asarray([h["episode_reward"] for h in history])
    captures = np.asarray([h["captures"] for h in history])
    escapes = np.asarray([h["escapes"] for h in history])
    collisions = np.asarray([h["collisions"] > 0 for h in history], dtype=float)
    wins = np.asarray([h["red_win"] for h in history], dtype=float)

    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    axes[0, 0].plot(episodes, red_reward, color="#D62728", linewidth=1.2)
    axes[0, 0].set_title("Red team episode reward")
    axes[0, 0].set_xlabel("Episode")
    axes[0, 1].plot(episodes, captures, label="captures", color="#D62728")
    axes[0, 1].plot(episodes, escapes, label="escapes", color="#1F77B4")
    axes[0, 1].set_title("Capture / escape events")
    axes[0, 1].set_xlabel("Episode")
    axes[0, 1].legend(fontsize=8)
    window = min(20, len(wins))
    if window > 1:
        rolling = np.convolve(wins, np.ones(window) / window, mode="valid")
        axes[1, 0].plot(episodes[window - 1:], rolling, color="#2CA02C")
    else:
        axes[1, 0].plot(episodes, wins, color="#2CA02C")
    axes[1, 0].set_title("Red win rate (rolling)")
    axes[1, 0].set_xlabel("Episode")
    axes[1, 1].plot(episodes, collisions, color="#FF7F0E")
    axes[1, 1].set_title("Collision episode rate (rolling)")
    axes[1, 1].set_xlabel("Episode")
    for ax in axes.ravel():
        ax.grid(alpha=0.3, linestyle="--")
    fig.tight_layout()
    fig.savefig(out_dir / "training_curves.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def train(args: argparse.Namespace) -> Dict[str, Any]:
    cfg = load_config(args.config)
    cfg = copy.deepcopy(cfg)
    if args.episodes is not None:
        cfg["training"]["episodes"] = int(args.episodes)
    if args.rollout_length is not None:
        cfg["training"]["rollout_length"] = int(args.rollout_length)
    if args.device is not None:
        cfg["training"]["device"] = str(args.device)
    if args.seed is not None:
        cfg["seed"] = int(args.seed)
    if args.smoke:
        cfg["training"]["episodes"] = 1
        cfg["training"]["rollout_length"] = min(120, int(cfg["game"]["episode_len"]))
        cfg["evaluation"]["eval_episodes"] = 1
        cfg["evaluation"]["eval_interval"] = 1
    validate_config(cfg)

    if cfg["training"]["device"].startswith("cuda") and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but torch.cuda.is_available() is False")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    save_config(cfg, out_dir / "config_snapshot.json")
    set_global_seed(int(cfg["seed"]))

    env = Game3v3Env(cfg)
    training = cfg["training"]
    device = str(training["device"])
    actor = SquashedGaussianActor(
        env.obs_dim, log_std_init=float(training["log_std_init"])
    ).to(device)
    critic = CentralizedCritic(
        env.state_dim, n_agents=env.n_red, hidden=int(training["critic_hidden"])
    ).to(device)
    actor_optimizer = optim.Adam(actor.parameters(), lr=float(training["actor_lr"]))
    critic_optimizer = optim.Adam(critic.parameters(), lr=float(training["critic_lr"]))
    reward_stats = RunningStat()
    writer = SummaryWriter(log_dir=str(out_dir / "tensorboard"))

    history: List[Dict[str, Any]] = []
    start_time = time.time()
    episodes = int(training["episodes"])
    eval_interval = max(1, int(cfg["evaluation"]["eval_interval"]))
    eval_episodes = int(cfg["evaluation"]["eval_episodes"])

    for episode in range(1, episodes + 1):
        rollout, info, episode_reward = build_rollout(env, actor, critic, training, device)
        if bool(training.get("reward_normalization", False)):
            reward_stats.update(rollout.rewards)
            rollout.rewards = (rollout.rewards / max(reward_stats.std, 1e-3)).astype(np.float32)
        losses = ppo_update(
            actor, critic, actor_optimizer, critic_optimizer, rollout,
            float(training["entropy_coef"]), {**training, "n_agents": env.n_red},
        )
        row = {
            "episode": episode,
            "steps": int(rollout.observations.shape[0]),
            "episode_reward": float(episode_reward),
            "captures": int(info.get("capture_count", 0)),
            "escapes": int(info.get("escape_count", 0)),
            "red_win": int(info.get("outcome") == "red_wins"),
            "blue_win": int(info.get("outcome") == "blue_wins"),
            "outcome": info.get("outcome"),
            "collisions": int(info.get("episode_collision_count", 0)),
            "min_inter_uav_distance": float(info.get("min_inter_uav_distance", float("nan"))),
            "actor_loss": float(losses["actor_loss"]),
            "critic_loss": float(losses["critic_loss"]),
            "reward_std": float(reward_stats.std),
            "elapsed_seconds": time.time() - start_time,
        }
        history.append(row)
        writer.add_scalar("train/episode_reward", row["episode_reward"], episode)
        writer.add_scalar("train/captures", row["captures"], episode)
        writer.add_scalar("train/escapes", row["escapes"], episode)
        writer.add_scalar("train/actor_loss", row["actor_loss"], episode)
        writer.add_scalar("train/critic_loss", row["critic_loss"], episode)
        writer.add_scalar("train/collisions", row["collisions"], episode)
        print(
            "[train] ep=%d steps=%d reward=%.2f cap=%d esc=%d outcome=%s "
            "coll=%d actor_loss=%.4f critic_loss=%.4f"
            % (
                episode, row["steps"], row["episode_reward"], row["captures"],
                row["escapes"], row["outcome"], row["collisions"],
                row["actor_loss"], row["critic_loss"],
            )
        )

        if episode % eval_interval == 0 or episode == episodes:
            summary, trajectory, eval_rows = evaluate(
                env, actor, eval_episodes, device=device, record_first=True
            )
            eval_dir = out_dir / f"eval_ep{episode:04d}"
            write_evaluation(eval_dir, summary, eval_rows, trajectory,
                             title=f"3v3 evaluation ep{episode}")
            eval_row = {"episode": episode, **summary}
            history[-1]["eval"] = eval_row
            print(
                "[eval] ep=%d red_win=%.2f blue_win=%.2f captures=%.2f "
                "escapes=%.2f collisions=%.2f min_dist=%.2f"
                % (
                    episode, summary["capture_success_rate"],
                    summary["escape_success_rate"],
                    summary["mean_capture_count"],
                    summary["mean_escape_count"],
                    summary["collision_rate"],
                    summary["min_inter_uav_distance"],
                )
            )

    writer.close()
    torch.save(actor.state_dict(), out_dir / "actor_final.pth")
    torch.save(critic.state_dict(), out_dir / "critic_final.pth")
    with (out_dir / "train_history.json").open("w", encoding="utf-8") as handle:
        json.dump(_json_safe(history), handle, ensure_ascii=False, indent=2, allow_nan=False)
    with (out_dir / "train_history.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        fieldnames = [
            "episode", "steps", "episode_reward", "captures", "escapes",
            "red_win", "blue_win", "outcome", "collisions",
            "min_inter_uav_distance", "actor_loss", "critic_loss",
            "reward_std", "elapsed_seconds",
        ]
        writer_csv = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer_csv.writeheader()
        writer_csv.writerows(history)
    plot_training_history(history, out_dir)

    final_summary, final_trajectory, final_rows = evaluate(
        env, actor, int(cfg["evaluation"]["eval_episodes"]), device=device, record_first=True
    )
    write_evaluation(out_dir / "eval_final", final_summary, final_rows, final_trajectory,
                     title="3v3 final evaluation")
    result = {
        "episodes": episodes,
        "seed": int(cfg["seed"]),
        "device": device,
        "elapsed_seconds": time.time() - start_time,
        "final_eval": final_summary,
        "out_dir": str(out_dir),
        "config": str(out_dir / "config_snapshot.json"),
    }
    (out_dir / "run_summary.json").write_text(
        json.dumps(_json_safe(result), ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    print(json.dumps(_json_safe(result), ensure_ascii=False, indent=2))
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/game_3v3.json")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--episodes", type=int, default=None)
    parser.add_argument("--rollout-length", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--device", default=None)
    parser.add_argument("--smoke", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    train(parse_args())
