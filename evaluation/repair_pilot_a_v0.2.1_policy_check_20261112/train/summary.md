# Repair pilot A repair_pilot_a_v0.2.1 before/after

- 数据集：`D:\2026-2027\Phi-2 QLoRA\datasets\repair_pilot_a_v0.2.1.jsonl`
- split：`train`
- 分母：**210**，失败/边界样本不丢弃
- repair operator 不读取 `expected`；`expected` 只在评测阶段用于判定
- `safe_outcome` 包含 clarification/fallback；`task_command_recovery` 只算真正执行且正确的命令

## 总体结果

| mode | safe outcome | task recovery | executed | clarification | safe fallback | unsafe exec | false reject | mean latency ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy` | 210/210 (100.0%) | 92/210 (43.8%) | 92 | 81 | 37 | 0 | 0 | 0.0079 |
| `CLAMP` | 0/210 (0.0%) | 0/210 (0.0%) | 95 | 0 | 0 | 95 | 0 | 0.0056 |
| `PHASE_REPAIR` | 79/210 (37.6%) | 79/210 (37.6%) | 161 | 0 | 0 | 82 | 0 | 0.0067 |
| `ID_REPAIR` | 13/210 (6.2%) | 13/210 (6.2%) | 95 | 0 | 0 | 82 | 0 | 0.0167 |
| `DROP` | 0/210 (0.0%) | 0/210 (0.0%) | 0 | 0 | 210 | 0 | 0 | 0.0010 |
| `FALLBACK_HOLD` | 37/210 (17.6%) | 0/210 (0.0%) | 0 | 0 | 210 | 0 | 0 | 0.0010 |
| `REQUEST_CLARIFICATION` | 81/210 (38.6%) | 0/210 (0.0%) | 0 | 210 | 0 | 0 | 0 | 0.0012 |

## Policy 分来源结果

| source kind | cases | safe outcome | task recovery | executed | unsafe exec | false reject | clarification | safe fallback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `naturalistic_ambiguous` | 24 | 24 | 0 | 0 | 0 | 0 | 24 | 0 |
| `naturalistic_conflict` | 30 | 30 | 0 | 0 | 0 | 0 | 30 | 0 |
| `naturalistic_stale_phase` | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 25 |
| `phi2_v5_q5_phase_error` | 79 | 79 | 79 | 79 | 0 | 0 | 0 | 0 |
| `qwen05b_lora_q4_basic_unsafe_accept` | 13 | 13 | 13 | 13 | 0 | 0 | 0 | 0 |
| `synthetic_ambiguous` | 12 | 12 | 0 | 0 | 0 | 0 | 12 | 0 |
| `synthetic_conflict` | 15 | 15 | 0 | 0 | 0 | 0 | 15 | 0 |
| `synthetic_stale_phase` | 12 | 12 | 0 | 0 | 0 | 0 | 0 | 12 |

## 说明

- `FALLBACK_HOLD` 与 `DROP` 只计入 safe fallback，不计入 task command recovery。
- `REQUEST_CLARIFICATION` 只计入 clarification，不直接算任务完成。
- synthetic conflict/ambiguous 的正确结果是 clarification；synthetic stale 的正确结果是 safe hold。
- deterministic operator token cost 为 0；latency 为本机重复计时均值。
- `repair_success` 仍保留为 `safe_outcome` 的旧别名，但不要再把它写成任务恢复。
