# 三方法对照表（Ro-SLM / PRISM / SafePlan-UAV）定稿候选 v2（2026-11-25）

> 取代 `三方法对照表_RoSLM_PRISM_SafePlan_20261127.md`（定稿骨架）。骨架的"本项目"列停在 11/25 重新审核之前，含 4 项已被改写的结论。
> Ro-SLM 列取自 11/11 上半、11/12 下半、11/13 定稿三份笔记；PRISM 列取自 11/18 笔记 §9 及正文。**两篇均未重读原文**，笔记标为 `[待核]` 的地方这里保留。
> 本项目列全部为统一口径（真实 SafetyLayer + 含 formation 的命令匹配）下的审核后结果，出处见 `projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md`。
> 用途：GRPO 奖励设计输入、论文 Related Work 素材。GRPO 奖励设计见文末，状态是草案。

## 1. 对照表

| 维度 | Ro-SLM | PRISM | SafePlan-UAV（本项目） |
|---|---|---|---|
| teacher | GPT-5.1（指令生成、增强、奖励）、o4-mini（ground truth 代码）；代码 `train_rl.py` 的奖励模型写的是 GPT-5.2 | GPT-4o closed-loop plans | 无 teacher；v0.3/v0.4 用确定性生成器 + SafetyLayer |
| 数据合成 | 任务指令生成 → corrective grounding → 真实场景增强 → 删除代码注释；203 个任务、598 个指令-代码对（train/eval 492/106） | scenario synthesis + masking + closed-loop rollout | 五类错误模板 + 分组改写 + hidden checks；v0.4 移除 shortcut 字段。已知缺陷：v0.3 有 6 个模板跨 split，v0.4 的 160 条 heldout 与训练模板完全重叠 |
| 人工干预 | 53/203（26%）的任务需人工辅助 grounding；≥5 步任务由专家审核 | 只配置 observation/action space 与超参 | 人工设计 schema 与算子；尚无人工撰写的 heldout |
| SFT 目标 | task plan / 操作代码；Llama-3.1-8B，LoRA r16/α32，60 epochs | teacher actions 的 cross-entropy；Llama-3.2-3B + LoRA | operator label + corrected fields（completion-only loss）；Qwen2.5-0.5B-Instruct，LoRA r16/α32，100 步冒烟 |
| 强化学习 | GRPO，从 SFT adapter 继续，lr 2e-6，group size 8；去掉 GRPO 后 Advanced Completeness 只降 0.6pp，Basic 不变 | 未见 GRPO | 未启动。11/24 的 CONDITIONAL-GO 已不适用，待基于 v0.4 nofields 主线模型重新归因（排期 12/2） |
| 奖励来源 | LLM 解释生成代码的机器人行为，与 ground truth 行为比较，一致为 1、否则为 0；是否严格 0/1、parser 失败如何回退 `[待核]` | 无 RL。训练数据经 plan validation 过滤：移除后成功率 90.9% → 45.5% | 确定性 validator 的 0/1 判定（设计输入，未定稿，见 §3） |
| 验证 | AirSim 状态转移 [x, y, z, θ]；Completeness = 正确动作数 / 总动作数，全对才算成功 | plan validation + 三个机器人任务 | SafetyLayer + 定版 semantic post-validator（PV-1..4 + PV-6a/6c）+ task judge。v0.3 heldout 上 hybrid 的 unsafe 从 11 降到 0、recovery 43 不变 |
| 部署约束 | Llama-3.1-8B，约 16 GB，Jetson AGX Orin 可推理；推理延迟未报告 `[待核]`；3B/1B 未探索 | Llama-3.2-3B + LoRA，Jetson Orin NX；真实网络条件下比云端 GPT-4o（均值 3.64 s）快 1 s 以上，且不依赖网络 | Qwen0.5B + LoRA；训练与评测在 RTX 4090 上完成，机载延迟未见记录 |
| 安全机制 | 无独立的指令级 validator；直接 `exec()` 模型生成的 Python，timeout 逻辑被注释；安全控制靠仿真隔离与异常捕获 | 论文承认继承 LLM 的安全脆弱性，建议另加 guardrails | SafetyLayer 是核心贡献，外加 post-validator 与确定性兜底。ASSIGNMENT_REPAIR v2 只对完全重复的条目去重，155 条 assignment 样本全部交澄清。mission recovery 只有指标定义，没有测量 |
| 泛化证据 | real-world mapping 下 Basic 97.7% → 93.2%、Advanced 70% → 75%；只用简单或只用复杂任务训练，另一侧成功率为 0；3 次运行取平均，未报置信区间 | 蒸馏后达到 GPT-4o 的 93% 以上；under-specified exploration 上 75%，低于 GPT-4o 的 83.3% | 同模板 fresh 160 条：157/160 = 98.13%。template-disjoint 150 条：fields 57.1% ± 8.4pp、nofields 71.8% ± 7.4pp（3 seeds）；真实 unsafe 1–8/150。"模板没见过"与"任务语义不同"混在一起，不能单独归因 |

## 2. 三者的共同点与差异

- 共同点：都依赖"合成数据 + 验证过的监督目标"，都不指望靠 prompt 让小模型可靠输出。
- 奖励：Ro-SLM 用 LLM 判行为，PRISM 用 validator 过滤数据而不做 RL，本项目用 validator 直接打分。三者都在避免"文本相似即正确"。
- 安全：只有本项目把指令级安全层作为主贡献。Ro-SLM 与 PRISM 都把安全交给仿真隔离或后续 guardrails。
- 泛化：Ro-SLM 用人工验证的独立测试集与 real-world mapping 评测；本项目的 disjoint 集仍是构造集，且语义来源与模板混淆。本项目的"新模板泛化"主张目前弱于 Ro-SLM 的证据。

## 3. GRPO 奖励设计输入（草案，待 12/2 重新归因后定稿）

1. 奖励形态：沿用确定性 validator 的 0/1 判定，不借用 LLM-as-reward。validator 比较的是命令字段与期望行为，本身就是行为级奖励（Ro-SLM 定稿 §8.4 的结论不变）。
2. 奖励与判分口径必须一致：按 11/25 确认的口径，operator 标签不对也算错，所以 reward = 1 当且仅当 operator 正确且命令或动作正确，与评测里的 `task_correct` 相同。
3. post-validator 触发是否作为惩罚项尚未决定。骨架里写的"PV-1..5 违规惩罚"已过时：PV-5 已弃用，定版是 PV-1..4 + PV-6a/6c。
4. 预期收益应保守：Ro-SLM 自己的 GRPO 只带来 0.6pp 的 Completeness 提升，主要增益来自数据（混合复杂度、场景增强）。本项目的优先级应是 v0.5 的数据设计，其次才是 GRPO。
5. 是否启动 GRPO 取决于 12/2 基于主线模型的重新归因。11/24 的判定以 v0.3 单次输出为输入，已作废。

## 4. 仍未解决

- Ro-SLM（2026-11-26 已读原文 25 页，Zotero 笔记 V5Q6LN6B）：奖励**严格为 0/1**，生成代码与 ground truth 的行为完全匹配才记 1（p.14，Appendix C）；奖励模型论文写 GPT-5.1（p.5）。论文**未报告**：parser 失败回退、防 reward hacking、合成数据去重、Jetson 推理时延；3B / 1B 结果论文明确写 “remains to be explored”（p.9）。仅 parser 回退仍需读代码。
- PRISM：invalid rollout 的判定是否依赖 teacher 自身的成功信号、能否迁移到 SafetyLayer 反馈（PRISM 笔记 §11）。
- 本项目： disjoint 上泛化差距的归因；"命令对、标签错"残留的模型侧方案。

## 修订记录

- 2026-11-25 v2：本项目列同步 11/25 重新审核后的结论——post-validator 定版为 PV-1..4 + PV-6a/6c（PV-5 弃用）；GRPO CONDITIONAL-GO 改为"已不适用、待重新归因"；disjoint 数字改为统一口径（57.1% ± 8.4pp / 71.8% ± 7.4pp，真实 unsafe 1–8/150）；ASSIGNMENT_REPAIR 由"28/32 可执行"改为 v2 的"155 条全部交澄清"。Ro-SLM 列由 `[待读]` 回填为 11/11–11/13 笔记内容。
- 2026-11-26 v3：Ro-SLM 一行按原文核对更新（见 §4）；Ro-SLM 已入 Zotero（LVG742C5）。
- 2026-11-27 骨架（原名）：首版。
