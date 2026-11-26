# 学习路径：8 周从 RL 基础到项目复现

> 面向“群集智能与强化学习”专硕小方向；每周 8–10 小时。目标不是“读完”，而是“能讲、能写、能跑”。
> 配套：M0 基础、M1 论文库、M2 复现、M3 工程、M4 实验设计。

## 周 0：环境与地图（2–3 小时）

- 读 `01_project_overview.md`、`02_timeline.md`；
- 跑 `ppo_gae.py`、`p04_replay.py`；
- 打开 `knowledge_base/site/index.html`，把 Dashboard/Timeline/Experiments 各点一遍。

**验收**：能用自己的话讲出 A/B/C/D 四条主张与各自最强证据；能解释 Q4 悬崖为什么撤回。

## 第 1 周：MDP、策略梯度、GAE

- 读：GAE（arXiv 1506.02438）§1–4；PPO（1707.06347）§3–5。
- 代码：逐行读 `ppo_gae.py` 的 `gae()`、`train()`；改 λ=0/0.5/1 做对比。
- 练习：手算 4 步轨迹的 GAE；解释 baseline 为什么不改期望梯度。
- 验收：能写出 PPO clip 目标并解释 `min` 的两支；能画 GAE 的偏差-方差曲线。

## 第 2 周：PPO 工程细节与 MAPPO

- 读：MAPPO（2103.01955）§3–5；`experiment_core_3d.py` 的 actor/critic/rollout。
- 代码：跑 `mappo_toy.py`；把集中 critic 改成 per-agent critic，比较收敛。
- 练习：列出 MAPPO 的 6 个工程细节；解释 CTDE 的“集中”发生在哪。
- 验收：能在 20 行内写出 MAPPO 的训练循环；能解释为什么共享 actor 不等于共享 critic。

## 第 3 周：QMIX / MADDPG / 信用分配

- 读：QMIX（1803.11485）§3–4；MADDPG（1706.02275）§3–4；HiPER 笔记。
- 代码：跑 `qmix_toy.py`、`maddpg_toy.py`；改单调权重为可负，观察 argmax。
- 练习：比较 MAPPO/QMIX/MADDPG 的 critic 输入、on/off-policy、动作空间。
- 验收：能证明 QMIX 单调性下 argmax 可分散；能解释 MADDPG 的集中 critic 为什么缓解非平稳。

## 第 4 周：项目论文 A/B/C/D

- 读：`docs/03_差距与创新_20261027.md`、`docs/04_交叉分析_20261027.md`、`docs/00_投稿约束卡`。
- 读论文卡片：11 篇 AST + CAIC/LieQ/Kong/Tang/HiPER。
- 练习：为每篇 AST 写“问题-方法-证据-与我们的差异”四栏；挑 2 篇做 10 分钟组会讲解。
- 验收：能回答“为什么不是增量”；能写出 A/B/C 的摘要句与 Limitations。

## 第 5 周：LLM 端侧链路（QLoRA/GGUF/量化）

- 读：QLoRA（2305.14314）摘要/方法；`src/training/train_qlora.py`、`merge_and_quantize.py`。
- 代码：跑 `PHI2_SMOKE=40` 冒烟；读 `eval_run.py` 的六指标；跑 `p04_replay.py`。
- 练习：解释 NF4/双重量化/LoRA r=8；比较 FP16/Q8/Q6/Q5/Q4 的 bpw 与显存。
- 验收：能画出 QLoRA→merge→GGUF→llama.cpp 的流程图；能解释 Q4 为什么在 2.7B 上无可检测代价。

## 第 6 周：安全层、PhaseLink、闭环工程

- 读：`src/common/safety_layer.py`、`phase_rules.py`、`phase_link.py`；M3 工程手册。
- 代码：跑 E06 的 `p04_replay.py`；读 `p04_episode_driver.py`；若环境可用，跑 1 集。
- 练习：为 RECONFIGURE 契约缺口写修复方案；画 5 层安全层的拒绝路径。
- 验收：能解释“模型可以错，但动作不能错”；能定位 Qwen 的 `ids-invalid`。

## 第 7 周：3D 实验与统计

- 读：`experiment_core_3d.py`、`analyze_3d_protocol.py`、撤回记录、F/G 归因。
- 代码：跑小规模 3D（3 seeds ×2 方法 ×200 集）；跑置换/Holm。
- 练习：复算 3-seed −18.5% 为什么是种子选择效应；解释 Arm E 的 bounds 混杂。
- 验收：能设计一个 2×2 归因实验；能解释“不显著≠等价”。

## 第 8 周：从实验到论文

- 读：`docs/01`、`02_期刊调研`、`05_补实验清单`；AST 投稿约束。
- 练习：写一页 Methods（A/B/C），一页 Experiments（E02/E06/E09/E13/E18），一页 Limitations。
- 代码：用 `knowledge_base/data/*.json` 生成一张自己的图表；把结果写进知识库。
- 验收：能独立写“主张-证据-边界”三段；能列出还缺的 P0 实验。

## 每周固定动作

1. 周一：读论文/卡片，写 5 行摘要。
2. 周三：跑代码/改一个参数，记录结果。
3. 周五：写“本周问题-措施-结果”，更新知识库 `learning` 进度。
4. 周日：自检清单（M4 §7），把未解决问题加入 `project.json` 的 issues。

## 结业标准

- 能独立讲清 MAPPO/PPO/GAE，并手写 toy；
- 能复跑 E02/E06/E18 的关键数字；
- 能解释项目四条主张的证据与边界；
- 能提出一个可执行的补实验（含样本量、指标、停止规则）。
