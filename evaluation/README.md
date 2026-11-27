# evaluation/：AST 线的评测代码、冻结测试集与判定产物

> 状态：现行说明（2026-11-27）。本目录现有 609 个被跟踪的文件，绝大多数是产物，代码只有少数几个文件，全部属于 AST 线。
> SafePlan-UAV 的判定产物已于 2026-11-27 迁到 `projects/safeplan_uav/evaluation/`，说明见 [`../projects/safeplan_uav/evaluation/README.md`](../projects/safeplan_uav/evaluation/README.md)。带日期的记录里写作 `evaluation/repair_pilot_*`、`evaluation/audit_*` 的路径，现在前面多一层 `projects/safeplan_uav/`。

## 活代码（AST 线）

| 文件 | 说明 |
|---|---|
| `eval_run.py` | 第一版评测执行器。**其中的判定函数 `try_json`、`judge_basic`、`judge_phase` 被 `src/evaluation/` 和 `scripts/` 下的多个脚本在运行时导入**，不要当归档处理 |
| `gen_testset.py` | 第一版测试集生成器。仍从 `scripts/` 导入已移走的 `phase_rules`，路径已失效 |
| `run_matrix.py` | 第一版跑批脚本，写死了 Windows 解释器路径 |
| `e*_*.py`、`gen_e2*.py`、`run_e2*.py`、`stats_e2*.py`、`assemble_*.py`、`check_e21_*.py`、`fix_registry_*.py`、`analyze_e22a.py`、`analyze_p04_A.py` 等 | E20、E21、E22a、E23 的生成、运行、统计与审计包组装脚本（2026-11-19 至 11-21） |

## 冻结测试集：`testsets/`

`basic_240.jsonl`、`phase_200.jsonl`、`robust_160.jsonl` 合称 600 条冻结测试集（P0-2），`causal_240.jsonl` 是因果消融集（P0-3），`e20_conditions*`、`e21_conditions*` 是 E20、E21 的条件集。只读。

## AST 线的产物

| 目录 | 内容 |
|---|---|
| `results/`、`results_v2/`、`results_v2_run1_seednone/` | P0-2 六指标评测的逐条结果（不同轮次） |
| `results_ollama/` | Qwen2.5-0.5B zero-shot 基线（B1） |
| `lmucs_adapted/` | LMUCS 外部基线的适配评测（B2b） |
| `results_e20/` | E20 受控消融的审计包与统计 |
| `results_e21/` | E21 held-out 任务族的六轮 S4 回件包（`s4_response_e21_20261121_v1` 至 `v6`，v6 是终版） |
| `results_e23/` | E23 validator 矩阵 pass-1 与 gold 冻结（v1、v2） |
| `P1_comm/` | 通信故障注入的离线 pilot 报告 |

## 文档

本目录下有 12 份实验记录与分析（`P0-2_实验记录.md`、`matrix_report_v2.md`、`quant_replication_20261028.md` 等）以及 E4、E21 的裁决与签署记录。它们是带日期的不可变记录，按平台重构的计划最终归入 AST 线自己的项目文档目录。

完整清单见 `docs/overview/inventory/data_results.md` 与 `documents.md`。
