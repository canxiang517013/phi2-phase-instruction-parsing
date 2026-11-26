# scripts/：平台工具与尚未归属到项目的脚本

> 状态：现行说明（2026-11-26）。本目录目前是平铺的，按下面的分组查找。逐文件的行数与 docstring 见 `docs/overview/inventory/modules.md`。
> 项目专属的脚本最终会随项目迁到 `projects/<name>/scripts/`；迁移进度见 `docs/overview/项目说明.md`。

标注"冻结"的脚本：哈希已被某个 MANIFEST 记录，**保持原名、不再修改**。要改就写新脚本。

## 平台工具

| 脚本 | 用途 |
|---|---|
| `validate_research_artifacts.py` | 科研工件验证器：检查 claim、证据台账、清单、稿件措辞。用法见 `docs/platform/05_证据链与科研工作区规范.md` §7 |
| `write_run_meta.py` | 为实验目录生成 `run_meta.json`，规范见 `docs/RUN_META.md` |
| `pdl.py` | 并行分块下载器（ModelScope 直链加速） |
| `fetch_deps.py` | 从本地 torch wheel 的 METADATA 提取精确钉版的大依赖 |

## SafePlan 线：数据与评测管线（冻结）

按数据版本排列。v0.1 → v0.2 → v0.2.1 → v0.3 → v0.4。

| 脚本 | 用途 |
|---|---|
| `build_repair_pilot_dataset.py` | 构建 repair 数据集 v0.1（165 条） |
| `build_repair_pilot_dataset_v02.py` | v0.2，加自然语言边界增强 |
| `build_repair_pilot_dataset_v021.py` | v0.2.1，改成无泄漏的分组划分（修复"A 数据泄漏"） |
| `run_repair_pilot_eval.py` | repair 数据集的修复前后评测 |
| `run_llm_safety_pilot.py` | 方向 A 的最小 LLM 安全解析 pilot |
| `build_v03_schema_draft_20261116.py` | 生成 v0.3 schema 草案与示例 |
| `build_repair_pilot_a_v03_20261117.py` | 构建 v0.3（1200 条，946/254） |
| `run_repair_pilot_a_v03_pipeline_20261118.py` | v0.3 的确定性修复管线（full 1200） |
| `build_qwen_sft_train_v03_20261119.py` | 从 v0.3 训练集构建 Qwen SFT 数据（946 条） |
| `train_qwen05b_repair_sft_smoke_v03_20261119.py` | Qwen2.5-0.5B-Instruct LoRA SFT 冒烟（100 步） |
| `eval_qwen05b_sft_heldout_v03_20261119.py` | heldout 初评（单次 greedy） |
| `compare_three_methods_heldout_20261120.py` | hard reject、确定性管线、SLM 与两个 hybrid 的对照 |
| `build_qwen_prompt_field_ablation_20261120.py` | 提示字段消融数据 |
| `eval_qwen_ablation_dev_20261120.py` | 消融变体评测 |
| `build_repair_pilot_a_v04_20261120.py` | 构建 v0.4（去捷径字段） |

本组 11 个带日期的脚本都属于冻结件：它们受 `.gitattributes` 的字节级规则保护，实验台账的 `code` 字段按这些文件名引用，其中 `build_repair_pilot_a_v03_20261117.py` 的哈希被 `datasets/repair_pilot_a_v0.3_manifest.sha256` 直接记录。

## SafePlan 线：冻结之后（2026-11-23 至 11-26）

| 脚本 | 用途 |
|---|---|
| `run_postvalidator_eval_20261123.py` | 语义后置校验的评估 |
| `run_slm_error_attribution_20261124.py` | SLM 失败的规则化根因归类，量化 GRPO 的 go/no-go |
| `build_v04_disjoint_dev_20261125.py` | 构建 v0.4 的模板不相交 dev 集 |
| `build_v03heldout254_dev_20261125.py` | 把 v0.3 heldout 254 条转成 v0.4 提示口径 |
| `audit_rejudge_week_20261125.py` | 用统一口径重判全部 SLM 输出（11-25 重新审核） |
| `audit_assignment_v2_20261125.py` | 用 `ASSIGNMENT_REPAIR` v2 复核分配类样本 |
| `audit_expD_rcA_20261125.py` | 实验 D：捷径字段与分布缺口假说的判别 |
| `audit_pv6_label_only_20261125.py` | 评估候选规则 `PV-6` |
| `audit_l0l1_design_basis_20261125.py` | 取证确定性管线在 L0、L1 上恢复为零的原因 |
| `run_direction_pilot.py` | 候选方向 A、B、C 的最小决策 pilot |
| `analyze_alloc_enhanced_20261112.py` | 增强分配 40 集 pilot 的汇总分析 |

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
