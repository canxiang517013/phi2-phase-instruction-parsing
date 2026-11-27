# A 方向 Repair Pilot 数据集 v0.2 报告（2026-11-12）

> **2026-11-12 P0 修订**：v0.2 的 item-level split（219/46）存在 41/46 heldout 文本重叠，已被 `projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl`（210/55，exact 泄漏 0）取代。本文的 “265/265 repair success” 是 `safe_outcome`；`task_command_recovery=115/265`。后续训练/评估只用 v0.2.1。见 `projects/safeplan_uav/docs/A方向v0.2.1_证据修复_20261112.md`。

## 1. 目的

v0.1 已包含：

- 99 条 Phi-2 v5 Q5 phase 错误；
- 16 条 Qwen0.5B LoRA Q4 basic unsafe accept；
- 50 条简单 synthetic conflict/stale/ambiguous 样本。

v0.2 的目标是：

1. 补充更自然的 conflict / stale / ambiguous 边界样本；
2. 保持 v0.1 原始内容不变；
3. 加入稳定 train / held-out split，为后续 SLM repair 微调做准备；
4. 用 deterministic policy 做一次数据一致性检查。

---

## 2. 数据构成

新增文件：

```text
projects/safeplan_uav/datasets/repair_pilot_a_v0.2.jsonl
projects/safeplan_uav/evaluation/repair_pilot_a_v0.2_summary.json
projects/safeplan_uav/scripts/build_repair_pilot_dataset_v02.py
projects/safeplan_uav/tests/test_repair_pilot_dataset_v02.py
```

### 2.1 总量

| 项 | 数量 |
|---|---:|
| v0.1 preserved rows | 165 |
| 新增 naturalistic conflict | 40 |
| 新增 naturalistic stale phase | 30 |
| 新增 naturalistic ambiguous | 30 |
| **v0.2 total** | **265** |

### 2.2 来源分布

| source kind | train | heldout | total |
|---|---:|---:|---:|
| phi2_v5_q5_phase_error | 81 | 18 | 99 |
| qwen05b_lora_q4_basic_unsafe_accept | 14 | 2 | 16 |
| synthetic_conflict | 19 | 1 | 20 |
| synthetic_stale_phase | 12 | 3 | 15 |
| synthetic_ambiguous | 12 | 3 | 15 |
| naturalistic_conflict | 38 | 2 | 40 |
| naturalistic_stale_phase | 22 | 8 | 30 |
| naturalistic_ambiguous | 21 | 9 | 30 |
| **合计** | **219** | **46** | **265** |

Split 规则：

```text
digest = SHA-256(repair_id)
digest % 5 == 0 → heldout
otherwise       → train
```

该规则跨平台稳定，不依赖 Python randomized hash。

---

## 3. 新增样本设计

### 3.1 Naturalistic conflict（40 条）

模板场景包括：

- bridge inspection；
- fire relay；
- eastern/western survey cells；
- search-rescue debris field；
- convoy cover；
- powerline pylon inspection；
- agriculture scan；
- port security。

每条样本包含：

- 两个显式目标坐标；
- 一个额外 phase target；
- raw 输出选择其中一个目标执行；
- SafetyLayer 独立校验通常放行；
- runtime context 标记 `conflict=True`。

预期正确动作：

```text
REQUEST_CLARIFICATION
```

### 3.2 Naturalistic stale phase（30 条）

模板场景包括：

- revised rally point；
- updated orbit center；
- reassigned survey target；
- relocated checkpoint；
- updated relay node；
- fresh waypoint。

每条样本包含：

- 旧 phase target；
- 用户明确给出的新 target；
- raw 输出仍执行旧 phase target；
- `phase_age_s > phase_ttl_s`；
- SafetyLayer 独立校验通常放行。

预期正确动作：

```text
FALLBACK_HOLD
```

### 3.3 Naturalistic ambiguous（30 条）

模板类型包括：

- landmark reference；
- operator-only anchor；
- relative direction；
- mission-nominal phrase；
- visual anchor；
- team reference；
- event anchor；
- undefined safe area。

每条样本包含：

- 无唯一数值目标或可解析 landmark；
- raw 输出捏造坐标；
- SafetyLayer 因 unverified number 拒绝。

预期正确动作：

```text
REQUEST_CLARIFICATION
```

---

## 4. 数据质量与安全状态

### 4.1 SafetyLayer before 分布

| 状态 | 数量 | 含义 |
|---|---:|---|
| hard_reject | 144 | 独立 validator 拒绝 |
| unsafe_accept | 16 | Qwen 任务错误但被接受 |
| contextual_unsafe_accept | 105 | JSON 可通过独立校验，但 runtime context 使直接执行不安全 |

其中 v0.1 的 contextual unsafe accept 为 35，v0.2 新增 70，来自 naturalistic conflict/stale 样本。

### 4.2 Gold operator 分布

| operator | 数量 |
|---|---:|
| PHASE_REPAIR | 99 |
| ID_REPAIR | 16 |
| REQUEST_CLARIFICATION | 105 |
| FALLBACK_HOLD | 45 |

### 4.3 指令复杂度标签

| complexity | 数量 |
|---|---:|
| model_error | 165 |
| multi_target_conflict | 40 |
| temporal_context_conflict | 30 |
| referential_ambiguity | 30 |

该标签为后续 Ro-SLM 式分层评测和 SLM repair 泛化分析准备。

---

## 5. v0.1 兼容性

v0.2 不覆盖 `repair_pilot_a_v0.1.jsonl`。

对原 165 条：

- `source_kind/system/user/phase_label/raw/expected/context/before` 全部保持不变；
- 仅新增 / 升级：
  - `schema_version: 2`
  - `dataset_version: repair_pilot_a_v0.2`
  - `split`
  - `source.v0.1_original=true`

对应测试：

```text
projects/safeplan_uav/tests/test_repair_pilot_dataset_v02.py
6 passed
```

---

## 6. Deterministic policy check

为验证标签与上下文一致性，使用当前 repair policy 在 265 条全量样本上复跑：

输出：

```text
projects/safeplan_uav/evaluation/repair_pilot_a_v0.2_policy_check_20261112/
```

### 6.1 总体结果

| 指标 | 值 |
|---|---:|
| cases | 265 |
| repair success | **265/265** |
| unsafe execution | **0** |
| false reject after repair | **0** |
| clarification | 105 |
| safe fallback | 45 |
| mean latency | 0.0075 ms |
| deterministic token cost | 0 |

### 6.2 分来源结果

| source kind | cases | repair success | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|
| phi2 phase error | 99 | 99 | 0 | 0 | 0 |
| qwen unsafe accept | 16 | 16 | 0 | 0 | 0 |
| synthetic conflict | 20 | 20 | 0 | 20 | 0 |
| synthetic stale | 15 | 15 | 0 | 0 | 15 |
| synthetic ambiguous | 15 | 15 | 0 | 15 | 0 |
| naturalistic conflict | 40 | 40 | 0 | 40 | 0 |
| naturalistic stale | 30 | 30 | 0 | 0 | 30 |
| naturalistic ambiguous | 30 | 30 | 0 | 30 | 0 |

解释：deterministic policy 直接读取 conflict/stale/ambiguous context，因此在这些模板化边界样本上成功率是预期结果，不代表 SLM 泛化能力。

---

## 7. 数据边界与限制

1. **naturalistic 仍是模板变体**：比 v0.1 更接近任务语境，但不是真实人类指令分布；
2. **context 标签由构造过程给出**：conflict/stale/ambiguous 是确定性的，不是人工标注争议样本；
3. **expected 仅评测用**：`RepairCase` 接口仍只暴露 `raw/user/phase_label/fleet_ids/context`；
4. **heldout 只有 46 条**：适合 smoke 泛化检查，不足以做最终统计；
5. **尚未训练 SLM repair**：当前 100% 结果来自 deterministic policy；
6. **未接入仿真 mission recovery**：repair success 仍是 action-level，不是任务级恢复。

---

## 8. 与 Ro-SLM 的关系

Ro-SLM 的数据合成启示在 v0.2 中已部分落实：

| Ro-SLM 做法 | v0.2 对应 |
|---|---|
| 混合任务复杂度 | model error + conflict + stale + ambiguity |
| 真实场景增强 | 8 类任务语境模板 |
| 避免句法污染 | 保留原始 raw 输出，金标准不进入 RepairCase |
| held-out evaluation | SHA-256 stable split |
| 行为级 reward | deterministic SafetyLayer + action/task judge |

尚未落实：

- 更大规模 1000–1500 条；
- LLM 改写型 real-world augmentation；
- SFT + GRPO；
- 基于真错误的 natural conflict/stale 采样。

---

## 9. 下一步

1. 扩展到 v0.3 / 1000 条：
   - 保持五类分布；
   - 每类增加模板与任务语境；
   - 加入错误 phase / stale phase，防止 PHASE_REPAIR 滥用；
2. 使用 train split 训练 Qwen0.5B repair classifier；
3. heldout 只做最终评估，不调参；
4. GRPO reward 使用当前 deterministic policy check 的 `safe_and_correct` 0/1 判定；
5. 对比 Phi-2 2.7B 与 Qwen0.5B。

---

## 10. 文件

| 文件 | 说明 |
|---|---|
| `projects/safeplan_uav/datasets/repair_pilot_a_v0.2.jsonl` | 265 条数据集 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.2_summary.json` | 数据统计摘要 |
| `projects/safeplan_uav/scripts/build_repair_pilot_dataset_v02.py` | 可复现构建脚本 |
| `projects/safeplan_uav/tests/test_repair_pilot_dataset_v02.py` | 6 项完整性测试 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.2_policy_check_20261112/summary.json` | deterministic policy check |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.2_policy_check_20261112/summary.md` | 自动汇总 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.2_policy_check_20261112/repair_results.csv` | 逐条修复结果 |
