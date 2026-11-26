# notebooks/：可运行复现

| 文件 | 内容 | 运行 | 结果 |
|---|---|---|---|
| `ppo_gae.py` | PPO clip + GAE(γ,λ) 表格实现 | `python knowledge_base/notebooks/ppo_gae.py` | λ 对比；成功率 1.00 |
| `mappo_toy.py` | 共享 actor + 集中 critic（CTDE） | `python .../mappo_toy.py` | 2 agent 到达；成功率 1.00 |
| `qmix_toy.py` | 单调值分解 + 可分散 argmax | `python .../qmix_toy.py` | greedy [1,1]，Q_tot≈1 |
| `maddpg_toy.py` | 集中 critic + 连续动作 | `python .../maddpg_toy.py` | 学到的动作接近 [0.5,-0.5]；success True |
| `p04_replay.py` | E06 命令级接受率 + McNemar | `python .../p04_replay.py` | 50.8/53.4/19.3%；p=0.678/3e-9 |

## 说明

- 前四个是**算法机制的最小实现**，不是原论文的大规模复现；刻意用表格/小网络，便于看清公式。
- `p04_replay.py` 读的是仓库里已归档的 60 集日志，不依赖 AirSim/PX4；用于验证分析口径。
- 运行环境：仓库根 `.venv`（numpy/torch）；不需要 GPU。
- 所有脚本无文件写入；只打印结果。

## 扩展

- 想把 toy 改成 notebook：用 `jupytext` 或手动把 `if __name__ == "__main__":` 下面的调用拆成 cell。
- 想接真实环境：`mappo_toy.py` 的 `step()` 换成 `src/training/experiment_core_3d.py` 的环境接口；actor 换成 torch MLP。
- 想复现论文数字：先读 `M2_reproduction.md` §3 的边界，不要把 toy 结果写成论文复现。
