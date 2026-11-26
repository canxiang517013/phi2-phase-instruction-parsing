# M0 基础：从 MDP 到 MAPPO / QMIX / MADDPG

> 目标：把项目用到的 RL 概念讲成“能写代码、能读论文、能解释实验”的三层。每节末尾给项目落点与自检问题。
> 配套代码：`knowledge_base/notebooks/ppo_gae.py`、`mappo_toy.py`、`qmix_toy.py`、`maddpg_toy.py`。

## 1. MDP、POMDP 与“多智能体”到底难在哪

**MDP** 五元组 `(S, A, P, R, γ)`：状态、动作、转移、奖励、折扣。策略 `π(a|s)` 的目标是最大化期望折扣回报：

```
J(π) = E_{τ~π} [ Σ_t γ^t r_t ]
```

**POMDP**：智能体看不到完整状态，只能看到观测 `o`，需要信念 `b(s)` 或记忆。UAV 集群里，每架只看到局部位置/速度/相位，是典型的 Dec-POMDP。

**多智能体的三个难点**：
1. **非平稳性**：其他智能体也在学习，环境对单个智能体不是固定的。
2. **信用分配**：团队奖励 `r` 出现了，谁的贡献大？
3. **可扩展性**：联合动作空间随 N 指数增长。

项目对应：4 机/6 机、共享 actor、集中 critic、相位信号作为额外观测；`src/training/experiment_core_3d.py` 的 20 维观测 = 自身/邻居/目标/相位特征。

**自检**：为什么“每架无人机独立跑单智能体 PPO”在合作任务里会不稳定？提示：非平稳性 + 信用分配。

## 2. 策略梯度与 REINFORCE

策略梯度定理：

```
∇θ J = E[ ∇θ log πθ(a|s) · A(s,a) ]
```

最朴素的 REINFORCE 用 Monte Carlo 回报 `G_t` 代替 `A`：

```
θ ← θ + α Σ_t ∇θ log πθ(a_t|s_t) · (G_t - b(s_t))
```

`b(s)` 是 baseline，用来降方差；最优 baseline 接近 `V(s)`。

**问题**：方差大、样本效率低、更新步长敏感。

**自检**：为什么减去 baseline 不改变期望梯度？提示：`E[∇logπ · b(s)] = 0`。

## 3. Actor-Critic 与 GAE

Actor 学策略 `πθ`，Critic 学价值 `Vφ`。TD 误差：

```
δ_t = r_t + γ Vφ(s_{t+1}) - Vφ(s_t)
```

**GAE(γ, λ)** 把多步 TD 误差指数加权：

```
A_t^GAE = Σ_{l=0}^{∞} (γλ)^l δ_{t+l}
```

- `λ=0`：只看一步 TD，低方差高偏差。
- `λ=1`：接近 Monte Carlo，高方差低偏差。
- 项目：`γ=0.99`、`λ=0.95`、`clip=0.2`（`experiment_core_3d.py`）。

**自检**：`λ` 变大时，方差和偏差各怎么变？为什么长序列任务通常用 0.9–0.99？

## 4. PPO：把更新关进“信任域”

PPO 的目标：

```
L^CLIP(θ) = E_t [ min( r_t(θ) A_t, clip(r_t(θ), 1-ε, 1+ε) A_t ) ]
r_t(θ) = πθ(a_t|s_t) / πθ_old(a_t|s_t)
```

- `A>0` 时，ratio 超过 `1+ε` 就不再增加收益；`A<0` 时，低于 `1-ε` 也不再增加。
- 这不是硬约束，而是“超过就截断梯度”的软信任域。
- 工程细节：优势归一化、value loss 裁剪、梯度裁剪、多 epoch minibatch、学习率退火。

项目对应：`experiment_core_3d.py` 的 PPO 更新；`src/nodes/edge/mappo_policy_node.py` 只做推理。

**自检**：为什么 PPO 用 old policy 的 ratio，而不是直接对 `logπ` 做梯度？提示：重要性采样 + 多 epoch 复用。

## 5. CTDE：集中训练、分散执行

**CTDE** = Centralized Training with Decentralized Execution。

- 训练时：critic 可以看全局状态/所有智能体动作。
- 执行时：每个 actor 只看自己的局部观测，不依赖中心节点。

为什么有效：集中 critic 降低非平稳性、改善信用分配；分散 actor 保证部署时无通信/低延迟。

项目对应：MAPPO 共享 actor + 集中 critic；`mappo_policy_node.py` 在端侧只加载 actor npz。

**自检**：CTDE 的“集中”发生在训练还是执行？如果执行时也集中，会带来什么部署问题？

## 6. MAPPO：PPO 的多智能体工程化

MAPPO 的核心不是新损失函数，而是把 PPO 的工程细节做对：

1. **共享 actor**：所有同质智能体共用一套参数，样本效率高。
2. **集中 critic**：输入全局状态（或所有 agent 的观测拼接）。
3. **参数共享 + agent ID**：异构时可加 one-hot ID。
4. **价值归一化**：用 running mean/std 稳定 critic。
5. **GAE + clip + 多 epoch**：与单智能体 PPO 相同。
6. **训练/执行分离**：actor 只依赖局部观测。

项目对应：`experiment_core_3d.py` 的 `Actor`/`Critic`、`assets/mappo_2d_seed555_actor.npz`；`mappo_bridge_math.py` 把动作变成 PX4 速度 setpoint。

**自检**：MAPPO 与 MADDPG 的 critic 有什么不同？为什么 MAPPO 在合作任务上常更稳？

## 7. QMIX：值分解与单调性

QMIX 学一个联合 Q：

```
Q_tot(τ, a) = f_mix(Q_1(τ_1,a_1), ..., Q_N(τ_N,a_N); s)
```

约束 `∂Q_tot/∂Q_i ≥ 0`（单调），保证：

```
argmax_a Q_tot = (argmax_{a_1} Q_1, ..., argmax_{a_N} Q_N)
```

这样训练时用全局信息，执行时每个 agent 只用自己的 `Q_i` 贪心。

- 适合：合作、离散动作、值函数路线。
- 与 MAPPO 对比：QMIX off-policy、样本效率高；MAPPO on-policy、稳定、适合连续/高维动作。

项目对应：未直接使用；用于理解信用分配与 CTDE 的另一条路线。

**自检**：单调性约束解决了什么？如果去掉，执行时还能分散 argmax 吗？

## 8. MADDPG：集中 critic + 连续动作

每个 agent 有一个 actor `μ_i(o_i)` 和一个集中 critic `Q_i(x, a_1..a_N)`；critic 用全局状态和所有动作，actor 只用自己的观测。目标：

```
∇θ_i J = E[ ∇θ_i μ_i(o_i) · ∇a_i Q_i(x, a_1..a_N) ]
```

- 适合连续动作（UAV 速度/加速度）。
- 缺点：每个 agent 一个 critic，N 大时参数多；非平稳性仍存在。
- 与 MAPPO：MADDPG off-policy、DDPG 风格；MAPPO on-policy、PPO 风格。

项目对应：未直接使用；用于对比连续控制路线。

**自检**：MADDPG 的 critic 输入为什么需要所有 agent 的动作？执行时 actor 需要吗？

## 9. 信用分配：为什么“团队奖励”难

| 方法 | 思路 | 优点 | 缺点 |
|---|---|---|---|
| 共享 critic（MAPPO） | 一个 critic 看全局 | 简单、稳 | 个体贡献仍隐式 |
| 值分解（QMIX/VDN） | 联合 Q 分解为个体 Q | 可分散 argmax | 单调性限制表达 |
| 反事实（COMA） | 用反事实 baseline 算优势 | 信用更准 | 计算量大 |
| 分层（HiPER） | 分层 + 显式信用 | 结构清晰 | 实现复杂 |

项目对应：MAPPO 共享 critic + 相位信号；3D 实验的 Arm E/F/G 其实是在调“元控制信号”的信用（bounds/late），不是改信用分配算法。

**自检**：如果团队奖励只给最终成功，4 架无人机里“谁把编队带偏了”如何定位？你能设计一个反事实 baseline 吗？

## 10. 项目代码地图

| 概念 | 代码 | 说明 |
|---|---|---|
| PPO/GAE | `src/training/experiment_core_3d.py` | actor/critic、rollout、GAE、clip |
| MAPPO 推理 | `src/nodes/edge/mappo_policy_node.py` | 加载 npz actor，输出速度 setpoint |
| 桥接数学 | `src/nodes/edge/mappo_bridge_math.py` | 虚拟 leader、坐标变换、限幅 |
| 环境 | `experiment_core_3d.py` | 四面体、20 维观测、3 维动作 |
| 统计 | `scripts/analyze_3d_protocol.py` | AUC、置换、Holm |
| 复现 | `phase-aware-repro/` | 师兄 MAPPO + LLM 元控制 |

## 11. 练习与自检

1. 用 20 行伪代码写出 PPO 的 rollout→GAE→多 epoch 更新。
2. 手算一个 3 步轨迹的 GAE(γ=0.99, λ=0.95)，比较 λ=0/1。
3. 解释 MAPPO 的集中 critic 为什么能缓解非平稳性。
4. 写出 QMIX 的单调性约束，并证明 argmax 可分散。
5. 比较 MAPPO 与 MADDPG 在“4 机连续速度控制”下的优劣。
6. 读 `experiment_core_3d.py`，标出 actor 输入、critic 输入、奖励项、终止条件。
7. 读 `p04_sim_A_results.md`，解释为什么 Q4≈Q5 但 Qwen 差很多。

## 12. 延伸阅读

- PPO: arXiv 1707.06347
- GAE: arXiv 1506.02438
- MAPPO: arXiv 2103.01955
- QMIX: arXiv 1803.11485
- MADDPG: arXiv 1706.02275
- 综述：`docs/文献精读2026/` 的 Tang 2024 笔记
