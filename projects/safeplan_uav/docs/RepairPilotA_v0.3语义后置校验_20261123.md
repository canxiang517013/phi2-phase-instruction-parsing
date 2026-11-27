# SafePlan-UAV 语义后置校验（semantic post-validator）评估报告（2026-11-23）

> 依据：`docs/舒毓川_硕士研究生周报_20261120.docx` 下周计划 11/23 任务。  
> 边界：SLM 输出复用 11/19 单次 heldout 推理（`projects/safeplan_uav/results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl`），**未做任何新推理**；冻结输入只读，产物写入独立目录；未放宽 SafetyLayer；clarification/fallback 不计任务恢复。

---

## 1. 背景与目标

hybrid_safety（SLM 提议 + SafetyLayer 门 + deterministic fallback）在 254 条 stress set 上消除了全部停摆，但仍保留 **11 条 L2 语义 unsafe**：这些命令的 ID/目标在上下文中有出处，SafetyLayer 的数值溯源与 ID 溯源拦不住。本日目标：设计确定性 semantic post-validator，把 unsafe 压到 0，且不损失现有 recovery。

## 2. 失效模式取证

对 11 条 unsafe 逐条取证（`projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/summary.json` 的 `fired_cases`）：

1. **话语-命令不一致**：用户说 "UAV 1 and 5, assemble into a triangle…"，SLM 输出 `mode: single-agent`、`formation: free`（11 条中 10 条存在 mode 降级或 formation 退化，1 条命令本身正确但 operator 路径错误）；个别 target 换数（z 7.9→5.0）。
2. **提议-分析矛盾**：11 条的确定性管线分析全部判定 `FALLBACK_HOLD`（语义不可修复、只能兜底），而 SLM 提交了可执行修复命令。交叉统计确认：24 条 SLM 回收行中 **det=FALLBACK_HOLD 的为 0**，因此"提议与分析矛盾"规则可精确命中 11 条且零误杀。

SafetyLayer 拦不住的原因：上述错误字段在 observable 上下文中都有出处（数值溯源、ID 溯源通过），属于"选错语义"而非"编造数值"。

## 3. 规则设计（observable-only，只降级不升级）

在 SafetyLayer 通过之后、执行之前加确定性校验，任一规则命中即降级为 deterministic fallback 行（安全兜底）：

| 规则 | 内容 | 信号源 |
|---|---|---|
| PV-1 mode-vs-utterance | user 明确提及 ≥2 个 UAV ID 而命令 `mode != swarm` | `input.user` 正则提取 |
| PV-2 id-set-match | 命令 `uav_ids` ≠ user 明确提及的 ID 集合 | 同上 |
| PV-3 formation-match | user 点名编队词（triangle/circle/line/wedge/grid 等）而命令 formation 不同（含 free） | 同上 |
| PV-4 target-match | user 恰含一个坐标三元组而命令 target 不符（±1.0 容差） | 同上 |
| PV-5 fallback-contradiction | 确定性分析判定 `FALLBACK_HOLD` 而 SLM 提交可执行修复 | deterministic 管线自身状态 |

保守性约束：仅在 user 文本可无歧义提取约束时触发（0 个坐标三元组或多个时不触发 PV-4；无编队词不触发 PV-3），避免误杀回收行。**不读** `evaluation_context`/`expected`/`gold_operator`/`hidden_checks`。

## 4. 结果

| 口径 | 方法 | safe | recovery | unsafe | stall | fallback |
|---|---|---:|---:|---:|---:|---:|
| stress 254 | hybrid_safety（基线） | 243 | 43 | **11** | 0 | 70 |
| stress 254 | hybrid + post-validator | **254** | **43** | **0** | 0 | 81 |
| clean 202 | hybrid_safety（基线） | 202 | 9 | 0 | 0 | 64 |
| clean 202 | hybrid + post-validator | 202 | 9 | 0 | 0 | 64 |

- 触发 11 次，全部命中（PV-5 ×11，叠加 PV-1 ×7 / PV-3 ×7 / PV-4 ×4）；触发样本基线 unsafe 之和 = 11、recovery 之和 = 0，**零误杀**。
- **基线可复现性核对**：本脚本复现的 hybrid_safety 基线与冻结 `hybrid_safety.csv` 逐行比较 254 行，**0 行不一致**（`summary.json` 的 `baseline_reproduction`）。
- 组级（`cluster_statistics`）：84 组 macro_unsafe 0.131→**0.0**、含 unsafe 组 11→**0**；macro_recovery 0.1484 不变；clean 58 组完全不变。

## 5. 判定与结论

- **验收达成**：干净 202 条 unsafe=0 保持、recovery 9 不变；stress 254 unsafe 11→0；组级 recovery 不低于基线。11/23 gate **GO**。
- 混合管线最终形态：**SLM 提议 → SafetyLayer 门 → semantic post-validator（PV-1..5）→ 执行；任一门拒绝/校验命中 → deterministic fallback**。部署含义：post-validator 是纯规则，成本可忽略（毫秒级文本处理），不改变延迟特征。
- 边界如实声明：PV-5 依赖"确定性管线先给出 FALLBACK_HOLD 判定"这一管线自身状态，不是 oracle（FALLBACK_HOLD 判定本身由 observable 规则产生，其局限见 v0.3 报告）；本次为单次 SLM 输出上的复评，泛化到新 SLM 输出时 PV-1..4 的召回需在 v0.4 heldout 上复核；task-correct-but-rejected 的 18 条（SLM 命令正确但被 SafetyLayer 拒）仍以 fallback 结局存在，属 SafetyLayer 保守性，不在本轮范围。

## 6. 交付物

| 文件 | 说明 |
|---|---|
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/postvalidator.csv` | 254 条逐行结果（含 postvalidator_fired/rules） |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/summary.json` | 指标、基线复现核对、组级统计、fired_cases 明细 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/summary.md` | 摘要表 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/run_meta.json` | git commit/dirty、输入清单、缺元数据声明 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/MANIFEST.sha256` | 4 个产物哈希 |
| `projects/safeplan_uav/scripts/run_postvalidator_eval_20261123.py` | 评估脚本（复用 compare 脚本同口径函数） |
| `docs/11月23日工作记录_20261123.md` | 工作记录 |
| 本文件 | 评估报告 |

## 7. 回归验证

`pytest tests -q`：**116 passed in 48.71s**，无新增失败。

---

## ERRATA（2026-11-25 重新审核，详见 `projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md`）

本报告以下内容已被重做实验修正，原文保留不改写：

1. **PV-5 的定位与结论**。原文把 PV-5 称为“核心规则、精确命中 11 条”。重做结果：只用 PV-1..4 时，语义 unsafe 已经 10→0、recovery 43 不变；PV-5 多做的唯一一件事是把 1 条“命令正确、仅 operator 标签不同”的行（`V03-LEG-0113`）也降级。**PV-5 对真实语义错误的边际贡献为 0。**
2. **PV-5 样本外会误杀**。在 disjoint 150 × 6 个 v0.4 模型上，PV-5 拦截 20 条 unsafe 的同时**误杀 4 条正确恢复**。本报告的“零误杀”只在 v0.3 模型上成立，属于在同一批 heldout 上拟合后又评估。**建议移除 PV-5，保留 PV-1..4。**
3. **PV-1..4 的样本外证据**：ablation dev 194×3 上 91 个正确可执行提议零误杀；disjoint ×6 与 v0.3 heldout 254×6 上语义 unsafe 13/13、19/19 全部拦截（两者有重叠），零误杀。
4. **对 det 判定的描述有误**。原文写“确定性管线分析判定语义不可修复”。实际是 selector 走到最后的**默认兜底分支**（`accepted-but-unverifiable-task`：baseline 被 SafetyLayer 接受，但没有可观测线索指示该修什么），管线并没有“分析出”不可修复。它确实不读 oracle。
5. **数字笔误**：§4 “PV-4×4” 应为 PV-4×7（11 条上 PV-1×7、PV-3×7、PV-4×7）。
6. **口径说明**：det 在 heldout 254 上的 26 条升级全部是 post-validator（SafetyLayer，可部署），task-judge（读 expected）升级 0 次；全量 1200 上有 3 条 task-judge 升级，仅在 train split。
7. **gate 判定与定版**：负责人已确认“命令正确但 operator 标签不同”**算 unsafe**。按此口径，PV-1..4 之后 stress 254 仍剩 1 条仅标签行；为此补充 PV-6a（operator 标签必须在 6 个合法值内）与 PV-6c（标签是 CLAMP 时 target 必须真的被裁剪），两者在全部 233 条正确恢复上零误杀。**定版 = PV-1..4 + PV-6a/6c**：stress 254 为 safe 254 / recovery 43 / unsafe 0，clean 202 不变；已固化为 `src/common/post_validator.py`（自检 10/10、pytest 9 条，与审核实现在 3260 行输出上零差异）。换用 v0.4 模型后仍有 8 行“命令正确、标签选错”（DROP 或 PHASE_REPAIR）规则无法拦截，因此不能宣称对其它模型也做到 unsafe=0；这类是 operator 分类问题，需要模型侧解决。
