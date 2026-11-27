# Research Brief：相位感知 LLM × 云-边 UAV 集群

> S0 artifact。所有 agent 启动时先读本文；数字以 `docs/01_实验基座_20261027.md` 为准。

## 1. 研究目标

把长态势压缩成 10-token 相位协议，让 2.7B 端侧 SLM 解析为结构化动作，经 parser 外安全层 + PhaseLink 进入 MAPPO/PX4 闭环；目标刊 **Aerospace Science and Technology（AST）**，内部初稿 2027-01-15，投稿窗口 2027-03-31。

## 2. 四条主张

| ID | 主张 | 当前状态 | 最强证据 | 主要弱点 |
|---|---|---|---|---|
| A | 10-token 相位协议是端侧可解析的语义瓶颈 | supported | G2 0/80 → G4 55.0%；G5 随机标签 63–70% 被跟随；G6 错误标签 100% 捏造 | G3/G4 单模型、小 n；B1b 仅 1 seed |
| B | 2.7B 上 Q4 与 Q8 的 phase 差异不可检测；旧 Q4 悬崖不可复现 | supported（降级版） | 服务器 3 seeds Q4−Q8 = −0.17±1.89pp，0/3 显著；basic ≥97.9% | 0.5B 仅 1 seed；跨环境方差大 |
| C | parser 外安全层 + PhaseLink 使错误不变成动作 | supported（语料+SITL） | 拦截 100%、误拦 0/240；残余 13/160；E06 60 集 Q5 50.8% vs Qwen 19.3% | 无实机/对抗长跑；RECONFIGURE 契约缺口 |
| D | 3D 饱和/负结果作为迁移边界 | boundary | 5 方法×10 seeds 100%；F10 Δ−0.364、p_holm=0.210 | 只作 Discussion/Limitations |

## 3. 非目标

- 不宣称“Q4 悬崖”“Q4 稳定伤 z 约 5pp”。
- 不宣称“3D phase-aware 优于 baseline”。
- 不宣称“3v3 六机已验证”“实机飞行”“SOTA/优于现有方法”。
- 不把 SITL 写成 flight test；不把 pilot 写成稳定结果。
- 不做全自动论文生成；不做无人工 gate 的投稿。

## 4. 可用数据与工具

- 数字源：`docs/01_实验基座_20261027.md`；约束：`docs/00_投稿约束卡_20261027.md`。
- 实验结果：`results/`、`evaluation/`；知识库：`knowledge_base/`。
- 文献：Zotero（11 篇 AST + 68 PDF）、`docs/文献精读2026/`、`external/LMUCS/`。
- 仿真：AirSim Blocks + PX4 SITL + ROS2；服务器 RTX 4090（训练）。
- 写作：`docx`/`pdf`/`pptx`/`xlsx`/`visualize`。

## 5. 协作与评审

- 导师周报：每周汇总“目标/工作/问题/措施/结果/下周计划”。
- 证据分级：`[事实]` / `[推断]` / `[待核]`；没有 DOI/页码/实验路径不写正文。
- 人工 gate：S0 目标/主张；S4 claim 变更；S5 实验协议；S7 claim 状态；S9 投稿。
- 不删除/移动/commit/push；不提交投稿；不启动 GPU 训练，除非明确授权。

## 6. 已知风险

1. 旧 Q4 产物构建记录缺失；Q4 结论依赖服务器同环境矩阵。
2. 同 seed 跨环境差异大（本地 54.5% vs 服务器 93.0%）。
3. E06 执行器 gap 使 full_task_success=0；任务成功率不能作主指标。
4. RECONFIGURE 契约缺口导致 0/19–20，不是模型失败。
5. 11 篇 AST 深读仍停留在摘要卡；需要页码级证据。

---

> 2026-11-20 迁移：SafePlan-UAV 已迁至 `research_safeplan/`（claims E1/E2/F/G1/G2/H，数字源 `docs/SafePlan_实验基座_20261120.md`）。本文只保留 AST A–D；不要在本工作区引用 SafePlan 数字。
>
> 2026-11-27：SafePlan-UAV 工作区已迁至 `projects/safeplan_uav/research/`，数字源为 `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`；上条中的两个路径已不存在。
