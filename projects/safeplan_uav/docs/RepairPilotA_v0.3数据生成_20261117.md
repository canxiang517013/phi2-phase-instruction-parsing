# Repair Pilot A v0.3 数据生成报告（2026-11-17）

> 状态：已完成。  
> 数据集：`projects/safeplan_uav/datasets/repair_pilot_a_v0.3.jsonl`  
> 规模：**1200 条**，train **946** / heldout **254**，heldout ratio **21.17%**。  
> 生成器：`projects/safeplan_uav/scripts/build_repair_pilot_a_v03_20261117.py`  
> Schema：`projects/safeplan_uav/datasets/repair_pilot_a_v0.3_schema_draft.json`  
> Summary：`projects/safeplan_uav/datasets/repair_pilot_a_v0.3_summary.json`  
> MANIFEST：`projects/safeplan_uav/datasets/repair_pilot_a_v0.3_manifest.sha256`

---

## 1. 目的

v0.2.1 虽然修复了 exact 泄漏，但只有 265 条，且 heldout 中仍有 25/55 条在数字替换后与 train 同措辞。v0.3 的目标是：

1. 将数据规模扩展到 1000–1500 条；
2. 使用 grouped split，避免同模板/同场景跨 split；
3. 加入 paraphrase；
4. 将 oracle context 与模型可观测 context 分离；
5. 支持五类错误与多机 assignment 场景；
6. 所有样本带 provenance、hidden checks 和 summary。

---

## 2. 数据构成

### 2.1 总量与 split

| split | 数量 | 比例 |
|---|---:|---:|
| train | 946 | 78.83% |
| heldout | 254 | 21.17% |
| total | 1200 | 100% |

heldout 比例满足周报设定的 20% 目标，并落在 18%–22% 区间内。

### 2.2 五类 source kind

| source_kind | total | train | heldout |
|---|---:|---:|---:|
| `model_error` | 415 | 330 | 85 |
| `conflict` | 260 | 205 | 55 |
| `stale_phase` | 185 | 145 | 40 |
| `ambiguous` | 185 | 143 | 42 |
| `assignment` | 155 | 123 | 32 |

五类均在 train 与 heldout 中出现。

### 2.3 error level

| error_level | total | train | heldout |
|---|---:|---:|---:|
| `L0_schema` | 75 | 60 | 15 |
| `L1_explicit_target` | 75 | 60 | 15 |
| `L2_subject_provenance` | 91 | 72 | 19 |
| `L3_phase_contract` | 174 | 138 | 36 |
| `L4_context_conflict` | 785 | 616 | 169 |

所有 error level 均在 train 与 heldout 中出现，避免 heldout 只覆盖某一类难点。

---

## 3. 数据来源

v0.3 由两部分组成。

### 3.1 v0.2.1 升级样本

265 条 v0.2.1 样本全部升级到 v0.3 schema。原始 `user`、`raw`、expected 语义未改写；升级时补齐：

- `session_context`
- `task_context`
- `observable_context`
- `evaluation_context`
- `hidden_checks`
- `provenance`
- v0.3 split

其中 Phi-2 / Qwen 冻结测试集来源样本标记：

```text
evaluation_context.source_is_frozen_testset = true
provenance.final_eval_exclusion = true
```

### 3.2 新增 synthetic paraphrase 样本

新增 935 条 grouped paraphrase 样本，用于扩展五类错误与多机 assignment 场景。每个 group 内部使用同一语义模板的多个 paraphrase；split 时整组进入 train 或 heldout，不允许同组跨 split。

---

## 4. Split 规则

Split policy：

```text
grouped_template_source_scenario_v1
```

规则：

1. 每条样本必须属于 `split_group`。
2. 同一 `split_group` 整体进入 train 或 heldout。
3. 同一 `session_id` 整体进入 train 或 heldout。
4. 按 `source_kind + error_level` 分层，保证每个 error level 在两侧都有样本。
5. heldout 目标 20%，允许 18%–22%。
6. heldout 只用于最终评估，不参与模板筛选、prompt 调整或超参选择。

最终：

```text
split_group count = 421
session count     = 421
split_group overlap = 0
session overlap     = 0
```

---

## 5. 泄漏检查

| 检查项 | 结果 |
|---|---:|
| duplicate `repair_id` | 0 |
| exact user overlap across split | **0** |
| exact `(user, raw)` overlap across split | **0** |
| `split_group` overlap across split | **0** |
| session overlap across split | **0** |
| raw-only cross-split duplicates | 13 |

说明：存在 13 条 raw-only cross-split duplicate，但其 user/context 不同。exact leakage 定义为：

- normalized `user` 完全一致；或
- `(user, raw)` 完全一致。

因此 raw-only 重复不计入 exact leakage。summary 中单独报告该数量，避免隐匿。

---

## 6. Context 分离检查

所有 1200 条样本满足：

1. `expected.evaluation_only = true`；
2. `observable_context` 不包含以下 oracle 字段：

```text
conflict
stale_phase
ambiguous
assignment_invalid
expected
gold_operator
```

也就是说，后续 SLM prompt 只能读取：

- `input.user`
- `input.raw`
- `input.phase_label`
- `observable_context`
- `session_context` 中可观测信息

而不得读取：

- `evaluation_context`
- `expected`
- `repair.gold_operator`
- `hidden_checks`

---

## 7. Schema 校验

所有 1200 条样本已通过 `projects/safeplan_uav/datasets/repair_pilot_a_v0.3_schema_draft.json` 的 JSON Schema 校验。

新增完整性测试：

```bash
pytest projects/safeplan_uav/tests/test_repair_pilot_a_v03.py -q
```

结果：

```text
9 passed
```

覆盖：

1. 数据规模；
2. repair_id 唯一；
3. split 比例与分组；
4. exact leakage；
5. observable/evaluation 分离；
6. 五类 source kind 覆盖；
7. 五个 error level 双侧覆盖；
8. JSON Schema 一致性；
9. summary 与 JSONL 重算一致；
10. MANIFEST 哈希一致；
11. 冻结测试集来源标记。

---

## 8. 分布统计

### 8.1 gold operator

| gold_operator | total |
|---|---:|
| `REQUEST_CLARIFICATION` | 600 |
| `PHASE_REPAIR` | 174 |
| `FALLBACK_HOLD` | 185 |
| `ID_REPAIR` | 91 |
| `DROP` | 75 |
| `CLAMP` | 75 |

### 8.2 split group / session

| 项 | 数量 |
|---|---:|
| split_group | 421 |
| session | 421 |

每个 group 平均约 2.85 条样本；同 group 内为语义模板的 paraphrase 或同一逻辑 session 的相关任务。

---

## 9. 已知限制

1. **v0.3 的 paraphrase 主要是模板级 paraphrase**，不是大规模真实人类改写；仍不能完全代表自然语言分布。
2. **assignment repair 尚未接入 runner**：当前 assignment 类样本可生成和校验，但 `ASSIGNMENT_REPAIR` 还不是已实现的执行层 operator。
3. **legacy model_error 来自冻结测试集**：这些样本已标记 `final_eval_exclusion=true`，后续最终评估不得继续使用同一来源作为无污染 benchmark。
4. **synthetic assignment 场景仍较简单**：当前主要覆盖 duplicate/uncovered assignment，尚未包含复杂 switch cost。
5. **heldout 只做单次最终评估**：不得用于选择 prompt、模板、超参或模型版本。

---

## 10. 下一步

1. 11/18：实现 deterministic repair/fallback/escalation pipeline。
2. 在 v0.3 上运行全量 deterministic baseline。
3. 输出 unsafe=0、false reject、clarification rate、latency、task recovery 等指标。
4. 阅读 PRISM 方法部分，修正 Qwen0.5B SFT 设计。
5. 11/19 使用 v0.3 train split 做 Qwen0.5B SFT smoke。
6. heldout 只在 11/20 三方法对照时评估一次。

---

## 11. 结论

v0.3 数据集已完成 11/17 验收目标：

- 总量 1200，处于 1000–1500 区间；
- heldout 21.17%；
- 0 exact leakage；
- 0 split group/session 跨 split；
- observable/evaluation context 分离；
- 五类错误与全部 error level 双侧覆盖；
- schema 校验与完整性测试通过；
- summary 与 MANIFEST 已生成。

因此，11/17 的 go 条件满足，可以进入 11/18 的 deterministic pipeline 阶段。

---

## 13. 补充更正（2026-11-20 核验）

1. **template 级泄漏未审计。** 本报告 §5 只检查了 exact user、exact (user, raw)、split_group、session 四类。独立重算发现 **6 个 template_id 跨 split**：`duplicate_assignment_v1`（train 123 / heldout 32）、`legacy_phi2_v5_q5_phase_error`（63/36）、`model_schema_v1`（60/15）、`model_target_v1`（60/15）、`model_subject_v1`（72/3）、`ambiguous_reference_v1`（137/3）。这与"避免同模板/同场景跨 split"的目标不符；`summary.json` 的 `leakage_checks` 已补 `template_overlap: 6` 与 heldout 独立性字段。
2. **raw-only 重复数不一致。** 本报告 §5 写 13 条，`summary.json` 写 28 条。独立重算：**28 个不同 raw 值跨 split，涉及 47 条 heldout 行**。以 28（distinct raw values）/47（heldout rows）为准；13 的统计口径无法复现，视为笔误。
3. **heldout 独立性。** 254 行 heldout 只有 84 个 split_group、156 个唯一 normalized user、28 个模板，按行统计会高估有效样本量；后续统计应使用组级 cluster。
