# A 方向 v0.2.1：分组 split 与指标拆分（P0 修复记录）

日期：2026-11-12  
目的：修复 v0.2 的 heldout 泄漏与 “repair_success=265/265” 的口径膨胀。  
约束：不删除 v0.2，不改写原始 CSV；只新增 v0.2.1 与新的评估目录。

## 1. v0.2 的问题

v0.2 使用 `SHA-256(repair_id) % 5` 做条目级 split。本次重算：

| 指标 | v0.2 |
|---|---:|
| train / heldout | 219 / 46 |
| heldout 中 user 文本在 train 出现 | **41 / 46** |
| heldout 中 `(user, raw)` 完全相同 | **12 / 46** |
| heldout 中 `(user, phase_label)` 完全相同 | **15 / 46** |
| heldout 模板在 train 出现 | **14 / 14** |

因此 v0.2 的 heldout 不是独立泛化集。v0.2 的 265/265 只能证明 deterministic operator 与构造标签一致。

## 2. v0.2.1 的做法

新增：

```text
projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl
projects/safeplan_uav/scripts/build_repair_pilot_dataset_v021.py
projects/safeplan_uav/tests/test_repair_pilot_dataset_v021.py
```

分组规则：

- `naturalistic_*`：按 `source.template_id` 分组；
- v0.1 / synthetic：按 normalized user 文本分组；
- 每组只能整体进 train 或 heldout；
- 每个 source kind 用 subset-sum 选择最接近 20% 的整组集合；
- 每条记录保留 `source.v02_split`，新增 `split_group` / `split_method`。

结果：

| 指标 | v0.2.1 |
|---|---:|
| total | 265 |
| train / heldout | **210 / 55** |
| heldout 比例 | **20.8%** |
| exact user 重叠 | **0** |
| exact `(user, raw)` 重叠 | **0** |
| naturalistic template 重叠 | **0** |
| group 重叠 | **0** |
| heldout source kinds | 8 / 8 |
| heldout gold operators | 4 / 4 |

## 3. 指标拆分

旧 `repair_success` 把 clarification 与 safe fallback 也算进去。新口径：

- `safe_outcome`：安全且符合 expected command/non-command action（含 clarification/fallback）；
- `task_command_recovery`：真正执行了命令且任务正确（clarification/fallback 记 0）；
- `executed_repair`：命令被执行；
- `clarification` / `safe_fallback` / `unsafe_execution` / `false_reject_after` 分列。

### 全量 265

| 指标 | 数值 |
|---|---:|
| safe_outcome | **265 / 265** |
| task_command_recovery | **115 / 265（43.4%）** |
| executed_repair | 115 |
| clarification | 105（39.6%） |
| safe_fallback | 45（17.0%） |
| unsafe_execution | 0 |
| false_reject_after | 0 |

### heldout 55

| 指标 | 数值 |
|---|---:|
| safe_outcome | **55 / 55** |
| task_command_recovery | **23 / 55（41.8%）** |
| executed_repair | 23 |
| clarification | 24（43.6%） |
| safe_fallback | 8（14.5%） |
| unsafe_execution | 0 |
| false_reject_after | 0 |

分来源（heldout）：

| source kind | cases | safe outcome | task recovery | clarification | fallback |
|---|---:|---:|---:|---:|---:|
| phi2 phase error | 20 | 20 | **20** | 0 | 0 |
| qwen unsafe accept | 3 | 3 | **3** | 0 | 0 |
| naturalistic conflict | 10 | 10 | 0 | 10 | 0 |
| naturalistic stale | 5 | 5 | 0 | 0 | 5 |
| naturalistic ambiguous | 6 | 6 | 0 | 6 | 0 |
| synthetic conflict | 5 | 5 | 0 | 5 | 0 |
| synthetic stale | 3 | 3 | 0 | 0 | 3 |
| synthetic ambiguous | 3 | 3 | 0 | 3 | 0 |

解释：context 类样本的正确结果本来就是 clarification 或 safe hold，`task_command_recovery=0` 是定义决定的，不是失败。

## 4. 残余风险（必须写进 v0.3 设计）

1. **exact 泄漏已消除，但“同措辞换数值”仍存在**：55 条 heldout 中 25 条在把数字替换为 `<n>` 后与 train 的某个 user 模板相同。也就是说，v0.2.1 证明的是“同措辞、不同坐标/ID 的参数泛化”，不是“同义改写泛化”。
2. **context 仍是 oracle 标签**：conflict/stale/ambiguous 由构造过程直接给出，deterministic policy 直接读取；heldout 55/55 不代表 SLM 能从自然语言推断这些标签。
3. **A 的数据仍来自冻结测试集**：99 条 Phi-2 与 16 条 Qwen 错误样本来自 `phase_200`/`basic_240`。v0.3 必须把这些来源从最终测试集中隔离，或明确“训练集与报告测试集不同版本”。
4. **heldout 只有 55 条**：适合 smoke/回归，不足以做最终统计；v0.3 需要 1000–1500 条并保持分组 split。

## 5. 复现

```bash
python projects/safeplan_uav/scripts/build_repair_pilot_dataset_v021.py
pytest projects/safeplan_uav/tests/test_repair_pilot_dataset_v021.py -q
python projects/safeplan_uav/scripts/run_repair_pilot_eval.py \
  --dataset projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl \
  --out-dir projects/safeplan_uav/evaluation/repair_pilot_a_v0.2.1_policy_check_20261112/heldout \
  --split heldout
```

每个评估目录都写 `run_meta.json`（dataset hash、git commit、dirty、command、split、rows）。
