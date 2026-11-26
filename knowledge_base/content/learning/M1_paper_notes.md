# M1 附：论文详细笔记（5 RL + 11 AST + 5 竞品）

> 说明：5 篇 RL 为基础精读，含公式/实验/局限/项目映射；11 篇 AST 为**摘要级卡片**（Zotero 有 PDF，逐篇精读后补页码级摘录）；付费论文不复制全文。
> 原文位置：Zotero key 见每节；本地 PDF 放 `knowledge_base/papers_local/`（不入 git）。

## 一、PPO（arXiv 1707.06347）

- **问题**：策略梯度步长难调；TRPO 二阶优化太重；希望一阶、可复用数据、稳定。
- **方法**：clipped surrogate：
  `L = E[min(rA, clip(r,1-ε,1+ε)A)]`，`r=πθ/πold`；多 epoch minibatch；GAE；value clipping。
- **关键直觉**：`A>0` 时 ratio 超过 `1+ε` 不再奖励；`A<0` 时低于 `1-ε` 不再惩罚。clip 是软信任域，不是硬约束。
- **实验**：MuJoCo 连续控制、Atari；比 TRPO 更简单、比 A2C 样本效率高；对 ε/学习率/advantage normalization 敏感。
- **局限**：on-policy、样本效率仍低；clip 不保证单调改进；超参多。
- **项目映射**：`experiment_core_3d.py` 的 clip=0.2、GAE(0.99,0.95)、多 epoch；`mappo_policy_node.py` 只推理。
- **自检**：为什么 PPO 能多 epoch 复用同一批数据？clip 失效时会发生什么？

## 二、GAE（arXiv 1506.02438）

- **问题**：优势估计的偏差-方差权衡；Monte Carlo 高方差，一步 TD 高偏差。
- **方法**：`A_t^GAE = Σ (γλ)^l δ_{t+l}`；λ=0 → TD，λ=1 → MC；与 value function 一起训练。
- **关键直觉**：λ 控制“看多远”；长序列/稀疏奖励需要较大 λ，但不能大到方差爆炸。
- **实验**：MuJoCo 连续控制；GAE(γ=0.99, λ=0.95–0.99) 稳定提升。
- **局限**：仍依赖 critic；λ 是超参；非平稳多智能体下优势估计会偏。
- **项目映射**：MAPPO/PPO 的 advantage；`ppo_gae.py` 有 λ=0/0.95/1 对比。
- **自检**：手算 4 步轨迹的 GAE；解释为什么减 baseline 不改期望梯度。

## 三、MAPPO（arXiv 2103.01955）

- **问题**：合作多智能体任务中，PPO 是否足够；CTDE 如何共享 critic；工程细节有多重要。
- **方法**：共享 actor + 集中 critic；参数共享；GAE；clip；value normalization；agent ID（异构时）；训练/执行分离。
- **关键直觉**：MAPPO 的“新意”不在损失，而在把 PPO 的工程细节做对；在 SMAC/MPE 上可超过 off-policy MARL。
- **实验**：SMAC、MPE、Hanabi 等；强 baseline；对 value normalization/共享 actor 敏感。
- **局限**：on-policy；集中 critic 输入随 N 增长；异构/部分可观测定制多；超参敏感。
- **项目映射**：`experiment_core_3d.py` 的 Actor/Critic；`assets/mappo_2d_seed555_actor.npz`；`mappo_bridge_math.py`。
- **自检**：MAPPO 与 MADDPG 的 critic 差异？为什么共享 actor 不会导致“所有 agent 一样”？

## 四、QMIX（arXiv 1803.11485）

- **问题**：CTDE 下如何把个体 Q 组合成联合 Q，同时保持可分散执行。
- **方法**：`Q_tot = f_mix(Q_1,...,Q_N; s)`，`∂Q_tot/∂Q_i ≥ 0`；mixing network 由 hypernetwork 生成非负权重；VDN 的推广。
- **关键直觉**：单调性保证 `argmax Q_tot` 可分解为个体 argmax；训练用全局状态，执行只用个体 Q。
- **实验**：SMAC；比 VDN 表达能力强；比集中 Q 可扩展。
- **局限**：单调性限制表达（非单调合作任务失败）；离散动作；off-policy 探索难。
- **项目映射**：未直接使用；`qmix_toy.py` 用表格演示单调混合；用于理解信用分配。
- **自检**：证明单调性下 argmax 可分散；举一个非单调反例。

## 五、MADDPG（arXiv 1706.02275）

- **问题**：多智能体环境下 DDPG 的 critic 如何利用全局信息；混合合作-竞争。
- **方法**：每个 agent 一个 actor `μ_i(o_i)` + 集中 critic `Q_i(x,a_1..a_N)`；target networks；soft update；replay buffer。
- **关键直觉**：集中 critic 缓解非平稳性；执行时 actor 只用局部观测；连续动作友好。
- **实验**：MPE 混合合作-竞争、通信、捕食者-猎物；比独立 DDPG 稳。
- **局限**：每个 agent 一个 critic，N 大参数多；off-policy 不稳定；对 reward scale 敏感。
- **项目映射**：未直接使用；`maddpg_toy.py` 用二次博弈演示集中 critic；用于对比 MAPPO。
- **自检**：为什么 critic 需要所有 agent 动作？执行时 actor 需要吗？

## 六、11 篇 AST（摘要级卡片，待逐篇精读）

> 统一四栏：他们做什么 / 最强证据 / 与我们的差异 / 原文定位。Zotero key 可直接在 Zotero 搜索。

### AST01 RB-LLM Control（2025, DOI 10.1016/j.ast.2025.111259, Zotero KQ3DL8SH）
- 做什么：LQR + 规则化 LLM 决策层；结构化 prompt 提升逻辑推理；处理扰动/模型不确定性。
- 证据：摘要级；未见端侧量化/多机集群。
- 差异：LLM 在控制回路，但不是端侧 SLM、不是相位协议、不是云-边集群。
- 定位：摘要/方法节；待补页码。

### AST02 UAV swarm RL benchmark（2025, DOI 10.1016/j.ast.2025.111539, Zotero 5NJXFKJF）
- 做什么：集中/分散/联邦 RL 的统一 benchmark；8 指标（训练时间、收敛、样本效率、稳定性、奖励等）。
- 证据：benchmark 级；无 LLM/量化。
- 差异：训练范式对比，可作为我们 MAPPO 设置的参照；不涉及语义瓶颈。
- 定位：实验设置/指标表；待补。

### AST03 Controller-guided MARL（2026, DOI 10.1016/j.ast.2026.113802, Zotero 3S25Q5ZD）
- 做什么：controller-guided MARL 做多机协同制导与控制。
- 证据：标题/摘要级；无端侧部署。
- 差异：纯 MARL，无 LLM 元控制/相位协议。
- 定位：方法节；待补。

### AST04 Hierarchical decoupled RL（2026, DOI 10.1016/j.ast.2026.113986, Zotero LMXRR4HE）
- 做什么：分层解耦 RL 做多机编队协同规划。
- 证据：标题级；无量化 SLM。
- 差异：分层 RL 与我们的“云端相位+端侧解析”不同层。
- 定位：方法节；待补。

### AST05 Asynchronous multi-objective（2026, DOI 10.1016/j.ast.2026.111760, Zotero PCQJE9XX）
- 做什么：异步多目标策略优化做任务分配+通信协调。
- 证据：标题级；无相位语义/安全层。
- 差异：任务分配层，可与我们的 phase 调度对话。
- 定位：方法/实验；待补。

### AST06 Resilience replanning（2025, DOI 10.1016/j.ast.2025.110791, Zotero IKPKNR3Z）
- 做什么：复杂地形/个体损毁/受限通信下的分布式任务重规划。
- 证据：标题级；无边缘 SLM。
- 差异：韧性/重规划 vs 我们的 PhaseLink 断连退化；可互相引用。
- 定位：方法/场景；待补。

### AST07 Self-organizing fencing（2026, DOI 10.1016/j.ast.2026.112130, Zotero XHM7UPDQ）
- 做什么：对非合作目标的自组织分布式围栏。
- 证据：标题级；群体行为控制，无 LLM/量化。
- 差异：任务不同；可作为群体控制背景。
- 定位：方法；待补。

### AST08 OAPO（2026, DOI 10.1016/j.ast.2026.113107, Zotero YT7N9KNB）
- 做什么：多约束雷达对抗的在线增强策略优化。
- 证据：标题级；对抗策略优化。
- 差异：无相位语义/端侧部署；对抗场景可参考。
- 定位：方法/实验；待补。

### AST09 Two-stage greedy auction（2024, DOI 10.1016/j.ast.2024.109146, Zotero K2EHU6KB）
- 做什么：两阶段贪心拍卖做大规模目标分配。
- 证据：标题级；组合优化。
- 差异：无 LLM/学习控制；可作任务分配基线。
- 定位：算法；待补。

### AST10 Bearing-based fault-tolerant（2025, DOI 10.1016/j.ast.2025.110897, Zotero FZJYZQHB）
- 做什么：固定翼集群方位容错编队 + 预设性能。
- 证据：标题级；控制理论。
- 差异：无 LLM/量化；与 3D 编队控制对话。
- 定位：方法；待补。

### AST11 LLM hyper-heuristic（2026, DOI 10.1016/j.ast.2026.114077, Zotero QMKT5AL8）
- 做什么：LLM 驱动超启发式做内外弹道一体化设计。
- 证据：标题级；LLM 离线优化。
- 差异：不是实时边缘控制；与 A 的“LLM 设计协议”可对话。
- 定位：方法；待补。

## 七、5 篇竞品/综述（笔记级）

- **CAIC**（`docs/文献精读2026/caic_li26h.pdf`）：LLM 控制 + 隐式通信；无云边异构、无相位语法/压缩收益量化。差异：我们的协议是显式 10-token 接口。
- **LieQ**（`lieq_paper.pdf`）：Lie 群结构量化；层维度，不是“量化档位×能力维度”。差异：我们做五档×能力维度+复现审计。
- **Kong 2024**（Zotero H7JG4JET）：UAV 集群通信/控制；4 份笔记在 `docs/文献精读2026/`。差异：语义接口/安全层。
- **Tang 2024 综述**（Zotero LAAC69E4）：MARL for UAV 综述；用于 M0/M1 背景与引用网络。
- **HiPER**（Zotero JN5KZ5VQ）：分层+显式信用分配；与 MAPPO 集中 critic 对比；用于信用分配专题。
- **LMUCS**（DOI 10.1016/j.ast.2026.112949）：0.5B 端侧 UAV 命令系统；任务/输出格式不同，不能直接同 judge 比较；B2 只作系统级参考。

## 八、待补清单

- [ ] 11 篇 AST 逐篇补页码级双语摘录（摘要/方法/实验各 1 段）。
- [ ] 5 篇 RL 从 arXiv PDF 抽段落做英中对照（当前为中文精读+公式）。
- [ ] CAIC/LieQ/Kong/Tang/HiPER 的原文定位与页码。
- [ ] LMUCS 的 prompt→JSON 适配层（只用于演示）。
