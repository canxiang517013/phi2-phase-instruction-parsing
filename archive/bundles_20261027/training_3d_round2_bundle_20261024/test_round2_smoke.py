#!/usr/bin/env python3
"""Round-2 smoke test (no Ollama, no GPU).

Checks:
1. prompt_only_allowed=True lists only whitelisted params AND their bounds;
2. late min-effective-change: 1.0% rejects a 0.38% change, 0.3% accepts it;
3. actuator lag: ~0.73 m/s^2 per-axis, ~11 s to 8 m/s; legacy path unchanged.
"""
from __future__ import annotations

import copy
import sys

import numpy as np

import experiment_core_3d as m


class DummyMonitor:
    def __init__(self, cfg, phase):
        self.cfg = cfg
        self.training_phase = phase
        self.current_params = {
            k: float(v["default"]) for k, v in cfg["param_stability"].items()
        }

    def recent_summary(self, n):
        return dict(
            mean_position_error=3.0,
            mean_pairwise_error=2.0,
            mean_follow_position_error=2.5,
            acquisition_success_rate=1.0,
            full_task_success_rate=1.0,
        )


class DummyEnv:
    def update_reward_weights(self, params):
        pass


def test_prompt_bounds() -> None:
    cfg = copy.deepcopy(m.BASE_CFG)
    cfg["prompt_only_allowed_params"] = True
    prompt = m.LLMPromptBuilder.build(DummyMonitor(cfg, "late"), 1700, False)
    assert "只能从下列" in prompt and "w_success" not in prompt
    assert "w_position=1.000000 [allowed, 0.3~2.0]" in prompt
    assert "w_formation=0.800000 [allowed, 0.3~2.0]" in prompt
    print("PASS prompt bounds")


def test_late_threshold() -> None:
    results = {}
    for thr in (1.0, 0.3):
        cfg = copy.deepcopy(m.BASE_CFG)
        cfg["phase_min_effective_change_pct"]["late"] = thr
        mon = m.TrainingMonitor(cfg, DummyEnv())
        mon.training_phase = "late"
        mon.current_params["w_position"] = 1.97
        _, audit = mon.apply_safe_adjustment_audited(
            "w_position", "增加", "轻微", 1705, rule_phase="late"
        )
        results[thr] = audit
    assert results[1.0]["accepted"] is False
    assert results[1.0]["rejection_reason"] == "minimum_effective_change"
    assert results[0.3]["accepted"] is True
    print(
        "PASS late threshold "
        f"(1.0% rejected {results[1.0]['change_pct']:.3f}%, "
        f"0.3% accepted {results[0.3]['change_pct']:.3f}%)"
    )


def test_actuator() -> None:
    cfg = copy.deepcopy(m.BASE_CFG)
    cfg.update(
        dict(
            episodes=1,
            episode_len=200,
            n_agents=4,
            device="cpu",
            actuator_tau=2.0,
            actuator_accel_max=1.3,
        )
    )
    env = m.MovingLeaderFormationEnv3D(cfg)
    env.reset()
    vx = []
    for _ in range(120):
        env.step(np.ones((env.n, 3), dtype=np.float32))
        vx.append(float(env.vel[0, 0]))
    assert 0.6 < vx[9] < 0.9 and 6.0 < vx[99] < 8.0 and 7.5 < vx[109] < 8.6
    print(f"PASS actuator lag (1s={vx[9]:.2f}, 10s={vx[99]:.2f}, 11s={vx[109]:.2f})")

    cfg2 = copy.deepcopy(m.BASE_CFG)
    cfg2.update(dict(episodes=1, episode_len=20, n_agents=4, device="cpu", actuator_tau=0.0))
    env2 = m.MovingLeaderFormationEnv3D(cfg2)
    env2.reset()
    env2.step(np.ones((env2.n, 3), dtype=np.float32))
    assert abs(float(env2.vel[0, 0]) - 1.5) < 1e-3
    print("PASS legacy path")


if __name__ == "__main__":
    test_prompt_bounds()
    test_late_threshold()
    test_actuator()
    print("ALL PASS")
    sys.exit(0)
