> **已取代（2026-11-25）**：下表"本项目"列与"本周结论连接"停在 11/25 重新审核之前，其中 GRPO CONDITIONAL-GO、PV-1..5、ASSIGNMENT_REPAIR 可执行化、71.8%±6.1pp / 57.3%±6.6pp 四项已被改写。请以 `三方法对照表_RoSLM_PRISM_SafePlan_20261125.md` 为准，Ro-SLM 列也已在该文件中由 11/11–11/13 的笔记回填。原文保留不改写。

# 三方法对照表（Ro-SLM / PRISM / SafePlan-UAV）定稿骨架（2026-11-27）

> 状态：**定稿候选**。PRISM 列提取自 11/18 笔记 §9；本项目列含 11/23–25 最新结果；**Ro-SLM 列 [待读]**（骨架见 `读书笔记_RoSLM_骨架_20261124.md`，精读执行后回填并定稿）。
> 用途：GRPO 奖励设计输入 + 论文 Related Work 对照素材。

| 维度 | Ro-SLM | PRISM | SafePlan-UAV（本项目） |
|---|---|---|---|
| teacher | LLM 生成任务/纠正代码 | GPT-4o closed-loop plans | 当前无 teacher；v0.3/v0.4 用 deterministic generator + SafetyLayer |
| 数据合成 | 多复杂度任务 + grounding + 增强 | scenario synthesis + masking + closed-loop rollout | 五类错误模板 + grouped paraphrase + hidden checks；v0.4 移除 shortcut 字段；**待补：repair 型澄清负例 + 契约 z 层对比样本（11/24 归因方向）** |
| 人工干预 | 需要部分人工审核 | 只配置 observation/action space 与超参 | 目前人工设计 schema/operator；heldout 泄漏审计与双工作区验证器自动化 |
| SFT 目标 | task plan / operation code | teacher actions 的 cross-entropy | operator label + corrected fields（completion-only loss） |
| 强化学习 | GRPO 可选 | 未见 GRPO | SFT 达标；**GRPO CONDITIONAL-GO（11/24 预注册规则）**：奖励 = deterministic validator 0/1 + PV-1..5 违规惩罚；v0.4 独立 heldout 后启动 |
| 验证 | AirSim / 行为阈值 | plan validation + robot tasks | SafetyLayer + **semantic post-validator（PV-1..5，11/23）** + task judge；**unsafe 11→0 / recovery 零损失** |
| 端侧重点 | onboard SLM | Llama-3.2-3B + LoRA | Qwen0.5B + LoRA |
| 安全机制 | 未作为主贡献 | 提到可加 safety guardrails | SafetyLayer 是核心贡献；**ASSIGNMENT_REPAIR 可执行化（11/26，AR-1..5）**；mission recovery L0–L4 定义 |
| **泛化证据（新）** | [待读] | [待读] | 同模板 fresh 98.13% vs **新模板（disjoint 150 条）nofields 71.8%±6.1pp / fields 57.3%±6.6pp（3 seeds）**——两档分开报告 |

## 本周结论连接

1. 新模板泛化大幅下降是**跨工作线的领域现象**：SafePlan disjoint（71.8%/57.3%）与 AST E21 held-out（Phase 68.3%、Basic 20.6%、ASSEMBLE 8.3%，S4-E21-RESULT-PASS 2026-11-21）方向一致——两篇论文的 Limitations/适用条件都必须如实分档。
2. GRPO 奖励在本项目侧已具备确定性来源（validator 0/1 + PV 规则），启动前置（归因明确 + 文献输入 + v0.4 独立 heldout）仅差 Ro-SLM 精读与 v0.4 heldout 复评。
