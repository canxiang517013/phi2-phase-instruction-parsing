#!/usr/bin/env python3
"""Round-3 smoke test (no Ollama, no GPU).

Checks:
1. --prompt-hide-bounds hides [min~max] while keeping [allowed];
2. curriculum_speed_scale scales the leader speed schedule;
3. late min-effective-change and actuator lag still behave (regression).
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


def test_prompt_bounds_toggle() -> None:
    cfg = copy.deepcopy(m.BASE_CFG)
    cfg["prompt_only_allowed_params"] = True
    cfg["prompt_show_bounds"] = True
    with_bounds = m.LLMPromptBuilder.build(DummyMonitor(cfg, "late"), 1700, False)
    assert "w_position=1.000000 [allowed, 0.3~2.0]" in with_bounds

    cfg2 = copy.deepcopy(cfg)
    cfg2["prompt_show_bounds"] = False
    no_bounds = m.LLMPromptBuilder.build(DummyMonitor(cfg2, "late"), 1700, False)
    assert "w_position=1.000000 [allowed]" in no_bounds
    assert "~" not in no_bounds.split("Current parameters:")[1].split("Output at most")[0]
    print("PASS prompt bounds toggle")


def test_speed_scale() -> None:
    cfg = copy.deepcopy(m.BASE_CFG)
    cfg.update(dict(episodes=1, episode_len=20, n_agents=4, device="cpu", curriculum_speed_scale=0.5))
    env = m.MovingLeaderFormationEnv3D(cfg)
    env.reset()
    env.episode_index = 2000
    assert abs(env._leader_speed_for_episode() - 5.0) < 1e-6
    env.episode_index = 1500
    assert abs(env._leader_speed_for_episode() - 4.0) < 1e-6
    print("PASS curriculum speed scale")


def test_regressions() -> None:
    cfg = copy.deepcopy(m.BASE_CFG)
    cfg["phase_min_effective_change_pct"]["late"] = 0.3
    mon = m.TrainingMonitor(cfg, DummyEnv())
    mon.training_phase = "late"
    mon.current_params["w_position"] = 1.97
    _, audit = mon.apply_safe_adjustment_audited(
        "w_position", "增加", "轻微", 1705, rule_phase="late"
    )
    assert audit["accepted"] is True

    cfg2 = copy.deepcopy(m.BASE_CFG)
    cfg2.update(dict(episodes=1, episode_len=200, n_agents=4, device="cpu",
                     actuator_tau=2.0, actuator_accel_max=1.3))
    env = m.MovingLeaderFormationEnv3D(cfg2)
    env.reset()
    vx = []
    for _ in range(120):
        env.step(np.ones((env.n, 3), dtype=np.float32))
        vx.append(float(env.vel[0, 0]))
    assert 7.5 < vx[109] < 8.6
    print("PASS late threshold + actuator regression")


if __name__ == "__main__":
    test_prompt_bounds_toggle()
    test_speed_scale()
    test_regressions()
    print("ALL PASS")
    sys.exit(0)
