# scripts/：平台工具与尚未归属到项目的脚本

> 状态：现行说明（2026-11-27）。本目录目前是平铺的，按下面的分组查找。逐文件的行数与 docstring 见 `docs/overview/inventory/modules.md`。
> 项目专属的脚本最终会随项目迁到 `projects/<name>/scripts/`：SafePlan 线的 26 个已于 2026-11-27 迁到 `projects/safeplan_uav/scripts/`（见 [`../projects/safeplan_uav/scripts/README.md`](../projects/safeplan_uav/scripts/README.md)）；AST 线的脚本仍在原处，迁移进度见 `docs/overview/项目说明.md`。

标注"冻结"的脚本：哈希已被某个 MANIFEST 记录，**保持原名、不再修改**。要改就写新脚本。

## 平台工具

| 脚本 | 用途 |
|---|---|
| `validate_research_artifacts.py` | 科研工件验证器：检查 claim、证据台账、清单、稿件措辞。用法见 `docs/platform/05_证据链与科研工作区规范.md` §7 |
| `write_run_meta.py` | 为实验目录生成 `run_meta.json`，规范见 `docs/RUN_META.md` |
| `pdl.py` | 并行分块下载器（ModelScope 直链加速） |
| `fetch_deps.py` | 从本地 torch wheel 的 METADATA 提取精确钉版的大依赖 |

## AST 线

| 脚本 | 用途 |
|---|---|
| `analyze_3d_protocol.py`、`rebuild_3d_summary.py` | 3D 协议结果分析与汇总重建 |
| `power_analysis.py`、`holm_2d.py` | 3D 协议的功效分析；2D 量化矩阵的 Holm 校正 |
| `eval_ollama_baseline.py`、`sanity_subset.py` | Ollama 模型在冻结测试集上的评测；v6.3 的 D4 门禁 |
| `run_lmucs_adapted.py` | LMUCS 官方模型在本项目测试集上的评测 |
| `replay_reconfigure_safety.py`、`gen_reconfigure_schedule_20261106.py` | RECONFIGURE 契约修复后的重放与排期 |
| `diagnose_3d_env.py`、`evaluate_3d_actor.py`、`debug_obs_action_3d.py`、`compare_3d_vertical.py`、`trace_3d_drone.py` | 3D 环境与策略的诊断工具 |
| `p04_episode_driver.py`、`analyze_p04_episode.py`、`p04_*.sh`、`archive_p04_*.sh` | P0-4 闭环实验的驱动、分析与归档 |
| `freeze_e23_robust_gold_20261125.py` | E23 pass-2 的前置：冻结 robust-160 的外部参考 gold |
| `generate_param_inventory.py`、`render_param_appendix.py`、`param_descriptions_zh.py` | 项目参数清单的生成、渲染与中文说明 |

E20、E21、E23 的脚本不在本目录，而在 `evaluation/` 顶层（`gen_e20_conditions.py`、`run_e20.py`、`gen_e21_holdout.py`、`stats_e21.py`、`analyze_e23_pass1.py` 等）。

## 部署与仿真（需要 WSL2 + ROS 2）

| 脚本 | 用途 |
|---|---|
| `deploy_formation_to_wsl.sh` | 把 MAPPO 桥接节点部署到 WSL 的 `uav_adversarial` 包 |
| `check_formation_deploy.sh`、`check_p04_deploy.sh`、`check_deployed_node.sh`、`check_node_3d_init.sh` | 部署检查 |
| `run_primitive_delivery_test.sh`、`test_primitive_qos.sh`、`show_build_stderr.sh` | 送达测试与构建日志 |
| `cleanup_formation_sim.sh` | 清理仿真残留进程 |
| `pub_nl.py`、`pub_situation.py`、`pub_all_6uav.sh`、`adv_command.sh`、`publish_p04_demo.sh` | 手动向话题发指令 |
| `analyze_formation_log.py`、`compare_formation_runs.py`、`trace_formation_drone.py` | 编队仿真日志分析 |

## 周报生成（跨项目）

`build_weekly_report_<日期>.py` 负责排版并调用同名 `_content.py` 里的内容源，生成 docx 与 markdown。`build_group_ppt_20261116.js` 生成组会 PPT。
