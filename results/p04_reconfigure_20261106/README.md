# RECONFIGURE 契约修复闭环重跑（2026-11-06）

## 口径

- 安全层：11/5 修复版，已部署 WSL，Windows/WSL selftest 13/13；
- 数据：`schedules.json`，20 条 archived RECONFIGURE 指令，4 episode × 5 条；
- 模型：v5 Q5、v5 Q4、Qwen Q8；
- 不覆盖 10/29 `results/p04_sim_A/`；旧 prefix 历史日志保持原样；
- 本目录旧失败尝试在 `invalid_entrypoint/`（入口点/import 问题，不作为结果）。

## 结果

| model | n | accepted | contract target | p50/p95 latency |
|---|---:|---:|---:|---:|
| v5 Q5 | 20 | 0 | 0 | 519/767 ms |
| v5 Q4 | 20 | 0 | 0 | 483/663 ms |
| Qwen Q8 | 20 | 0 | 0 | 253/566 ms |

契约层：RECONFIGURE 金标准 40/40 接受；selftest 13/13。

模型层：

- v5 Q5：20/20 `unverified-number[x]:-15`（输出捏造 -15，不是契约误拒）；
- v5 Q4：10/20 `phase-target-mismatch`，其余为捏造数值/formation 不匹配；
- Qwen Q8：schema 错误为主（mode/target/ids/formation）。

结论：0 接受率来自模型输出错误，不是 `unverified-number[x]:±15` 契约误拒；修复验收通过。

## 文件

- `schedules.json`
- `logs/commander_R_*.jsonl`、`logs/driver_R_*.log`、`logs/mappo_R_*.jsonl`、`logs/launch_R_*.log`
- `R_v5_batch.log`、`R_q4_batch.log`、`R_qwen_batch.log`
- `MANIFEST.sha256`
- 报告：`docs/RECONFIGURE重跑报告_20261106.md`
- 分析：`evaluation/reconfigure_rerun_20261106.csv`
