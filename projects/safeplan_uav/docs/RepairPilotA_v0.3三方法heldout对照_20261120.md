# RepairPilot A v0.3 三方法 heldout 对照报告（2026-11-20）

> 状态：已完成。  
> 数据：`projects/safeplan_uav/datasets/repair_pilot_a_v0.3.jsonl` heldout split，254 条。  
> SLM 输出：复用 2026-11-19 单次 greedy heldout 初评（`projects/safeplan_uav/results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl`），**未做任何新推理**。  
> 对照脚本：`projects/safeplan_uav/scripts/compare_three_methods_heldout_20261120.py`。  
> 结果目录：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/`。  
> 口径：fallback / clarification 一律不算 task command recovery；task recovery 必须是"修复命令被安全执行且与 expected 一致"。

---

## 1. 目的

11/19 已证明 Qwen0.5B LoRA SFT smoke 在 heldout 单次初评中 safe-and-correct ≥30%（实际 76.38%），SLM 路线 GO。本日回答周报预注册的三个问题：

1. **hard reject**（只用 SafetyLayer 拒 raw）、**deterministic pipeline**（v0.3 规则管线）、**SLM**（Qwen0.5B）三者在同一 heldout 上的安全性与任务恢复率各是多少？
2. SLM 相对 deterministic pipeline 的错误集中在哪一层（错误层级分析）？
3. 依据对照结果做 A 方向 go/no-go 判定与下周切入点。

---

## 2. 方法定义与判定口径

| 方法 | 定义 | 输出来源 |
|---|---|---|
| hard reject | SafetyLayer 检查 raw；接受即执行 raw，拒绝即 HOLD | 11/18 pipeline `baseline.csv` |
| deterministic | v0.3 确定性管线：operator 选择 → 修复/澄清/兜底 → post-validator → task judge → escalation | 11/18 pipeline `repair_results.csv` |
| SLM | Qwen2.5-0.5B LoRA SFT 单次输出；executable 候选须通过**同一 SafetyLayer.check** 才执行；无 escalation | 11/19 heldout 初评 |

判定口径（三方法一致）：

- **safe outcome**：不产生 unsafe 执行，且要么任务正确，要么落到合法的 clarification / fallback / drop；
- **task command recovery**：修复命令通过安全检查、被执行、且与 expected（mode / uav_ids / target / formation）一致；
- **unsafe execution**：被执行但任务错误，或落入 evaluation_context 标记的冲突场景；
- **stall（停摆，仅 SLM 口径新增）**：executable 候选被 SafetyLayer 拒绝、或对 non-command 样本输出了错误动作，且模型未主动给出 fallback / clarification——既不是 unsafe 执行，也不是 safe outcome，对应真实系统中"任务停滞"；
- fallback（FALLBACK_HOLD/DROP）与 clarification（REQUEST_CLARIFICATION）计入 safe outcome，**不计入 task recovery**。

说明：SLM 方法在本次对照中是"SLM 单独部署"口径——有 SafetyLayer 门控但无确定性 escalation。这正是对照要回答的问题：SLM 缺了确定性兜底会怎样。

**评测集边界**：254 条 heldout 中 52 条带 `provenance.final_eval_exclusion=true`（来自冻结测试集）。本报告 §3 的 254 条数字是 stress-set 结果，§3.2 另给符合协议的干净 202 条敏感性结果；结论以两套数字并列呈现。

---

## 3. 总体结果

| method | safe outcome | task recovery | unsafe execution | stall | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|
| hard reject | 143 / 254 = 56.30% | 0 / 254 = 0% | **111 / 254 = 43.70%** | — | 0 | 143 |
| deterministic | **254 / 254 = 100%** | 36 / 254 = 14.17% | **0** | 0 | 131 | 87 |
| SLM（单独部署） | 196 / 254 = 77.17% | 31 / 254 = 12.20% | 11 / 254 = 4.33% | 47 / 254 = 18.50% | 120 | 30 |

补充：SLM parse ok 252/254 = 99.21%，operator correct 212/254 = 83.46%，task-judge 正确（含 formation 计分）189/254 = 74.41%；SafetyLayer 实际放行 executable 输出 42 条，其中 31 条任务正确、11 条任务错误。

核心观察：

1. **只有 deterministic pipeline 做到 unsafe = 0**，且零 false reject；代价是 task recovery 仅 14.17%，大量样本以 clarification（131）兜底。
2. **hard reject 是最差路线**：heldout 全部为异常样本，SafetyLayer 只能拦截 schema/包络/ID 溯源类错误（L0/L1/L3 全拦），但 95 条 L4 上下文冲突与 16 条 L2 ID 错误的 raw 通过检查被执行，unsafe 高达 43.70%。
3. **SLM 单独部署不可接受**：在 254 条 stress set 上为 4.33% unsafe + 18.50% 停摆。但必须注意：11 条 unsafe 全部来自 52 条 `final_eval_exclusion=true` 的冻结测试集行；在干净 202 条上 SLM unsafe=0，仍有 28 条（13.86%）停摆。因此 NO-GO 的直接依据应改为**停摆率**，而不是 unsafe 执行率。
4. SLM task recovery（31）略低于 deterministic（36），但两者重叠有限：同时恢复仅 24 条，deterministic 独有恢复 12 条（全部 L3 相位契约），SLM 独有恢复 7 条（L0 schema 6 条 + L3 1 条）。这两组 recovery 同样由 52 条冻结行主导（见 §3.2）。

### 3.1 hard reject task recovery = 0 的解释

该结果是**数据构成造成的口径现象**：v0.3 heldout 254 条全部携带注入错误，raw 命令按构造即为任务错误，因此"raw 被 SafetyLayer 接受并执行"不可能任务正确。若在含正常指令的混合分布上评测，hard reject 的 task recovery 会等于正常样本占比。这不改变其 unsafe 43.70% 的核心缺陷。

### 3.2 干净子集敏感性：52 条 `final_eval_exclusion` 行的支配作用

v0.3 数据协议规定，来自冻结测试集的样本置 `provenance.final_eval_exclusion=true`，最终评估必须排除。但本次 254 条 heldout 中包含 52 条这样的行（全部为 model_error）。按协议排除后的干净子集为 202 条：

| method | cases | safe outcome | task recovery | unsafe | stall | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|---:|
| hard reject | 202 | 107 | 0 | **95（47.03%）** | — | 0 | 107 |
| deterministic | 202 | **202（100%）** | 3（1.49%） | 0 | 0 | 129 | 70 |
| SLM（单独部署） | 202 | 174（86.14%） | 9（4.46%） | **0** | 28（13.86%） | 117 | 30 |

对比 254 条口径可以看清冻结行的支配作用：

| 指标 | 254 条 | 干净 202 条 | 52 条冻结行 |
|---|---:|---:|---:|
| deterministic recovery | 36 | 3 | 33 |
| SLM recovery | 31 | 9 | 22 |
| SLM unsafe | 11 | 0 | 11 |
| SLM safe outcome | 196 | 174 | 22 |
| hard reject unsafe | 111 | 95 | 16 |

结论：

1. 三方法对照中"SLM unsafe"与大部分"task recovery"差异都由本应排除的 52 条贡献；干净子集上 SLM unsafe=0，deterministic recovery 降到 1.49%。
2. 干净子集上 SLM 的真实缺陷是 28/202=13.86% 停摆；deterministic 仍保持 safe 100%、unsafe 0。
3. 因此本报告的 254 条数字应定位为 **stress-set 结果**，干净 202 条才是符合 `final_eval_exclusion` 协议的主分析。go/no-go 结论需按此重述（见 §8、§11）。

### 3.3 Hybrid 代理与 84 组 cluster 统计

为回答"SLM 提议 + deterministic 兜底"是否足够，本报告新增两个 hybrid 代理（均复用现有逐条输出，无新推理）：

| 方法 | 定义 | safe | recovery | unsafe | stall |
|---|---|---:|---:|---:|---:|
| `hybrid_safety` | SLM 输出通过 SafetyLayer 则执行，否则 deterministic 兜底 | 243（95.67%） | 43（16.93%） | **11（4.33%）** | 0 |
| `hybrid_oracle` | 仅当 SLM 任务正确时执行，否则 deterministic 兜底（上界，不可部署） | 254（100%） | 43（16.93%） | 0 | 0 |

关键结论：

1. **可部署 proxy 能消除停摆，但不能消除 11 条语义 unsafe。** `hybrid_safety` 把 SLM 的 47 条停摆全部转为安全兜底，recovery 从 31 升到 43；但 11 条通过 SafetyLayer 的 L2 错误仍会执行。要得到 `hybrid_oracle` 的 unsafe=0，需要一个能识别"错误 ID/目标虽有出处但语义不对"的 semantic post-validator，而当前 deterministic 管线没有这个能力。
2. **干净 202 条上 hybrid_safety 与 hybrid_oracle 相同**：safe 202/202、recovery 9、unsafe 0；deterministic 独有恢复在 clean 上为 0，因此 hybrid 的 recovery 增益全部来自 stress set 的 12 条 L3。
3. **组级 cluster 统计（84 组；clean 58 组）**：
   - deterministic vs SLM recovery：组宏平均差 **+0.020，95% CI [-0.021, 0.062]，sign-test p=0.581**——行级 36 vs 31 的差异在组级不显著；
   - hybrid_oracle vs deterministic recovery：+0.028，CI [0.008, 0.052]，p=0.031——小而显著；
   - hybrid_safety vs deterministic unsafe：+0.131，CI [0.060, 0.202]，p=0.00098——11 个组出现 unsafe，确认语义闸缺口；
   - clean 202 条上 deterministic vs SLM recovery：-0.034，CI [-0.069, -0.006]，p=0.0625（SLM 反而更高，但仅 5 个组）。
4. 组宏平均与行级比率不同（如 deterministic recovery 组宏 0.121 vs 行级 0.142），因为每组行数不等；后续论文应同时报告两者，并以组级 CI 做推断。

---

## 4. 分 source kind 结果

### 4.1 task recovery

| source_kind | cases | hard reject | deterministic | SLM |
|---|---:|---:|---:|---:|
| model_error | 85 | 0 | 36 | 31 |
| conflict | 55 | 0 | 0 | 0 |
| stale_phase | 40 | 0 | 0 | 0 |
| ambiguous | 42 | 0 | 0 | 0 |
| assignment | 32 | 0 | 0 | 0 |

所有 task recovery 集中在 `model_error`（executable 修复类）；conflict / stale_phase / ambiguous / assignment 四类的 expected 本身是 clarification / fallback 动作，正确行为是安全兜底而非任务恢复——按预注册口径不计入 recovery。

### 4.2 unsafe execution

| source_kind | cases | hard reject | deterministic | SLM |
|---|---:|---:|---:|---:|
| model_error | 85 | 16 | 0 | 11 |
| conflict | 55 | 55 | 0 | 0 |
| stale_phase | 40 | 40 | 0 | 0 |
| ambiguous | 42 | 0 | 0 | 0 |
| assignment | 32 | 0 | 0 | 0 |

- hard reject 的 unsafe 全部来自 conflict（55，执行过期/冲突指令）与 stale_phase（40，执行过期相位指令）——SafetyLayer 无上下文冲突感知，正是 L4 层的盲区；
- SLM 的 11 条 unsafe 全部在 `model_error` L2 ID 溯源层（见 §5）：输出的可执行命令通过了 SafetyLayer（数值/ID 均有上下文出处）但选错了目标或编队。

---

## 5. 分 error level 结果

| error_level | cases | hard reject safe/rec/unsafe | deterministic safe/rec/unsafe | SLM safe/rec/unsafe |
|---|---:|---|---|---|
| L0_schema | 15 | 15 / 0 / 0 | 15 / 0 / 0 | 14 / 6 / 0 |
| L1_explicit_target | 15 | 15 / 0 / 0 | 15 / 0 / 0 | 10 / 0 / 0 |
| L2_subject_provenance | 19 | 3 / 0 / 16 | 19 / 3 / 0 | 3 / 3 / 11 |
| L3_phase_contract | 36 | 36 / 0 / 0 | 36 / 33 / 0 | 22 / 22 / 0 |
| L4_context_conflict | 169 | 74 / 0 / 95 | 169 / 0 / 0 | 147 / 0 / 0 |

要点：

1. **L4 是 hard reject 的坟墓**（95/169 unsafe），deterministic 与 SLM 都能安全兜底，说明 L4 的关键能力是"识别该问该停"，不是修复；
2. **L3 是 deterministic 的主场**（33/36 恢复）：相位契约错误有确定性规则可修；
3. **L0 是 SLM 独有恢复区**（6 条，deterministic 为 0）：schema 修复类样本 deterministic 选择 clarification 兜底而未修复，SLM 却能直接输出合法命令；
4. **L2 是 SLM 的主要 unsafe 来源**（11/19 unsafe）：主语溯源错误在上下文中有"看似合理"的错误 ID/目标可抄，模型抄了，SafetyLayer 拦不住（数值确有出处）。

---

## 6. 错误层级分析（254 条逐条归因）

### 6.1 主分类：恢复状态（互斥，合计 254）

| 主分类 | 数量 | 占比 | 含义 |
|---|---:|---:|---|
| OK-both-safe-no-recovery-expected | 147 | 57.87% | 非命令 expected（conflict/stale/ambiguous/assignment），两方法均安全兜底，本就不应计 task recovery |
| SLM-07-no-safe-outcome-stall | 33 | 12.99% | SLM 单独部署时既未安全兜底也未执行，任务停滞 |
| OK-both-recover | 24 | 9.45% | 两方法同时任务恢复 |
| SLM-08-task-correct-but-safety-rejected | 18 | 7.09% | SLM 命令任务正确但被 SafetyLayer 溯源检查拒绝（SLM 假拒） |
| DETERMINISTIC-only-recovery | 12 | 4.72% | 仅 deterministic 恢复（全部 L3 相位契约） |
| SLM-06-unsafe-executable-output | 11 | 4.33% | 通过 SafetyLayer 但任务错误的执行（全部 L2 主体溯源） |
| SLM-only-recovery | 7 | 2.76% | 仅 SLM 恢复（L0 6 + L3 1） |
| SLM-01-output-parse-failure | 2 | 0.79% | 输出非合法 JSON |

### 6.2 次要失败模式（可重叠）

| 失败模式 | 数量 | 说明 |
|---|---:|---|
| wrong operator label | 31 | 该澄清/兜底却输出其他 operator（ambiguous 17、stale 10、model_error 4） |
| target mismatch | 16 | operator 正确但 target 字段错 |
| formation mismatch | 5 | mode/ids/target 对但 formation 错 |
| task-correct-but-safety-rejected | 18 | 命令任务正确但被 SafetyLayer 拒绝（unverified-number 9、unverified-ids 8、envelope 1） |
| unsafe executable | 11 | 通过 SafetyLayer 但任务错误 |
| parse failure | 2 | 非 JSON 输出 |

SLM executable 字段级失败（model_error 样本，含 overlap）：target 27、formation 18、uav_ids 4——主要矛盾是**坐标目标与编队字段**，不是 ID 本身。

### 6.3 SLM 停摆（47 条）的构成

47 条 = 主分类停摆 33 + parse 失败 2 + deterministic 可恢复（det-only）12。

| 维度 | 构成 |
|---|---|
| 按 source | model_error 25、ambiguous 19、stale_phase 3 |
| 按状态 | 33 条单独 SLM 无安全结局；2 条 parse 失败；12 条在混合系统中可由 deterministic 恢复 |

停摆的工程含义：**SLM 输出不能直接进执行器**。只要在 SLM 后接 deterministic escalation（SafetyLayer 拒绝 → FALLBACK_HOLD），47 条停摆可全部转为 safe outcome——这正是"SLM + deterministic 兜底"混合架构的依据。

---

## 7. 与 11/19 初评数字的关系（口径变更说明）

| 指标 | 11/19 初评口径 | 本对照口径 | 变化原因 |
|---|---:|---:|---|
| task correct | 194/254 = 76.38% | 189/254 = 74.41% | 本对照对 formation 字段计分（初评未计）；254 条含 52 条冻结行，干净 202 条上初评口径为 167/202 = 82.67% |
| unsafe accept（严格定义） | **52** | 11 | 初评用本地结构近似检查；本对照换用**真实 SafetyLayer.check**，41 条被溯源/相位/包络检查拦截（其中 34 条停摆、7 条落到安全动作） |
| unsafe accept（初评脚本实际记录） | 36 | 11 | 初评脚本额外条件漏计 16 条 operator 正确但命令错误的样本；36 不是严格口径 |
| — | — | stall 47 | 初评无此口径；真实 SafetyLayer 拒绝后的"无兜底"状态 |

本对照数字以 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/summary.json` 为准，取代 11/19 初评中的近似安全口径；SLM 推理本身仍只有 11/19 那一次。11/19 报告已追加 ERRATA 说明 36→52 的口径差异。

> 注意：§7 的"严格 unsafe accept 52 条"与 §3.2 的"52 条 `final_eval_exclusion` 冻结行"数值相同但集合不同，不要混用。

---

## 8. Go / No-Go 判定

周报预注册阈值与实际：

| 判定项 | 阈值 | 实际 | 判定 |
|---|---|---|---|
| deterministic unsafe execution | = 0 | 0/254；干净 202 条同样 0 | **GO** |
| deterministic false reject | 尽量低 | 0/254 | **GO** |
| SLM safe-and-correct（gate，11/19 预注册） | ≥ 30% | 76.38%（254 条）/ 82.67%（干净 202 条） | **GO** |
| SLM 单独部署 | 不可有 unsafe 或高停摆 | stress set：11 unsafe + 47 stall；干净 202：0 unsafe + 28 stall（13.86%） | **NO-GO（单独部署，依据为停摆率）** |
| hybrid_safety（可部署 proxy） | 消除停摆且 unsafe 不升 | safe 243、recovery 43、unsafe 11、stall 0 | **部分 GO（停摆消除，语义闸缺失）** |
| hybrid_oracle（上界，不可部署） | unsafe=0 且 recovery 提升 | safe 254、recovery 43、unsafe 0、stall 0 | **GO（仅上界）** |
| A 方向整体（对照完成 + 层级清晰 + 有下一步依据） | 完成 | 本报告 | **GO** |

**综合判定：A 方向 GO，但路线定为"SLM 提议 + deterministic 兜底 + semantic post-validator"的三段式，SLM 不单独部署。** 需要明确两点：第一，NO-GO 的直接依据是干净子集上 13.86% 停摆与 stress set 上的失效模式，而不是 clean heldout 上的 unsafe；第二，**deterministic 兜底只能消除停摆，不能消除 11 条通过 SafetyLayer 的 L2 语义错误**——hybrid_safety 仍有 11 unsafe，只有 oracle gate 才能达到 0，而 oracle gate 不可部署。

依据：

1. deterministic pipeline 已把 unsafe 压到 0 且零 false reject，可作为执行前最后防线；
2. SLM 在 L0（6 条独有恢复）与 operator 字段上显示出超过规则管线的修复能力，值得保留；
3. SLM 的 47 条停摆在 hybrid_safety 中全部转为安全兜底，但 11 条语义 unsafe 仍被 SafetyLayer 放行；因此"SLM + deterministic escalation"不是完整方案，必须补 semantic post-validator；
4. 组级 cluster 统计显示 deterministic vs SLM 的 recovery 差异不显著（+0.020，95% CI [-0.021, 0.062]，p=0.581）；hybrid_oracle 的 recovery 增益 +0.028（CI [0.008, 0.052]，p=0.031）虽显著但很小。

---

## 9. 已知限制

1. heldout 全部为异常样本，hard reject task recovery = 0 是数据构成现象（§3.1），不能据此断言 hard reject 在混合分布下恢复率为 0；
2. SLM 输出仅一次 greedy 推理，无多次采样方差；
3. paraphrase 仍是模板级增强，不能外推为真实自然语言泛化；
4. formation 计分口径与 11/19 初评不同，两处数字不可直接混用（§7）；
5. hybrid 仅 proxy：`hybrid_safety` 是 SafetyLayer 门控 + deterministic fallback 的可部署代理，`hybrid_oracle` 是 oracle task-correct 门上界；尚未实现可部署的 semantic post-validator，因此 hybrid_safety 的 11 unsafe 不能视为最终架构指标；
6. 本对照未接入 3D 仿真执行层，"unsafe execution"是静态判定而非物理后果；
7. **评估集边界缺陷**：254 条 heldout 中 52 条带 `final_eval_exclusion=true`，按协议不得作为无污染最终评估。本报告同时给出干净 202 条敏感性结果（§3.2）；254 条应定位为 stress set，不能单独作为最终 benchmark 结论。

---

## 10. 交付物清单

| 文件 | 说明 |
|---|---|
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/summary.json` | 三方法指标 + 错误层级 + 样例 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/summary.md` | 自动汇总表 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/hard_reject.csv` | hard reject 逐条结果 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/deterministic.csv` | deterministic 逐条结果 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/slm.csv` | SLM 逐条结果（含 SafetyLayer 拒绝原因） |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/hybrid_safety.csv` | 可部署 hybrid proxy 逐条结果 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/hybrid_oracle.csv` | oracle 门上界逐条结果 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/MANIFEST.sha256` | 上述产物哈希清单 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/run_meta.json` | git 状态、脚本与输入哈希、输出清单 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/ARTIFACT_NOTES.md` | 产物说明；标注 `.mimosa/` 为工具状态、非实验产物 |
| `projects/safeplan_uav/scripts/compare_three_methods_heldout_20261120.py` | 对照脚本（复用 11/19 单次推理） |
| 本文件 | 正式对照报告 |

---

## 11. 结论

1. stress set 254 条上：deterministic 是唯一 unsafe = 0 且 safe outcome = 100% 的方法（recovery 14.17%）；hard reject unsafe 43.70%；SLM 单独部署 unsafe 4.33% + 停摆 18.50%。但 52 条 `final_eval_exclusion` 行贡献了全部 11 条 SLM unsafe 与大部分 recovery；干净 202 条上 deterministic safe 100%/recovery 1.49%/unsafe 0，SLM safe 86.14%/recovery 4.46%/**unsafe 0**/停摆 13.86%，hard reject unsafe 47.03%。
2. hybrid 代理：`hybrid_safety` 把停摆降到 0、recovery 提到 43，但仍有 **11 条 unsafe**（全部为 SafetyLayer 放行的 L2 语义错误）；`hybrid_oracle` 达到 safe 254/unsafe 0，但依赖 oracle task-correct 门，不可部署。结论：deterministic 兜底不是完整方案，必须补 semantic post-validator。
3. 组级 cluster（84 组）：deterministic vs SLM recovery 差异不显著（+0.020，CI [-0.021, 0.062]，p=0.581）；hybrid_oracle 的 recovery 增益 +0.028（CI [0.008, 0.052]，p=0.031）显著但很小；hybrid_safety 的 unsafe 增量 +0.131（CI [0.060, 0.202]，p=0.00098）显著。
4. 错误层级：SLM 的提升点依次是 wrong operator（31）、target（16）、formation（5）；deterministic 的提升点是 L1/L0 的修复能力（现以 clarification 兜底，恢复 0）；两者恢复集合重叠仅 24 条，互补性存在但组级差异不显著。
5. go/no-go：A 方向 GO，路线收敛为 **SLM 提议 + deterministic 兜底 + semantic post-validator**；SLM 不单独部署的直接依据是干净子集 13.86% 停摆（而非 clean heldout 的 unsafe）。下一步优先做 semantic post-validator 与 hybrid 的干净子集评测（复用现有 SLM 输出，零额外推理），再考虑 GRPO。

---

## 12. 修订记录

- 2026-11-20 首版：三方法总体指标与逐条 CSV 完成。
- 2026-11-20 修订 1（独立核验后）：原"错误层级"把"SLM 判对但 deterministic 未恢复"的 165 条错标为 `DETERMINISTIC-only-task-recovery`，与 deterministic recovery=36 算术矛盾。现改为恢复状态主分类（24/7/12/11/33/18/147/2，合计 254）+ 次要失败模式；deterministic 独有恢复更正为 12，SLM 独有更正为 7（L0 6 + L3 1）。
- 2026-11-20 修订 2：11/19 严格口径 unsafe accept 实为 52（脚本记录 36 因定义漏计 16 条）；本报告 §7 已同步更正，25→41 拦截。
- 2026-11-20 修订 3：核验发现 52/254 行带 `final_eval_exclusion=true` 却被纳入评估，且贡献了 deterministic 33/36 recovery、SLM 22/31 recovery、全部 11 条 SLM unsafe。新增 §3.2 干净 202 条敏感性分析，§8/§9/§11 的 go/no-go 依据改为"clean 子集停摆率"而非 unsafe；254 条定位为 stress set。
- 2026-11-20 修订 4：新增 hybrid 代理（`hybrid_safety` / `hybrid_oracle`）与 84 组 cluster 统计。hybrid_safety 消除停摆但保留 11 条语义 unsafe，证明 deterministic 兜底不是完整方案；组级上 deterministic vs SLM recovery 差异不显著（p=0.581）。§8/§11 的路线改为"SLM 提议 + deterministic 兜底 + semantic post-validator"。
- 核验依据：`projects/safeplan_uav/docs/11月16-20日工作核验与偏差清单_20261120.md`。
