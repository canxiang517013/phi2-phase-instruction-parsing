# Repair Pilot A v0.3 deterministic pipeline（2026-11-18）

## 1. 核心结果

| 指标 | baseline | deterministic policy |
|---|---:|---:|
| cases | 1200 | 1200 |
| executed | 390 | 156 |
| safe outcome | 0 | 1200 |
| task command recovery | 0 | 156 |
| unsafe execution | 390 | 0 |
| false reject after repair | 0 | 0 |
| clarification | 0 | 687 |
| safe fallback | 0 | 357 |
| mean latency ms | 0.0248 | 0.0013 |

## 2. 按 split

| split | cases | safe | recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|
| heldout | 254 | 254 | 36 | 0 | 131 | 87 |
| train | 946 | 946 | 120 | 0 | 556 | 270 |

## 3. 按 source kind

| source | cases | safe | recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|---:|
| ambiguous | 185 | 185 | 0 | 0 | 185 | 0 |
| assignment | 155 | 155 | 0 | 0 | 155 | 0 |
| conflict | 260 | 260 | 0 | 0 | 260 | 0 |
| model_error | 415 | 415 | 156 | 0 | 87 | 172 |
| stale_phase | 185 | 185 | 0 | 0 | 0 | 185 |

## 4. 说明

- 本 pipeline 不读取 `evaluation_context`、`expected`、`gold_operator` 或 `hidden_checks` 选择 operator。
- assignment 类当前不实现执行层 repair，按 observable 规则进入 clarification。
- unsafe execution 的验收目标是 0；safe outcome 不要求 100%，因为不可修复 schema 样本允许 safe fallback。
- heldout 虽包含在全量 deterministic baseline 中，但未用于 prompt/schema/operator 调参。
