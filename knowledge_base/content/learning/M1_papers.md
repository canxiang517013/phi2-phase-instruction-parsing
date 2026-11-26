# M1 论文库：阅读方法、双语策略与 22 篇卡片

> 数据源：`knowledge_base/data/papers.json`；原文位置：Zotero（本地 sqlite/附件）+ `docs/文献精读2026/` + `external/LMUCS/`。
> 详细笔记：`M1_paper_notes.md`（5 篇 RL + 11 篇 AST 摘要卡 + 5 竞品）；本文是阅读方法与索引。
> 原则：开源的做全文/段落级双语；付费的只做**章节级双语摘录 + 页码/段落定位**，不复制全文；没有代码/数据的论文做“可复现性卡片”，不硬造复现。

## 1. 怎么读一篇论文（45 分钟模板）

1. **5 分钟**：题目/摘要/图 1/结论 → 用一句话写下“它解决什么问题、用什么方法、最强证据是什么”。
2. **15 分钟**：方法节 → 画出输入/输出/损失/训练循环；标出与 MAPPO/PPO 的关系。
3. **10 分钟**：实验节 → 数据集、baseline、指标、seed、统计检验；找“没有比什么”。
4. **10 分钟**：局限/失败案例 → 哪些条件不成立；与我们的项目差在哪。
5. **5 分钟**：写卡片 → 问题/方法/证据/局限/与项目差异/可复现性。

卡片模板：

```text
【问题】
【方法】（输入/输出/损失/训练）
【实验】（数据/baseline/指标/seed/统计）
【结论】（作者主张 + 证据强度）
【局限】
【与我们的差异】（为什么不是增量）
【可复现性】（代码/数据/超参/障碍）
【原文定位】（页码/章节/图号）
```

## 2. 双语策略

| 类型 | 做法 | 产出 |
|---|---|---|
| 开源（PPO/GAE/MAPPO/QMIX/MADDPG） | arXiv PDF 全文，按段落做英中对照；关键段落保留英文原文 | `papers/<id>/bilingual.md` |
| 付费 AST（11 篇） | 只摘录摘要/方法/实验/结论的关键句，配中文翻译 + 页码/章节定位；不复制全文 | `papers/<id>/notes.md` |
| 本地竞品（CAIC/LieQ/Kong/Tang/HiPER） | 用 `docs/文献精读2026/` 的笔记 + PDF 定位；补“与项目差异” | `papers/<id>/notes.md` |
| LMUCS | 只做任务/输出格式/指标口径对照，不做全文翻译 | `papers/LMUCS/notes.md` |

> 原文 PDF 放 `knowledge_base/papers_local/`（`.gitignore`，仅个人学习）；仓库只提交元数据、笔记和定位。

## 3. 五篇 RL 基础（M0 配套）

| ID | 论文 | 核心 | 项目落点 | 复现 |
|---|---|---|---|---|
| PPO | Schulman 2017, arXiv 1707.06347 | clip 目标、信任域、多 epoch | `experiment_core_3d.py` | `ppo_gae.py` |
| GAE | Schulman 2015, arXiv 1506.02438 | λ-return、偏差-方差 | 同上 | `ppo_gae.py` |
| MAPPO | Yu 2022, arXiv 2103.01955 | 共享 actor + 集中 critic + PPO 工程细节 | `experiment_core_3d.py`、`mappo_policy_node.py` | `mappo_toy.py` |
| QMIX | Rashid 2018, arXiv 1803.11485 | 单调值分解、可分散 argmax | 对比路线 | `qmix_toy.py` |
| MADDPG | Lowe 2017, arXiv 1706.02275 | 集中 critic + 连续动作 | 对比路线 | `maddpg_toy.py` |

**阅读顺序**：GAE → PPO → MAPPO → QMIX → MADDPG。先理解“优势估计”，再理解“策略更新”，最后比较“多智能体信用分配”。

## 4. 十一篇 AST 同刊论文

数据来自 `docs/02_期刊调研_20261027.md` §4；Zotero 均有 PDF（key 见 `papers.json`）。

| # | 短标题 | 年 | DOI | 与我们的差异 |
|---|---|---|---|---|
| 1 | RB-LLM Control | 2025 | 10.1016/j.ast.2025.111259 | LLM 决策层，不是端侧量化 SLM/多机/相位协议 |
| 2 | UAV swarm RL benchmark | 2025 | 10.1016/j.ast.2025.111539 | 训练范式对比，无 LLM/量化/语义瓶颈 |
| 3 | Controller-guided MARL | 2026 | 10.1016/j.ast.2026.113802 | 纯 MARL，无 LLM 元控制/端侧部署 |
| 4 | Hierarchical decoupled RL | 2026 | 10.1016/j.ast.2026.113986 | 分层 RL，不是语义协议/量化 SLM |
| 5 | Asynchronous multi-objective | 2026 | 10.1016/j.ast.2026.111760 | 任务分配层，无相位语义/安全层 |
| 6 | Resilience replanning | 2025 | 10.1016/j.ast.2025.110791 | 韧性/重规划，不是边缘 SLM；与 PhaseLink 可对话 |
| 7 | Self-organizing target fencing | 2026 | 10.1016/j.ast.2026.112130 | 群体行为控制，无 LLM/量化 |
| 8 | OAPO radar countermeasures | 2026 | 10.1016/j.ast.2026.113107 | 对抗策略优化，无相位语义/端侧 |
| 9 | Two-stage greedy auction | 2024 | 10.1016/j.ast.2024.109146 | 组合优化，无 LLM/学习控制 |
| 10 | Bearing-based fault-tolerant | 2025 | 10.1016/j.ast.2025.110897 | 控制理论，无 LLM/量化 |
| 11 | LLM hyper-heuristic | 2026 | 10.1016/j.ast.2026.114077 | LLM 离线优化，不是实时边缘控制 |

**写作用法**：Related Work 不要逐篇复述；按“训练范式 / 任务分配 / 编队控制 / LLM 优化”四组对话，每组用 1–2 句说“他们做到什么、我们不同在哪”。

## 5. 五篇竞品/综述 + LMUCS

| ID | 作用 | 关键差异 |
|---|---|---|
| CAIC | 最接近的 LLM 控制竞品 | 无云边异构、无相位语法/压缩收益量化 |
| LieQ | 量化竞品 | 层维度量化，不是“档位×能力维度” |
| Kong 2024 | UAV 集群通信/控制 | 与语义接口/安全层不同 |
| Tang 2024 | MARL for UAV 综述 | 提供 CTDE/MAPPO 背景与引用网络 |
| HiPER | 信用分配 | 分层/显式信用；与 MAPPO 集中 critic 对比 |
| LMUCS | 外部 0.5B 基线 | 任务/输出格式不同，不能直接同 judge 比较 |

## 6. 读完后应该能回答

1. 为什么 PPO 的 clip 不是硬约束？它和 TRPO 的关系？
2. MAPPO 在什么条件下会输给 off-policy MARL？项目为什么选 MAPPO？
3. QMIX 的单调性约束牺牲了什么表达能力？
4. 11 篇 AST 里，哪两篇最可能被审稿人拿来比较？我们的“不是增量”怎么写？
5. LMUCS 的 EM/CA 与我们的 phase 准确率为什么不能直接比？
