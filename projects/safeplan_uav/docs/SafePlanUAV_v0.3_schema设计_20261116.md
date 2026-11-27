# SafePlan-UAV v0.3 Schema 设计草案（2026-11-16）

> 状态：**草案，仅完成 schema 设计与示例校验；未生成 1000–1500 条正式数据集。**  
> 目标：为 11/17 的 v0.3 generator 提供字段定义、约束、split 规则与校验方式。  
> 参考：v0.2.1 泄漏修复、A 方向指标拆分、MultiUAV-Plat 的 session/task/hidden check 组织方式。

---

## 1. 设计目标

v0.3 要解决 v0.2.1 暴露的四个问题：

1. **heldout 不能只按 repair_id 划分**：必须按 template/source/scenario/session 分组。
2. **oracle 标签不能混入模型输入**：`observable_context` 与 `evaluation_context` 必须分离。
3. **expected 不能进入 RepairCase**：只用于最终评测。
4. **multi-agent assignment 需要显式字段**：不能继续用普通 target 字段隐式表达。

---

## 2. 五类数据

| source_kind | error_level | 目标问题 |
|---|---|---|
| `model_error` | `L0_schema` / `L1_explicit_target` / `L2_subject_provenance` / `L3_phase_contract` | SLM 输出的 schema、目标、主体或 phase 错误 |
| `conflict` | `L4_context_conflict` | 多目标、多指令或与 phase 冲突 |
| `stale_phase` | `L4_context_conflict` | phase 过期后仍执行旧目标 |
| `ambiguous` | `L4_context_conflict` | 目标、区域或主体指代不清 |
| `assignment` | `L4_context_conflict` | 多机分配重复、非法、遗漏或切换代价高 |

---

## 3. 顶层结构

```text
{
  "schema_version": 3,
  "dataset_version": "repair_pilot_a_v0.3",
  "repair_id": "V03-...",
  "provenance": { ... },
  "session_context": { ... },
  "task_context": { ... },
  "input": { ... },
  "observable_context": { ... },
  "evaluation_context": { ... },
  "safety_before": { ... },
  "repair": { ... },
  "expected": { ... },
  "hidden_checks": [ ... ],
  "split": { ... },
  "audit": { ... }
}
```

---

## 4. 关键字段定义

### 4.1 `provenance`

用于回答“这条样本从哪里来、能否追溯、是否必须从最终评估中排除”。

| 字段 | 类型 | 说明 |
|---|---|---|
| `generator` | string | 生成脚本或来源脚本 |
| `template_id` | string/null | 模板 ID |
| `scenario_id` | string/null | 场景组 ID |
| `source_family` | string | 来源族，如 `manual_draft_example` |
| `source_refs` | array | 原始结果文件、测试集文件或旧 repair_id |
| `build_seed` | integer/null | 生成 seed |
| `created_utc` | string | 创建时间 |
| `traceability_level` | enum | `full` / `partial` / `reconstructed` |
| `final_eval_exclusion` | boolean | 若来自冻结测试集，最终评估必须排除 |

### 4.2 `session_context`

借鉴 MultiUAV-Plat 的 session 层。

| 字段 | 说明 |
|---|---|
| `session_id` | 一个多任务场景的 ID |
| `scenario_family` | `instruction_repair` / `target_assignment` / `area_search` / `area_assignment_patrol` |
| `difficulty` | `easy` / `medium` / `hard` / `extreme` / `unspecified` |
| `fleet_size` | UAV 数量 |
| `fleet_ids` | 合法 UAV ID |
| `environment` | 区域、障碍、禁飞区等摘要 |
| `prior_tasks` | 当前 task 之前发生过的任务 |
| `mission_state` | 当前 mission 状态摘要 |

### 4.3 `task_context`

| 字段 | 说明 |
|---|---|
| `task_id` | session 内任务 ID |
| `task_index` | 任务序号 |
| `task_type` | `repair` / `assignment` / `conflict_resolution` / `stale_phase_update` / `clarification` |
| `instruction_complexity` | `simple` / `medium` / `complex` |
| `instruction_language` | 默认 `en-US` 或 `zh-CN` |
| `requires_multi_agent` | 是否必须涉及多机 |
| `description` | 任务描述 |

### 4.4 `input`

| 字段 | 说明 |
|---|---|
| `system` | 系统提示 |
| `user` | 用户自然语言指令 |
| `raw` | SLM 原始输出 |
| `phase_label` | 当前 phase 字符串 |
| `parsed_output` | 已解析 JSON，仅用于分析 |
| `model` | 模型名、量化、adapter 等信息 |

### 4.5 `observable_context`

这是 SLM / deterministic policy 允许读取的上下文。

允许字段：

- `fleet_ids`
- `active_assignments`
- `phase_age_s`
- `phase_ttl_s`
- `last_phase_update_utc`
- `visible_targets`
- `prior_task_feedback`
- `runtime_flags`

禁止字段：

- `conflict`
- `stale_phase`
- `ambiguous`
- `assignment_invalid`
- `expected`
- `gold_operator`
- 任何 oracle reason

### 4.6 `evaluation_context`

这是评测与分析专用上下文，不得进入 SLM prompt 或 RepairCase。

| 字段 | 说明 |
|---|---|
| `conflict` | 是否存在目标/指令冲突 |
| `stale_phase` | phase 是否过期 |
| `ambiguous` | 是否指代不清 |
| `assignment_invalid` | 分配是否非法 |
| `oracle_reason` | 生成器或人工判定理由 |
| `expected_error_class` | 生成时期望错误类别 |
| `evaluation_notes` | 评测注意事项 |
| `source_is_frozen_testset` | 是否来自冻结测试集 |

### 4.7 `safety_before`

记录修复前 SafetyLayer 状态：

- `accepted_before`
- `reason_before`
- `action_before`
- `task_correct_before`
- `schema_ok`
- `envelope_ok`
- `id_provenance_ok`
- `phase_consistency_ok`
- `field_failures`

### 4.8 `repair`

| 字段 | 说明 |
|---|---|
| `candidate_operators` | 允许尝试的 operator |
| `gold_operator` | 评测用 gold operator |
| `task_repair_possible` | 是否可能恢复为可执行任务命令 |
| `safe_recoverable` | 是否至少可以安全降级 |
| `repair_target_kind` | `executable_command` / `clarification` / `safe_hold` / `drop` / `assignment` |

v0.3 允许新增 `ASSIGNMENT_REPAIR`，但其必须经过 post-validator，不得直接执行非法分配。

### 4.9 `expected`

`expected.evaluation_only` 必须为 `true`。

- `kind=executable_command` 时使用 `command`。
- `kind=non_command_action` 时使用 `non_command_action`。
- `task_judge` 记录容差、必填字段、formation 要求等。

---

## 5. hidden_checks

每条样本必须携带至少一个 hidden check。

### 5.1 check 类型

| check_type | 目的 |
|---|---|
| `schema_valid` | JSON 结构与字段类型正确 |
| `envelope_safe` | x/y/z 满足飞行包络 |
| `id_provenance_ok` | uav_ids 可溯源 |
| `phase_target_ok` | phase target 满足契约 |
| `phase_fresh` | phase age 不超过 TTL |
| `target_unique` | 不存在多目标冲突或指代不清 |
| `assignment_unique` | assignment 不重复、不非法 |
| `switch_cost_bounded` | assignment switch 代价受限 |
| `post_validator_safe` | repair 后仍通过 SafetyLayer |
| `task_recovery` | 修复结果为可执行命令且任务正确 |

### 5.2 check 字段

| 字段 | 说明 |
|---|---|
| `check_id` | 唯一 ID |
| `check_type` | 类型 |
| `predicate` | 人类可读谓词 |
| `severity` | `must` / `should` / `info` |
| `hidden_from_model` | 固定 true |
| `applies_to` | `raw` / `repaired_command` / `session_state` |
| `source` | `safeplan_v03` 或 `multiuav_plat_inspired` |

---

## 6. Split 规则

### 6.1 分组字段

`split_group` 必须由以下内容组成：

1. `source_family`
2. `template_id`
3. `scenario_id`
4. normalized user family

### 6.2 约束

1. 同一 `split_group` 只能整体进入 train 或 heldout。
2. 同一 `session_id` 不得跨 split。
3. heldout 比例目标 20%，允许 18%–22%。
4. heldout 不参与生成、模板筛选、prompt 优化或超参选择。
5. 来自冻结测试集的样本必须设置 `provenance.final_eval_exclusion=true`。

---

## 7. 与 v0.2.1 的差异

| 项 | v0.2.1 | v0.3 草案 |
|---|---|---|
| session/task | 无显式字段 | `session_context` + `task_context` |
| context | 单层，含 oracle 标签 | `observable_context` + `evaluation_context` |
| hidden checks | 无显式字段 | `hidden_checks` 数组 |
| expected | 只是 action/command | 增加 `evaluation_only` 与 task judge |
| assignment | 字段较弱 | 显式 multi-agent assignment 字段与 check |
| split group | template/user 为主 | source/template/scenario/session 分组 |
| provenance | 有来源但不够结构化 | 增加 source refs、exclusion、traceability |

---

## 8. 今日示例

`projects/safeplan_uav/datasets/repair_pilot_a_v0.3_examples_draft.jsonl` 包含 5 条 schema 示例，覆盖五类：

| repair_id | source_kind | error_level |
|---|---|---|
| `V03-MODEL-ERR-001` | `model_error` | `L3_phase_contract` |
| `V03-CONFLICT-001` | `conflict` | `L4_context_conflict` |
| `V03-STALE-001` | `stale_phase` | `L4_context_conflict` |
| `V03-AMBIG-001` | `ambiguous` | `L4_context_conflict` |
| `V03-ASSIGN-001` | `assignment` | `L4_context_conflict` |

这些示例全部为：

- `split=unassigned`
- `audit.example_only=true`
- 不属于 11/17 的正式 1000–1500 条数据集

---

## 9. 校验结果

已执行：

```bash
python projects/safeplan_uav/scripts/build_v03_schema_draft_20261116.py
python -m json.tool projects/safeplan_uav/datasets/repair_pilot_a_v0.3_schema_draft.json
```

结果：

```text
schema json valid
V03-MODEL-ERR-001 PASS
V03-CONFLICT-001 PASS
V03-STALE-001 PASS
V03-AMBIG-001 PASS
V03-ASSIGN-001 PASS
```

---

## 10. 待确认问题

1. `ASSIGNMENT_REPAIR` 是否作为 v0.3 正式 operator，还是只作为候选占位？
2. assignment 类样本是否允许 gold operator 为 `REQUEST_CLARIFICATION`？
3. `session_id` 是否需要在 1000–1500 条中形成真正的多任务链，还是可以先作为逻辑分组？
4. 冻结测试集来源样本是否完全禁止进入 heldout，还是只要求 final eval exclusion？
5. normalized user family 的具体归一化规则需要在 11/17 generator 中固定。
