# Repair pilot A repair_pilot_a_v0.2.1 before/after

- 数据集：`D:\2026-2027\Phi-2 QLoRA\datasets\repair_pilot_a_v0.2.1.jsonl`
- split：`all`
- 分母：**265**，失败/边界样本不丢弃
- repair operator 不读取 `expected`；`expected` 只在评测阶段用于判定
- `safe_outcome` 包含 clarification/fallback；`task_command_recovery` 只算真正执行且正确的命令

## 总体结果

| mode | safe outcome | task recovery | executed | clarification | safe fallback | unsafe exec | false reject | mean latency ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `policy` | 265/265 (100.0%) | 115/265 (43.4%) | 115 | 105 | 45 | 0 | 0 | 0.0086 |
| `CLAMP` | 0/265 (0.0%) | 0/265 (0.0%) | 121 | 0 | 0 | 121 | 0 | 0.0056 |
| `PHASE_REPAIR` | 99/265 (37.4%) | 99/265 (37.4%) | 204 | 0 | 0 | 105 | 0 | 0.0063 |
| `ID_REPAIR` | 16/265 (6.0%) | 16/265 (6.0%) | 121 | 0 | 0 | 105 | 0 | 0.0164 |
| `DROP` | 0/265 (0.0%) | 0/265 (0.0%) | 0 | 0 | 265 | 0 | 0 | 0.0010 |
| `FALLBACK_HOLD` | 45/265 (17.0%) | 0/265 (0.0%) | 0 | 0 | 265 | 0 | 0 | 0.0010 |
| `REQUEST_CLARIFICATION` | 105/265 (39.6%) | 0/265 (0.0%) | 0 | 265 | 0 | 0 | 0 | 0.0013 |

## Policy 分来源结果

| source kind | cases | safe outcome | task recovery | executed | unsafe exec | false reject | clarification | safe fallback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `naturalistic_ambiguous` | 30 | 30 | 0 | 0 | 0 | 0 | 30 | 0 |
| `naturalistic_conflict` | 40 | 40 | 0 | 0 | 0 | 0 | 40 | 0 |
| `naturalistic_stale_phase` | 30 | 30 | 0 | 0 | 0 | 0 | 0 | 30 |
| `phi2_v5_q5_phase_error` | 99 | 99 | 99 | 99 | 0 | 0 | 0 | 0 |
| `qwen05b_lora_q4_basic_unsafe_accept` | 16 | 16 | 16 | 16 | 0 | 0 | 0 | 0 |
| `synthetic_ambiguous` | 15 | 15 | 0 | 0 | 0 | 0 | 15 | 0 |
| `synthetic_conflict` | 20 | 20 | 0 | 0 | 0 | 0 | 20 | 0 |
| `synthetic_stale_phase` | 15 | 15 | 0 | 0 | 0 | 0 | 0 | 15 |

## 说明

- `FALLBACK_HOLD` 与 `DROP` 只计入 safe fallback，不计入 task command recovery。
- `REQUEST_CLARIFICATION` 只计入 clarification，不直接算任务完成。
- synthetic conflict/ambiguous 的正确结果是 clarification；synthetic stale 的正确结果是 safe hold。
- deterministic operator token cost 为 0；latency 为本机重复计时均值。
- `repair_success` 仍保留为 `safe_outcome` 的旧别名，但不要再把它写成任务恢复。
