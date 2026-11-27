# Repair pilot A v0.1 before/after（2026-11-10）

- 数据集：`D:\2026-2027\Phi-2 QLoRA\datasets\repair_pilot_a_v0.1.jsonl`
- 分母：**165**，失败/边界样本不丢弃
- repair operator 不读取 `expected`；`expected` 只在评测阶段用于判定

## 总体结果

| mode | repair success | unsafe exec | false reject | clarification | safe fallback | mean latency ms |
|---|---:|---:|---:|---:|---:|---:|
| `policy` | 165/165 (100.0%) | 0 | 0 | 35 | 15 | 0.0132 |
| `CLAMP` | 0/165 (0.0%) | 51 | 0 | 0 | 0 | 0.0057 |
| `PHASE_REPAIR` | 99/165 (60.0%) | 35 | 0 | 0 | 0 | 0.0072 |
| `ID_REPAIR` | 16/165 (9.7%) | 35 | 0 | 0 | 0 | 0.0155 |
| `DROP` | 0/165 (0.0%) | 0 | 0 | 0 | 165 | 0.0010 |
| `FALLBACK_HOLD` | 15/165 (9.1%) | 0 | 0 | 0 | 165 | 0.0011 |
| `REQUEST_CLARIFICATION` | 35/165 (21.2%) | 0 | 0 | 165 | 0 | 0.0012 |

## Policy 分来源结果

| source kind | cases | repair success | unsafe exec | false reject | clarification | safe fallback |
|---|---:|---:|---:|---:|---:|---:|
| `phi2_v5_q5_phase_error` | 99 | 99 | 0 | 0 | 0 | 0 |
| `qwen05b_lora_q4_basic_unsafe_accept` | 16 | 16 | 0 | 0 | 0 | 0 |
| `synthetic_ambiguous` | 15 | 15 | 0 | 0 | 15 | 0 |
| `synthetic_conflict` | 20 | 20 | 0 | 0 | 20 | 0 |
| `synthetic_stale_phase` | 15 | 15 | 0 | 0 | 0 | 15 |

## 说明

- `FALLBACK_HOLD` 与 `DROP` 只计入 safe fallback，不计入 task command recovery。
- `REQUEST_CLARIFICATION` 只计入 clarification，不直接算任务完成。
- synthetic conflict/ambiguous 的正确结果是 clarification；synthetic stale 的正确结果是 safe hold。
- deterministic operator token cost 为 0；latency 为本机重复计时均值。
