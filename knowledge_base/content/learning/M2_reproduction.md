# M2 复现：从玩具算法到项目链路

> 目标：每个脚本都能独立跑；先复现“机制”，再复现“项目数字”，最后才谈论文全量复现。
> 运行环境：Windows `.venv`（Python 3.12，numpy/torch）；项目链路另需 WSL ROS2/PX4（见 M3）。

## 0. 每个脚本的输入/输出/常见错误

| 脚本 | 输入 | 输出 | 常见错误 |
|---|---|---|---|
| `ppo_gae.py` | 无（内置 corridor MDP） | GAE λ 对比 + greedy 成功率 | numpy 版本过旧；把 `logp_old` 用错 |
| `mappo_toy.py` | 无（2 agent 线任务） | 成功率 + 共享策略表 | actor 输入用了全局状态（破坏 CTDE） |
| `qmix_toy.py` | 无（2 agent 合作博弈） | Q_tot 与 greedy 动作 | 单调权重取负；把 Q_tot 当个体 Q |
| `maddpg_toy.py` | 无（连续二次博弈） | 学到的动作 vs 目标 | critic 只输入自己动作；target 网络未软更新 |
| `p04_replay.py` | `results/p04_sim_A/` 日志 | 接受率/McNemar/逐类 | 在非仓库根运行；日志缺失被当成 0 |

## 1. 五个最小复现

| 脚本 | 复现什么 | 运行 | 预期 |
|---|---|---|---|
| `ppo_gae.py` | PPO clip + GAE(γ,λ) | `python knowledge_base/notebooks/ppo_gae.py` | GAE λ=0/0.95/1 对比；greedy 成功率 1.00 |
| `mappo_toy.py` | 共享 actor + 集中 critic（CTDE） | `python .../mappo_toy.py` | 2 agent 都到终点；成功率 1.00 |
| `qmix_toy.py` | 单调值分解 + 可分散 argmax | `python .../qmix_toy.py` | greedy joint action [1,1]；Q_tot≈1 |
| `maddpg_toy.py` | 集中 critic + 连续动作 | `python .../maddpg_toy.py` | 学到的动作接近 [0.5,-0.5]；success True |
| `p04_replay.py` | E06 命令级接受率 + McNemar | `python .../p04_replay.py` | Q5 50.8%、Q4 53.4%、Qwen 19.3%；p=0.678/3e-9 |

### 读代码的顺序

1. `ppo_gae.py`：先看 `gae()`，再看 `train()` 的 ratio/clip；这是所有 PPO 系算法的骨架。
2. `mappo_toy.py`：看 `rollout()` 里 actor 只用自己的位置，`v[pos[0],pos[1]]` 是集中 critic；这就是 CTDE。
3. `qmix_toy.py`：看 `q_tot()` 的 `softplus(w)`；非负权重保证单调。
4. `maddpg_toy.py`：看 critic 输入 `[s_all, a_all]`，actor 只输入自己的 state。
5. `p04_replay.py`：把“离线指标”与“闭环日志”对上；注意 Q4 缺 4 条、Qwen 缺 1 条。

## 2. 项目链路复现

### 2.1 LMUCS 原生指标（B2）

```bash
# 官方 after 输出已给：EM 85.49%、CA 91.34%、0.2706s
cat evaluation/lmucs_native_accuracy.txt
# 若要重跑：external/LMUCS/README + Ollama 模型 qwen2.5_0.5b_drone_q4
```

注意：LMUCS 输出是命令字符串，不是我们的 JSON；**不能直接按我们的 judge 打分**。B1b 才是同任务/同预算的公平基线。

### 2.2 QLoRA → merge → GGUF → 评测

```bash
# 冒烟（不覆盖正式权重）
PHI2_SMOKE=40 python src/training/train_qlora.py
# 正式（服务器/本地，谨慎）
PHI2_VER=v5 PHI2_SEED=20261027 python src/training/train_qlora.py
PHI2_VER=v5 PHI2_SEED=20261027 python src/training/merge_and_quantize.py
python llama.cpp/convert_hf_to_gguf.py phi2-v5_s20261027-merged --outtype f16 --outfile v5_s20261027-fp16.gguf
./llama.cpp/build/bin/llama-quantize.exe v5_s20261027-fp16.gguf v5_s20261027-Q4_K_M.gguf Q4_K_M
python src/evaluation/eval_run.py --model v5_s20261027-Q4_K_M.gguf --label demo-Q4 --testset phase
```

### 2.3 P0-4 闭环回放

```bash
python knowledge_base/notebooks/p04_replay.py
# 实时复跑见 experiments/E06/README.md（需 AirSim + WSL PX4/ROS2）
```

### 2.4 3D 实验

```bash
python src/training/experiment_core_3d.py --methods baseline phase_aware --seeds 1 2 3 --episodes 2500 --results-dir results/demo_3d
python scripts/analyze_3d_protocol.py --results-dir results/demo_3d --n-perm 2000
```

## 3. 论文复现的边界

| 论文 | 能否全量复现 | 本项目做法 |
|---|---|---|
| PPO/GAE/MAPPO/QMIX/MADDPG | 可以（小环境） | 5 个最小脚本；不是原论文大规模 benchmark |
| 师兄 phase-aware 仓库 | 可以 | `phase-aware-repro/` 43 run，7/10 定量一致 |
| LMUCS | 部分 | 原生指标 + 模型；无同 JSON 判分 |
| 11 篇 AST | 多数不可 | 无可复现代码/数据；做“可复现性卡片” |
| CAIC/LieQ/Kong/Tang/HiPER | 多数不可 | 读笔记 + 差异分析；不硬造 |

**原则**：不能把“跑了一个 toy”写成“复现了论文”。复现卡片必须写：代码/数据是否公开、超参是否齐全、指标是否可对齐、障碍是什么。

## 4. 练习

1. 把 `ppo_gae.py` 的 GAE 改成 `λ=0.5`，观察成功率/方差。
2. 把 `mappo_toy.py` 的集中 critic 改成每个 agent 一个 critic（MADDPG 风格），比较收敛。
3. 把 `qmix_toy.py` 的单调权重改成可正可负，观察 argmax 是否还可分散。
4. 用 `p04_replay.py` 的日志，按 phase 类别画接受率柱状图。
5. 写一个 3 行脚本，从 `results/p04_sim_A/logs` 统计 Qwen 的拒绝原因分布。
