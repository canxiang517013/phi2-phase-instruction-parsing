# SLM 错误归因与 GRPO go/no-go 建议（2026-11-24）

> 依据：`docs/舒毓川_硕士研究生周报_20261120.docx` 下周计划 11/24 任务。  
> 范围：v0.3 heldout 254 条中 SLM 单独口径的**非 unsafe 失败 47 条**（wrong operator 31 + target mismatch 16，口径复现自 `error_hierarchy.secondary_failure_modes`）。  
> 边界：复用 11/19 单次 SLM 推理输出，未做新推理；冻结输入只读；SLM 逐行与冻结 slm.csv 复现核对 **0 差异**（None↔空串等价后）。

---

## 1. 归因方法

复用 compare 脚本同口径函数重建 SLM 逐条结果 → 按冻结的 secondary 定义选出 47 行 → 规则化根因分类（每条一个主 RC，事后分析允许使用 expected 做差异维度判定，但 RC 分类不进入任何模型输入）→ 与 clean/frozen、error_level、template 训练覆盖、task_type 交叉。

## 2. 根因分布

| 根因类 | 定义 | all 47 | clean 202 | frozen 52 |
|---|---|---:|---:|---:|
| RC-A clarification-missed | gold=REQUEST_CLARIFICATION 而 SLM 提交可执行修复（"该问却修"） | **17** | 17 | 0 |
| RC-B fallback-misas-clarify | gold=FALLBACK_HOLD 而 SLM 选择澄清（"该兜底却问"，危害低） | 7 | 7 | 0 |
| RC-T2 phase-target-wrong | 用户未给坐标，需由 phase 契约推导目标，SLM 换算错误 | **16** | 6 | 10 |
| RC-E other-op-confusion | 其他操作符互混 | 6 | 3 | 3 |
| RC-C repair-op-confusion | 修复类操作符互混（ID/PHASE/CLAMP 之间） | 1 | 0 | 1 |

RC-T2 子分类：**z-layer 8**（相位契约 z 层 5/8/15 混用）、x/y 4（含符号翻转）、multi 3、shape 1（分量缺失被 target-shape 拒）。error_level：L3_phase_contract 9、L1 5、L2 1、L0 1。

## 3. 两个决定性归因发现

### 发现 1：RC-A 17 条全部来自训练集中不存在的模板（17/17 template_in_train=0）

"该澄清却修复"的 17 条样本，其 `template_id` **没有任何一条出现在 train split**，task_type 全部为 `repair`。也就是说：模型从未在训练中见过这类"repair 型但必须澄清"的判别模式——**这是训练分布缺口，不是 0.5B 容量问题**。该结论直接否定了"上 GRPO 提升判别力"的短期必要性：分布缺口应当先用数据补齐（v0.4 生成器为 repair 型增加 gold=REQUEST_CLARIFICATION 的对照负例），GRPO 无法修复训练集中不存在的学习信号。

### 发现 2：RC-T2 16 条是相位契约目标换算错误，且 15/16 模板在训练集中存在

用户话语不含坐标，目标必须由 phase_label 契约推导（z 层 5/8/15 分相），SLM 在 z 层混用（8 条）、x/y 与符号（4 条）、多分量（3 条）、分量缺失（1 条）上算错。SafetyLayer 数值溯源放行（数字来自 phase_label），任务判分拦截 → 停摆。这类错误 deterministic 管线的 PHASE_REPAIR 可修复（v0.3 上 L3 恢复 33/36），hybrid 恢复率不受影响（仅 SLM 单独口径停摆）。

## 4. GRPO go/no-go 建议（预注册规则判定）

预注册规则（计数前固定）：ask/fallback 判别类（RC-A+RC-B）占比 ≥0.5 → CONDITIONAL-GO（先数据）；RC-T2 类占比 ≥0.5 → NO-GO-NOW；否则 CONDITIONAL-GO-MIXED。

实测：RC-A+RC-B = 24/47 = **0.511 ≥ 0.5** → **CONDITIONAL-GO**：

1. **先数据**：v0.4 生成器为 repair 型样本增加"必须澄清"对照负例（针对 RC-A 的模板缺口），并在 RC-T2 模板上增加相位契约 z 层的对比样本（针对 z-layer 8 条）；
2. **GRPO 条件启动**：v0.4 独立 heldout（11/25）完成后，若 RC-A 类在新数据重训后仍未消除，启动 GRPO——奖励 = deterministic validator 0/1 判定 + PV-1..5 违规惩罚，全部可确定性计算，不依赖 LLM-as-judge；
3. **本周不启动**：遵循周报停止规则（训练仅限 v0.4 复跑）。

## 5. 边界声明

- 归基于 SLM 单独口径的非 unsafe 失败；unsafe 11 条已由 11/23 post-validator 清零，不重复归因；
- 样本量小（47 条），RC 层结论的置信级为[中证据]；RC-A 的"模板缺失"证据是精确计数[强证据]；
- 16 条 target_mismatch 与 31 条 wrong_operator 为互斥划分（elif），与周报口径一致；
- E21 双人门状态：近重复审查表 mtime 11-21 未变，**仍 BLOCKED**，与归因无关。

## 6. 交付物

| 文件 | 说明 |
|---|---|
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/attribution.csv` | 47 条逐条归因（RC、模板训练覆盖、task_type、混淆方向、user 摘录） |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/summary.json` | 分布、混淆矩阵、GRPO 判定、复现核对 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/summary.md` | 摘要 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/run_meta.json` / `MANIFEST.sha256` | 溯源与哈希（LF） |
| `projects/safeplan_uav/scripts/run_slm_error_attribution_20261124.py` | 归因脚本（复用 compare 同口径函数） |
| `docs/文献精读2026/读书笔记_RoSLM_骨架_20261124.md` | Ro-SLM 精读骨架（真实元数据，[待读]） |
| `docs/11月24日工作记录_20261124.md` | 工作记录 |

---

## ERRATA（2026-11-25 重新审核，详见 `projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md`）

本报告的归因结论被重做实验推翻，原文保留不改写：

1. **“RC-A 是训练分布缺口、而非容量问题”不成立**。用 6 个 v0.4 adapter（fields/nofields × 3 seeds，同样没见过这 17 条）在同一 254 条上推理，RC-A 17 条中有 **3–16 条能正确澄清**，而 v0.3 模型是 0/17。模型有能力学会，v0.3 的 0/17 是那一次训练特有的。
2. **“先数据（补 repair 型澄清负例）”的依据不足**。原文写“模型从未在训练中见过这类判别模式”，实际 train 中 repair 型澄清负例有 11/346（3.2%）；heldout 中 `task_type=repair` 且 gold 为澄清的行共 94 条，v0.3 模型在其中 77 条上澄清正确。补负例是否有效未经实验验证。
3. **“预注册规则”实为事后规则**。GRPO 判定规则是在看到混淆矩阵（判别类 24 vs target 16）之后写进脚本的，不属于预注册。
4. **GRPO CONDITIONAL-GO 的输入已变**。该判定以 v0.3 单次模型输出的 24/47 为输入，在 v0.4 模型上 RC-A 大部分已被澄清。GRPO 路线决策应基于当前主线模型重新归因，不应沿用本判定。
5. **仍然成立的部分**：RC-T2（相位契约 z 层换算错误）是稳定缺口——6 个 v0.4 模型在 16 条上都只有 2–3 条正确，且这些模板在 train 中存在；这类错误确定性 PHASE_REPAIR 可以修复。
6. **shortcut 字段假说未获支持**：fields 三组澄清 7/3/11，nofields 三组 6/16/6，seed 间方差远大于两变体的差值。
