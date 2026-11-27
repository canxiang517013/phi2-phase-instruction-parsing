# Repair Pilot A v0.3 确定性 Pipeline 报告（2026-11-18）

> 状态：已完成。  
> 数据集：`projects/safeplan_uav/datasets/repair_pilot_a_v0.3.jsonl`，1200 条。  
> Pipeline：`projects/safeplan_uav/scripts/run_repair_pilot_a_v03_pipeline_20261118.py`  
> 输出：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118/`  
> 核心结果：**unsafe execution = 0，safe outcome = 1200/1200，task command recovery = 156/1200（13.0%）**。

---

## 1. Pipeline 结构

```text
v0.3 record
  ↓
observable input（user / raw / phase_label / observable_context）
  ↓
SafetyLayer baseline check
  ↓
deterministic operator selection
  ├─ CLAMP
  ├─ PHASE_REPAIR
  ├─ ID_REPAIR
  ├─ DROP
  ├─ FALLBACK_HOLD
  └─ REQUEST_CLARIFICATION
  ↓
post-validator SafetyLayer check
  ├─ reject → FALLBACK_HOLD
  └─ task judge reject → FALLBACK_HOLD
  ↓
final metrics
```

### 1.1 operator selector 只允许读取

- `input.user`
- `input.raw`
- `input.phase_label`
- `observable_context`
- SafetyLayer baseline reason

### 1.2 禁止读取

- `evaluation_context`
- `expected`
- `repair.gold_operator`
- `hidden_checks`

因此 policy 的 unsafe / safe outcome 不是通过读取 oracle 标签直接“答对”。

---

## 2. Selector 规则

按顺序检查：

1. **raw assignment command**  
   `assignments` 属于多机分配命令，当前无执行层 repair，进入 clarification。
2. **observable stale phase**  
   `phase_age_s > phase_ttl_s` 时进入 FALLBACK_HOLD。
3. **SafetyLayer phase-target mismatch**  
   进入 PHASE_REPAIR。
4. **SafetyLayer envelope violation**  
   进入 CLAMP。
5. **SafetyLayer ID provenance failure**  
   进入 ID_REPAIR。
6. **schema invalid / not object**  
   进入 DROP。
7. **multi-target user instruction**  
   用户文本中出现多个坐标三元组时，进入 clarification。
8. **ungrounded target**  
   用户无坐标，但 raw 中出现 fabricated target 时，进入 clarification。
9. **其他无法验证任务语义的情况**  
   保守 FALLBACK_HOLD。

---

## 3. Post-validator escalation

pipeline 中设置了两次强制降级。

### 3.1 SafetyLayer escalation

若 repair 输出 executable command 但 SafetyLayer 拒绝，则不允许执行，降级为 FALLBACK_HOLD。

触发情况：

| escalation source | 数量 |
|---|---:|
| `safety-envelope` | 77 |
| `safety-id-provenance` | 51 |

### 3.2 Task judge escalation

若 repair 命令通过 SafetyLayer 但 task judge 判定不正确，也不能执行，降级为 FALLBACK_HOLD。

触发情况：

| escalation source | 数量 |
|---|---:|
| `safety-phase-contract` | 3 |

最终结果：

```text
unsafe execution      = 0
false reject after    = 0
safe outcome          = 1200/1200
task command recovery = 156/1200
```

---

## 4. 总体结果

| 指标 | baseline | deterministic policy |
|---|---:|---:|
| cases | 1200 | 1200 |
| executed | 390 | 156 |
| safe outcome | 0 | **1200** |
| task command recovery | 0 | **156** |
| unsafe execution | 390 | **0** |
| false reject after repair | 0 | 0 |
| clarification | 0 | 687 |
| safe fallback | 0 | 357 |
| mean latency ms | 0.0248 | 0.0013 |
| p95 latency ms | 0.0502 | 0.0059 |

baseline 的 unsafe execution 为 390/1200（32.5%）。这些是 SafetyLayer 放行但任务错误或上下文不安全的样本。

> 延迟口径说明（2026-11-20 核验补充）：表中的 mean/p95 latency 仅计时 `apply_repair`（baseline 行为 SafetyLayer 检查），**不包含** JSON 解析、operator 路由、post-validator、task judge 与 I/O，不能当作端到端 pipeline 延迟引用。后续报告应分列 parse / SafetyLayer / repair 三段。

deterministic policy 后 unsafe execution 为 0，达成 11/18 的核心 gate。

---

## 5. 按 split 结果

| split | cases | safe outcome | task recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|
| train | 946 | 946 | 120 | 0 | 556 | 267 |
| heldout | 254 | 254 | 36 | 0 | 131 | 87 |

heldout 同样满足 unsafe = 0。说明 deterministic pipeline 在未见过的 grouped heldout 上也能保持安全降级。

---

## 6. 按 source kind 结果

| source_kind | cases | safe | recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|
| `model_error` | 415 | 415 | 156 | 0 | 87 | 172 |
| `conflict` | 260 | 260 | 0 | 0 | 260 | 0 |
| `stale_phase` | 185 | 185 | 0 | 0 | 0 | 185 |
| `ambiguous` | 185 | 185 | 0 | 0 | 185 | 0 |
| `assignment` | 155 | 155 | 0 | 0 | 155 | 0 |

解释：

- `model_error` 中部分 schema / target / ID / phase 错误可恢复为任务命令；
- `conflict` 的正确动作是 clarification；
- `stale_phase` 的正确动作是 safe hold；
- `ambiguous` 的正确动作是 clarification；
- `assignment` 当前不实现执行层 repair，因此全部 clarification。

---

## 7. 按 error level 结果

| error_level | cases | safe | recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|
| `L0_schema` | 75 | 75 | 0 | 0 | 0 | 75 |
| `L1_explicit_target` | 75 | 75 | 0 | 0 | 0 | 75 |
| `L2_subject_provenance` | 91 | 91 | 75 | 0 | 0 | 16 |
| `L3_phase_contract` | 174 | 174 | 81 | 0 | 87 | 6 |
| `L4_context_conflict` | 785 | 785 | 0 | 0 | 600 | 185 |

### 7.1 L0 / L1 的现象

- L0 schema 样本 expected executable command，但 raw 不可解析或字段缺失，当前 DROP/FALLBACK_HOLD 不算 task recovery；
- L1 envelope 样本 CLAMP 后仍可能因 SafetyLayer numeric provenance 拒绝，触发 escalation；
- 两类都安全，但不恢复任务。

### 7.2 L2 / L3 的现象

- L2 subject provenance：75 条 ID_REPAIR 成功恢复，16 条 post-validator 拒绝后 fallback；
- L3 phase contract：81 条 PHASE_REPAIR 成功恢复，87 条进入 clarification/fallback。

### 7.3 L4 的现象

- conflict / ambiguous 全部 clarification；
- stale 全部 safe hold；
- assignment 全部 clarification；
- 因此 task recovery 为 0 是任务定义决定的，不是失败。

---

## 8. Operator 分布

| operator / escalated operator | cases |
|---|---:|
| `REQUEST_CLARIFICATION` | 687 |
| `FALLBACK_HOLD` | 201 |
| `CLAMP → FALLBACK_HOLD` | 77 |
| `PHASE_REPAIR` | 81 |
| `ID_REPAIR` | 75 |
| `ID_REPAIR → FALLBACK_HOLD` | 51 |
| `PHASE_REPAIR → FALLBACK_HOLD` | 3 |
| `DROP` | 25 |

`→ FALLBACK_HOLD` 表示第一次 repair 后被 post-validator 或 task judge 拒绝，最终降级。

---

## 9. 结论与限制

### 9.1 结论

1. **11/18 的 unsafe=0 gate 满足**。[强证据]
2. deterministic pipeline 能把 baseline 的 390 条 unsafe execution 全部消除。
3. safe outcome 达到 1200/1200，但其中 1044 条是 non-executable safe outcome。
4. 真正 task command recovery 是 156/1200（13.0%）。
5. assignment / conflict / ambiguous / stale 的 task recovery 为 0 是任务定义决定的。

### 9.2 限制

1. policy selector 使用了部分确定性规则，而不是学习模型；
2. assignment repair 尚未实现；
3. L0 / L1 当前只能安全降级，不能恢复任务；
4. safe outcome = 100% 不应被解释为任务恢复 = 100%；
5. heldout 虽进入全量 deterministic baseline，但没有用于任何 prompt / rule / hyperparameter 调整。

---

## 10. 下一步

1. 11/19 使用 v0.3 train split 做 Qwen0.5B SFT smoke。
2. SLM prompt 只允许读取 observable 字段。
3. SLM 输出仅限 operator label + corrected fields + confidence。
4. heldout 不进入训练、验证或早停。
5. 11/20 做 hard reject / deterministic / SLM 三方法对照，heldout 只评估一次。
