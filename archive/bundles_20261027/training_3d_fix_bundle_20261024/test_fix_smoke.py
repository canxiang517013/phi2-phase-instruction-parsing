#!/usr/bin/env python3
"""Fix-bundle smoke test (no Ollama, no GPU needed).

Checks:
1. prompt_only_allowed=True hides non-whitelisted parameters in every phase;
2. actuator lag reproduces ~0.73 m/s^2 per-axis ramp and ~11 s to 8 m/s;
3. legacy path (tau=0) still gives the instantaneous 1.5 m/s step.

Run: python test_fix_smoke.py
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


def test_prompt() -> None:
    for phase, forbidden in [
        ("early", ["w_success"]),
        ("late", ["w_success", "entropy_coef"]),
    ]:
        cfg = copy.deepcopy(m.BASE_CFG)
        cfg["prompt_only_allowed_params"] = True
        prompt = m.LLMPromptBuilder.build(DummyMonitor(cfg, phase), 1200, False)
        assert "只能从下列" in prompt, phase
        for name in forbidden:
            assert name not in prompt, (phase, name)
    cfg = copy.deepcopy(m.BASE_CFG)
    prompt = m.LLMPromptBuilder.build(DummyMonitor(cfg, "late"), 1200, False)
    assert "[not_allowed]" in prompt and "w_success" in prompt
    print("PASS prompt contract")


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
    at_1s, at_10s, at_11s = vx[9], vx[99], vx[109]
    assert 0.6 < at_1s < 0.9, at_1s
    assert 6.0 < at_10s < 8.0, at_10s
    assert 7.5 < at_11s < 8.6, at_11s
    assert np.isfinite(env.vel).all()
    print(f"PASS actuator lag (1s={at_1s:.2f}, 10s={at_10s:.2f}, 11s={at_11s:.2f} m/s)")

    cfg2 = copy.deepcopy(m.BASE_CFG)
    cfg2.update(dict(episodes=1, episode_len=20, n_agents=4, device="cpu", actuator_tau=0.0))
    env2 = m.MovingLeaderFormationEnv3D(cfg2)
    env2.reset()
    env2.step(np.ones((env2.n, 3), dtype=np.float32))
    assert abs(float(env2.vel[0, 0]) - 1.5) < 1e-3
    print("PASS legacy instantaneous path")


if __name__ == "__main__":
    test_prompt()
    test_actuator()
    print("ALL PASS")
    sys.exit(0)
