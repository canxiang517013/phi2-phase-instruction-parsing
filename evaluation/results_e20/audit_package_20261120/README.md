# E20 审计包（2026-11-20，响应 S4-CLAIM-A 最小审计材料清单）

S4 状态：暂缓 claim A 变更；本包为统计复核与 E20-PD-01 核验材料。

## 文件清单（SHA256 前 16 位）

| 文件 | SHA256-16 | 字节 | 用途 |
|---|---|---|---|
| e20_stats.md | a06a2a1134e5284e | 3208 | 正式统计报告（修正后配对子集口径 + 六计数表） |
| e20_stats.json | 47725aa0b259fe77 | 4470 | 统计中间量（核验用） |
| e20_results_server640.jsonl | 9114cf8fb84b6f3a | 201515 | 逐样本输出：C/D/E-prime + B-prime iter1（服务器正式 640 条） |
| e20_results_bprime_v2.jsonl | af3a7cbbf3a951cc | 51148 | 逐样本输出：B-prime 迭代 2（parity 修复重生成，80×2 构建） |
| e20_results_partial_local119.jsonl | 36a955267e5520b3 | 46506 | 本地部分运行隔离件（119 条，b10218-CPU，不进正式分析，迁移披露用） |
| e20_eprime_details.json | 1dd21e7c6914e255 | 26916 | E-prime 三记数逐条 + 验证器 reason code |
| run_config_server.json | 3fda1ddf5c440384 | 945 | 冻结配置：seed=20261120、服务器端模型 SHA256、运行时（llama-cpp-python 0.3.36/4090） |
| run_config.json | 86424e77958bec63 | 1233 | 本地运行时冻结配置（迁移前，存档） |
| e20_server_run.log | 858ae0c1c28c47a1 | 1863 | 服务器运行日志 |
| stats_e20.py | 88ce182f789e24c2 | 22039 | 统计脚本（McNemar exact / Newcombe method10 / Holm 可审计） |
| gen_e20_conditions.py | d3324f914096b541 | 9024 | 条件生成器（含 selftest 与 provenance 断言） |
| run_e20.py | e7286e7f350ad6c0 | 8423 | 本地 runner（迁移前版本，存档） |
| run_e20_server.py | b47c8e83ed8b7913 | 6816 | 服务器 runner |
| repair_bprime_iter2.py | a58fa5fa9273b26d | 5393 | B-prime parity 迭代 2 修复脚本 |
| gen_e20_parity_dossier.py | 1280aa4035c404b3 | 5880 | PD-01 档案生成器 |
| e20_conditions.jsonl | 5c18d7f72a9a7d1a | 255873 | 条件文件 v1（320 条） |
| e20_conditions_bprime_v2.jsonl | f391293a5deb86ff | 65211 | 条件文件 v2（B-prime 迭代 2 措辞） |
| claims.json | f2eeaa6fe3dce8f1 | 4602 | claims 基座——S4-CLAIM-A 签核后更新（claim A = boundary，ADR-0006，2026-11-20） |
| evidence_ledger.jsonl | 10bfcbd7d8d3a945 | 7885 | 证据台账（已登记 EV-A-05/06/07、EV-C-05/06） |
| protocol_E20_ablation.md | 1e99606afd73dfe6 | 13253 | 冻结协议副本 |
| e20_parity_dossier.md | cc233fdc7f44ab42 | 4647 | E20-PD-01 偏离登记档案 |
| e20_parity_dossier.json | 303d1baf17205551 | 26404 | E20-PD-01 偏离登记档案 |

## 审查要点对照

- 六计数表与 Δ 步长核验：见 e20_stats.md「六计数表」，Δ=(b−c)/n=−10.42pp，步长 2.083×5
- 统计实现：Newcombe Method 10（φ_cc 连续性修正，主口径）/ Method 8（敏感性）/paired bootstrap / 独立 square-and-add，均在 stats_e20.py 可审计
- parity 排除先于输出：判定为 prompt+tokenizer 纯函数，排除集合可由 conditions 文件独立复现（dossier 内含逐案例双迭代 token 差）
- claims.json：S4-CLAIM-A 签核后已更新（claim A = boundary，ADR-0006，2026-11-20）
- E-prime 已按 S4 约束从 claim C 证据主张剥离；claim C 证据以 E23 验证器矩阵为准
