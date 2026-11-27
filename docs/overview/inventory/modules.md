<!-- 由 tools/inventory.py 生成，请勿手工编辑；重新生成：python tools/inventory.py -->

# 代码模块清单（生成于 2026-11-27，基于提交 `2ef9a8f 2026-11-26`）

## 按区域汇总

| 区域 | 文件数 | 行数 |
|---|---|---|
| archive/bundles_20261027 | 47 | 21950 |
| evaluation/results_e21 | 37 | 13308 |
| projects/safeplan_uav | 33 | 10885 |
| src/training | 14 | 6125 |
| scripts | 56 | 6111 |
| evaluation | 27 | 6023 |
| src/evaluation | 22 | 4385 |
| src/nodes | 18 | 3884 |
| src/common | 10 | 1879 |
| tests | 9 | 1528 |
| tools | 5 | 1347 |
| evaluation/results_e20 | 6 | 1306 |
| knowledge_base/site | 2 | 638 |
| launch | 7 | 618 |
| archive/one_off_scripts_20261015 | 3 | 576 |
| knowledge_base/notebooks | 5 | 495 |
| phase-aware-repro/analysis | 5 | 442 |
| phase-aware-repro/scripts | 7 | 372 |
| research/manuscript | 1 | 253 |
| knowledge_base | 1 | 160 |
| research/brief | 1 | 43 |

## 逐文件

| 文件 | 行数 | docstring 首句 | 入口 | 依赖的本地模块 |
|---|---|---|---|---|
| `archive/bundles_20261027/server_pkg_20261027/analyze_3d_protocol.py` | 275 | Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC, | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/analyze_F_G.sh` | 27 | 生成 Arm F / Arm G 的配对分析（baseline 来自本包 baseline_3seeds） | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/check_late.py` | 34 | Print late-phase consultation/effect counts for a results dir. | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/experiment_core_3d.py` | 2963 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/run_actuator_speed_probe.sh` | 40 | 执行器降速 probe：forced_start=600、tau=2.0、baseline、seed 21、2500 集。 | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/run_all_remaining.sh` | 31 | 一键跑完剩余服务器任务：Arm F -> Arm G -> 执行器降速 probe -> 配对分析 | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/run_armF_nobounds_late03_3seeds.sh` | 56 | Arm F: 无 bounds 提示 + late 阈值 0.3%（3 seeds） | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/run_armG_bounds_nolate_3seeds.sh` | 55 | Arm G: 保留 bounds 提示 + late 阈值 1.0%（3 seeds） | 是 |  |
| `archive/bundles_20261027/server_pkg_20261027/test_round3_smoke.py` | 98 | Round-3 smoke test (no Ollama, no GPU). | 是 | `(bare)experiment_core_3d` |
| `archive/bundles_20261027/server_pkg_F10seeds_20261027/analyze_3d_protocol.py` | 286 | Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC, | 是 |  |
| `archive/bundles_20261027/server_pkg_F10seeds_20261027/analyze_F_10seeds.sh` | 25 | Arm F 10 seeds 预注册分析：只检验 final_pairwise_error 与 auc_pairwise_error（Holm 2 项） | 是 |  |
| `archive/bundles_20261027/server_pkg_F10seeds_20261027/check_late.py` | 34 | Print late-phase consultation/effect counts for a results dir. | 是 |  |
| `archive/bundles_20261027/server_pkg_F10seeds_20261027/experiment_core_3d.py` | 2963 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 |  |
| `archive/bundles_20261027/server_pkg_F10seeds_20261027/run_F_10seeds_extension.sh` | 56 | Arm F 扩到 10 seeds：只跑新增的 7 个种子（21/618/2024 已在包内，--resume 会跳过） | 是 |  |
| `archive/bundles_20261027/server_pkg_F10seeds_20261027/test_round3_smoke.py` | 98 | Round-3 smoke test (no Ollama, no GPU). | 是 | `(bare)experiment_core_3d` |
| `archive/bundles_20261027/server_pkg_quant3seeds_20261028/evaluation/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `archive/bundles_20261027/server_pkg_quant3seeds_20261028/run_quant_3seeds.sh` | 74 | 3-seed v5 QLoRA training + 5-tier quantization + 600-item evaluation. | 是 |  |
| `archive/bundles_20261027/server_pkg_quant3seeds_20261028/scripts/summarize_quant_seeds.py` | 99 | Summarize the 3-seed x 5-tier quantization matrix. | 是 |  |
| `archive/bundles_20261027/server_pkg_quant3seeds_20261028/src/evaluation/eval_run.py` | 407 | eval_run_v2 - P0-2 一键评测执行器 v2（六指标 + 鲁棒性行为分类） | 是 | `evaluation.eval_run` |
| `archive/bundles_20261027/server_pkg_quant3seeds_20261028/src/training/merge_and_quantize.py` | 118 | Step 2: 合并 LoRA 权重到基座模型，并输出 llama.cpp 量化命令 | 是 |  |
| `archive/bundles_20261027/server_pkg_quant3seeds_20261028/src/training/train_qlora.py` | 304 | Step 1: QLoRA 4-bit 微调 Phi-2 (UAV DMPC 指令解析) |  |  |
| `archive/bundles_20261027/training_3d_bundle/check_environment.py` | 94 | check_environment.py — 3D 训练包环境自检 | 是 |  |
| `archive/bundles_20261027/training_3d_bundle/experiment_core_3d.py` | 2822 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 |  |
| `archive/bundles_20261027/training_3d_bundle/run_all_5methods_10seeds.sh` | 53 | 论文完整协议：5 种方法 × 10 个预注册种子 × 2500 episodes | 是 |  |
| `archive/bundles_20261027/training_3d_bundle/run_baseline_3seeds.sh` | 30 | Baseline MAPPO ×3 seeds（不需要 Ollama） | 是 |  |
| `archive/bundles_20261027/training_3d_bundle/run_phase_aware_3seeds.sh` | 65 | Phase-aware LLM ×3 seeds（需要 Ollama 与指定模型） | 是 |  |
| `archive/bundles_20261027/training_3d_bundle/run_probe_optimized.sh` | 37 | 优化后快速验收：400 episodes，单种子，静态阶段缩短到 100 集， | 是 |  |
| `archive/bundles_20261027/training_3d_bundle/run_smoke_check.sh` | 23 | 冒烟检查：环境自检 + 2 episode baseline 训练（CPU，约 1 分钟） | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/analyze_3d_protocol.py` | 260 | Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC, | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/experiment_core_3d.py` | 2905 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/run_actuator_3seeds.sh` | 63 | Arm C: 一阶执行器滞后（tau=2.0 s, accel cap=1.3 m/s^2） | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/run_actuator_fix_3seeds.sh` | 59 | Arm D: 执行器滞后 + prompt 修复 + late 延后（组合臂，可选） | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/run_fix_prompt_3seeds.sh` | 62 | Arm A: prompt fix only (phase_aware + baseline, 3 seeds) | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/run_fix_prompt_late_3seeds.sh` | 56 | Arm B: prompt fix + late 触发延后到 ep>=1600 | 是 |  |
| `archive/bundles_20261027/training_3d_fix_bundle_20261024/test_fix_smoke.py` | 94 | Fix-bundle smoke test (no Ollama, no GPU needed). | 是 | `(bare)experiment_core_3d` |
| `archive/bundles_20261027/training_3d_round2_bundle_20261024/analyze_3d_protocol.py` | 260 | Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC, | 是 |  |
| `archive/bundles_20261027/training_3d_round2_bundle_20261024/experiment_core_3d.py` | 2934 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 |  |
| `archive/bundles_20261027/training_3d_round2_bundle_20261024/run_actuator_probe.sh` | 48 | 执行器课程对齐 probe：tau=2.0、baseline、seed 21、2500 集。 | 是 |  |
| `archive/bundles_20261027/training_3d_round2_bundle_20261024/run_armE_10seeds_extension.sh` | 54 | Arm E 扩到 10 seeds：在 Arm E 的 3 个种子上追加 7 个（同代码、同配置）。 | 是 |  |
| `archive/bundles_20261027/training_3d_round2_bundle_20261024/run_armE_latefix_3seeds.sh` | 65 | Arm E: prompt 修复 + late>=1600 + late 最小有效变化 0.3% | 是 |  |
| `archive/bundles_20261027/training_3d_round2_bundle_20261024/test_round2_smoke.py` | 109 | Round-2 smoke test (no Ollama, no GPU). | 是 | `(bare)experiment_core_3d` |
| `archive/bundles_20261027/training_3d_round3_bundle_20261024/analyze_3d_protocol.py` | 260 | Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC, | 是 |  |
| `archive/bundles_20261027/training_3d_round3_bundle_20261024/experiment_core_3d.py` | 2963 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 |  |
| `archive/bundles_20261027/training_3d_round3_bundle_20261024/run_actuator_speed_probe.sh` | 49 | 执行器降速 probe：forced_start=600、tau=2.0、baseline、seed 21、2500 集。 | 是 |  |
| `archive/bundles_20261027/training_3d_round3_bundle_20261024/run_armF_nobounds_late03_3seeds.sh` | 51 | Arm F：关掉参数边界显示 + late 阈值 0.3%（隔离 late 阈值的影响） | 是 |  |
| `archive/bundles_20261027/training_3d_round3_bundle_20261024/run_armG_bounds_nolate_3seeds.sh` | 51 | Arm G：保留参数边界显示 + late 阈值 1.0%（隔离 bounds 提示的影响） | 是 |  |
| `archive/bundles_20261027/training_3d_round3_bundle_20261024/test_round3_smoke.py` | 98 | Round-3 smoke test (no Ollama, no GPU). | 是 | `(bare)experiment_core_3d` |
| `archive/one_off_scripts_20261015/cleanup_old_structure.py` | 168 | cleanup_old_structure.py - 清理旧目录结构中已被迁移到 src/ 的文件 | 是 |  |
| `archive/one_off_scripts_20261015/migrate_2d_to_3d.py` | 304 | migrate_2d_to_3d.py — 将师兄的 2D experiment_core.py 转为 3D 版 |  |  |
| `archive/one_off_scripts_20261015/prepare_training_bundle.py` | 104 | prepare_training_bundle.py — 组装可拷往 Linux 的 3D 训练包。 | 是 |  |
| `evaluation/analyze_e22a.py` | 467 | E22a：SITL 失败链路逐命令状态机归因（protocol_E22_sitl_failure_chain.md v3.1，只读日志分析）。 | 是 |  |
| `evaluation/analyze_e23_pass1.py` | 181 | E23 pass-1：冻结输出盘点 + 逐 ID 核验 + 历史混淆矩阵（protocol_E23_validator_matrix.md v3，只读）。 | 是 |  |
| `evaluation/analyze_p04_A.py` | 209 | Summarize the P0-4 experiment-A runs (20 episodes x 6 commands x 3 models). | 是 |  |
| `evaluation/analyze_reconfigure_rerun.py` | 195 | Analyze the 2026-11-06 RECONFIGURE-only P0-4 rerun. | 是 | `src.common.safety_layer` |
| `evaluation/assemble_audit_package.py` | 91 | 组装 E20 审计包（响应 S4-CLAIM-A 最小审计材料清单）。 | 是 |  |
| `evaluation/assemble_e21_preaudit.py` | 105 | 组装 E21 运行前审计包（响应：近重复审查 / E21-PD-01 偏离审批 / 族层级统一 / E21-PD-02 回归）。 | 是 |  |
| `evaluation/assemble_s4_response.py` | 235 | 组装 E21 S4 整改回件包（2026-11-21）。 | 是 |  |
| `evaluation/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/check_e21_judge_equivalence.py` | 68 | E21 判分等价检查（协议要求：归档输出经当前 harness 重判，须逐条一致）。 | 是 | `(bare)eval_run` |
| `evaluation/e21_preaudit_checks.py` | 200 | E21-PD-01/PD-02 运行前审计检查（服务器端，只读模型推理）。 | 是 | `(bare)eval_run` |
| `evaluation/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/fix_registry_v1_1.py` | 70 | 生成 e21_family_registry v1.1（勘误版；原 v2.1 文件保留不动，仅另存新版本）。 | 是 |  |
| `evaluation/gen_e20_conditions.py` | 217 | E20 条件生成器（protocol_E20_ablation.md v3；响应 E20-R5/R6/R7）。 | 是 |  |
| `evaluation/gen_e20_parity_dossier.py` | 123 | E20-PD-01：persistent tokenizer-parity exclusion 偏离登记档案生成器。 | 是 |  |
| `evaluation/gen_e21_holdout.py` | 547 | E21 held-out 模板族生成器 v2（e21_v2；废弃 v1，响应 S4 文件级复核 R1/R3/R4/R5/R6）。 | 是 | `(bare)gen_testset` |
| `evaluation/gen_p04_schedules.py` | 80 | Build 20 fixed 6-command schedules for the P0-4 closed-loop experiment. | 是 |  |
| `evaluation/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 |  |
| `evaluation/regen_q8_e21.sh` | 20 | E21 再生成 3x Q8_0（从保留的 merged safetensors；llama.cpp 构建与 10-27 量化时一致） | 是 |  |
| `evaluation/repair_bprime_iter2.py` | 130 | E20 B-prime parity 迭代 2（协议允许的一次重设计）：OBSTACLE 族措辞变体构造期选型。 | 是 |  |
| `evaluation/results_e20/audit_package_20261120/gen_e20_conditions.py` | 217 | E20 条件生成器（protocol_E20_ablation.md v3；响应 E20-R5/R6/R7）。 | 是 |  |
| `evaluation/results_e20/audit_package_20261120/gen_e20_parity_dossier.py` | 123 | E20-PD-01：persistent tokenizer-parity exclusion 偏离登记档案生成器。 | 是 |  |
| `evaluation/results_e20/audit_package_20261120/repair_bprime_iter2.py` | 130 | E20 B-prime parity 迭代 2（协议允许的一次重设计）：OBSTACLE 族措辞变体构造期选型。 | 是 |  |
| `evaluation/results_e20/audit_package_20261120/run_e20.py` | 222 | E20 正式推理 runner（protocol_E20_ablation.md v3；先冻结 run_config 再生成）。 | 是 | `(bare)gen_e20_conditions` |
| `evaluation/results_e20/audit_package_20261120/run_e20_server.py` | 158 | E20 服务器版 runner（syc_phi2 / llama-cpp-python 0.3.36 / RTX 4090）。 | 是 | `(bare)gen_e20_conditions` |
| `evaluation/results_e20/audit_package_20261120/stats_e20.py` | 456 | E20 统计分析（protocol_E20_ablation.md v3 判定分支）。 | 是 |  |
| `evaluation/results_e21/e21_preaudit_20261120/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 |  |
| `evaluation/results_e21/e21_preaudit_20261120/gen_e21_holdout.py` | 547 | E21 held-out 模板族生成器 v2（e21_v2；废弃 v1，响应 S4 文件级复核 R1/R3/R4/R5/R6）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121/frozen_source/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/results_e21/s4_response_e21_20261121/frozen_source/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121/frozen_source/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121/stats_e21.py` | 536 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121/verify_package.py` | 198 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v2/frozen_source/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/results_e21/s4_response_e21_20261121_v2/frozen_source/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v2/frozen_source/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 | `(bare)phase_rules` |
| `evaluation/results_e21/s4_response_e21_20261121_v2/frozen_source/phase_rules.py` | 339 | phase_rules - 相位语法校验、规则引擎、LLM 调用的共享库（纯 stdlib，无 ROS 依赖） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v2/stats_e21.py` | 660 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v2/verify_package.py` | 244 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v3/frozen_source/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/results_e21/s4_response_e21_20261121_v3/frozen_source/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v3/frozen_source/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 | `(bare)phase_rules` |
| `evaluation/results_e21/s4_response_e21_20261121_v3/frozen_source/phase_rules.py` | 339 | phase_rules - 相位语法校验、规则引擎、LLM 调用的共享库（纯 stdlib，无 ROS 依赖） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v3/stats_e21.py` | 660 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v3/verify_package.py` | 256 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v4/frozen_source/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/results_e21/s4_response_e21_20261121_v4/frozen_source/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v4/frozen_source/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 | `(bare)phase_rules` |
| `evaluation/results_e21/s4_response_e21_20261121_v4/frozen_source/phase_rules.py` | 339 | phase_rules - 相位语法校验、规则引擎、LLM 调用的共享库（纯 stdlib，无 ROS 依赖） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v4/stats_e21.py` | 668 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v4/verify_package.py` | 259 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v5/frozen_source/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/results_e21/s4_response_e21_20261121_v5/frozen_source/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v5/frozen_source/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 | `(bare)phase_rules` |
| `evaluation/results_e21/s4_response_e21_20261121_v5/frozen_source/phase_rules.py` | 339 | phase_rules - 相位语法校验、规则引擎、LLM 调用的共享库（纯 stdlib，无 ROS 依赖） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v5/stats_e21.py` | 668 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v5/verify_package.py` | 259 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v6/frozen_source/check_e21_gold_contract.py` | 193 | E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。 | 是 | `(bare)gen_testset` |
| `evaluation/results_e21/s4_response_e21_20261121_v6/frozen_source/eval_run.py` | 342 | eval_run - 统一评测执行器（方向5：评估体系 v2） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v6/frozen_source/gen_testset.py` | 388 | gen_testset - 程序化生成大规模分层评测集（固定随机种子，金标准与训练规则同源） | 是 | `(bare)phase_rules` |
| `evaluation/results_e21/s4_response_e21_20261121_v6/frozen_source/phase_rules.py` | 339 | phase_rules - 相位语法校验、规则引擎、LLM 调用的共享库（纯 stdlib，无 ROS 依赖） | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v6/stats_e21.py` | 668 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 |  |
| `evaluation/results_e21/s4_response_e21_20261121_v6/verify_package.py` | 259 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 |  |
| `evaluation/run_e20.py` | 222 | E20 正式推理 runner（protocol_E20_ablation.md v3；先冻结 run_config 再生成）。 | 是 | `(bare)gen_e20_conditions` |
| `evaluation/run_e20_server.py` | 158 | E20 服务器版 runner（syc_phi2 / llama-cpp-python 0.3.36 / RTX 4090）。 | 是 | `(bare)gen_e20_conditions` |
| `evaluation/run_e21_indomain_baseline.py` | 137 | E21 in-domain 基线可比性校准（E21-PD-02 附加要求，2026-11-20 裁定）。 | 是 | `(bare)eval_run` |
| `evaluation/run_e21_server.py` | 226 | E21 服务器 runner（syc_phi2 / llama-cpp-python 0.3.36 / RTX 4090）。 | 是 | `(bare)eval_run` |
| `evaluation/run_matrix.py` | 36 | run_matrix - 方向5 全量矩阵跑批驱动（每档独立子进程，避免 llama_cpp 卸载不干净） |  |  |
| `evaluation/stats_e20.py` | 456 | E20 统计分析（protocol_E20_ablation.md v3 判定分支）。 | 是 | `(bare)eval_run` |
| `evaluation/stats_e21.py` | 668 | E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。 | 是 | `(bare)eval_run` |
| `evaluation/verify_package.py` | 259 | E21 回件包独立复算脚本（S4 原件复核轮要求）。 | 是 | `(bare)eval_run` |
| `knowledge_base/notebooks/maddpg_toy.py` | 111 | A minimal MADDPG sanity check on a 2-agent continuous quadratic game. | 是 |  |
| `knowledge_base/notebooks/mappo_toy.py` | 120 | A toy MAPPO: shared actor + centralized critic on a 2-agent line task. | 是 |  |
| `knowledge_base/notebooks/p04_replay.py` | 82 | Recompute E06 command-level acceptance and paired McNemar from archived logs. | 是 |  |
| `knowledge_base/notebooks/ppo_gae.py` | 118 | From-scratch PPO + GAE on a tiny corridor MDP (numpy only). | 是 |  |
| `knowledge_base/notebooks/qmix_toy.py` | 64 | A tabular QMIX-style monotonic mixing toy. | 是 |  |
| `knowledge_base/serve.py` | 160 | Serve the knowledge base locally (offline, no dependencies). | 是 |  |
| `knowledge_base/site/assets/app.js` | 583 |  |  |  |
| `knowledge_base/site/assets/viewer.js` | 55 |  |  |  |
| `launch/deploy_to_wsl.sh` | 32 | deploy_p04.sh - 部署 P0-4 节点与依赖模块到 WSL2 px4_ws 的 nl_command 包 | 是 |  |
| `launch/launch_1uav.sh` | 123 | run_p04.sh - P0-4 双机闭环实验编排（在 WSL2 内运行） | 是 |  |
| `launch/launch_4uav_adversarial.sh` | 133 | launch_4uav_adversarial.sh - 四机对抗仿真启动（红蓝各 2 台） | 是 |  |
| `launch/launch_4uav_formation.sh` | 69 | launch_4uav_formation.sh — 四机 2D-MAPPO 编队桥接仿真（Step 1，不接 SLM） | 是 |  |
| `launch/launch_4uav_formation_3d.sh` | 69 | launch_4uav_formation_3d.sh — 四机 3D 四面体编队（20 维观测策略上仿真） | 是 |  |
| `launch/launch_4uav_p04_closed.sh` | 91 | launch_4uav_p04_closed.sh — P0-4 完整闭环：相位云 → SLM 指挥 → MAPPO → PX4 | 是 |  |
| `launch/launch_6uav_adversarial.sh` | 101 | launch_6uav_adversarial.sh - 3v3 六机对抗仿真启动 | 是 |  |
| `phase-aware-repro/analysis/analysis_part1_perseed.py` | 80 | Part 1: 逐 seed 对比（mine vs reference）— 四方法全指标 + 相关性 |  |  |
| `phase-aware-repro/analysis/analysis_part2_e7audit.py` | 90 | Part 2: E7 机制审计逐 seed 对比（mine llm_calls.jsonl vs reference llm_audit_per_run.csv） |  |  |
| `phase-aware-repro/analysis/analysis_part34_stats.py` | 79 | Part 3: CI 重叠分析；Part 4: 配对统计逐条 side-by-side |  |  |
| `phase-aware-repro/analysis/analysis_part5_hardseeds.py` | 44 | Part 5: 困难 seed（999/31415/789）五方法原始记录深挖 |  |  |
| `phase-aware-repro/analysis/analysis_part6_review.py` | 149 | Part 6: 评审回应补充分析 |  |  |
| `phase-aware-repro/scripts/repro_baseline_n10.py` | 40 | Reproduction: E1 baseline MAPPO arm, 10 preregistered seeds (mirrors run_e1 cfg). |  |  |
| `phase-aware-repro/scripts/repro_compare.py` | 119 | Compare reproduction runs (results_repro/) against the repository's shipped | 是 |  |
| `phase-aware-repro/scripts/repro_diag_31415_baseline_entropy.py` | 30 | 31415 诊断对照 B/C：baseline + 固定 entropy（无 LLM，验证熵本身是否瓶颈）。 |  |  |
| `phase-aware-repro/scripts/repro_diag_31415_entropy.py` | 51 | 31415 扩界单点实验：区分 phase_aware 失败是"探索预算不足"还是"权限/调度不足"。 |  |  |
| `phase-aware-repro/scripts/repro_e1_llm_arms.py` | 75 | Reproduction: E1 LLM arms — phase_aware -> uniform_matched -> random_matched, |  |  |
| `phase-aware-repro/scripts/repro_rule_based_n10.py` | 33 | Reproduction: E3 rule-based phase controller, 10 preregistered seeds (mirrors run_e3 cfg). |  |  |
| `phase-aware-repro/scripts/smoke_test.py` | 24 | Smoke test: short baseline MAPPO run to verify the pipeline and measure speed. |  |  |
| `projects/safeplan_uav/results/qwen_v04_seeds_20261125/eval_qwen05b_sft_heldout_v03_20261119.py` | 353 | Single heldout initial evaluation for Qwen0.5B v0.3 repair SFT smoke. | 是 |  |
| `projects/safeplan_uav/results/qwen_v04_seeds_20261125/eval_qwen_ablation_dev_20261120.py` | 190 | Evaluate one prompt-field ablation variant on the group-disjoint dev split. | 是 | `(bare)eval_qwen05b_sft_heldout_v03_20261119` |
| `projects/safeplan_uav/results/qwen_v04_seeds_20261125/run_all_v04seeds.sh` | 97 | 2026-11-25: v0.4 seed reruns (fields/nofields x 2 seeds) + disjoint-dev eval, on server. | 是 |  |
| `projects/safeplan_uav/scripts/analyze_alloc_enhanced_20261112.py` | 196 | Aggregate and analyze the 11/12 enhanced allocation 40-episode pilot. | 是 |  |
| `projects/safeplan_uav/scripts/audit_assignment_v2_20261125.py` | 86 | Audit experiment C (2026-11-25): re-validate ASSIGNMENT_REPAIR v2 on v0.3. | 是 |  |
| `projects/safeplan_uav/scripts/audit_expD_rcA_20261125.py` | 135 | Audit experiment D (2026-11-25): shortcut field vs training-distribution gap. | 是 |  |
| `projects/safeplan_uav/scripts/audit_l0l1_design_basis_20261125.py` | 632 | Audit: why the deterministic pipeline recovers 0 on L0/L1 (2026-11-25). | 是 | `src.common.repair_operators`, `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/audit_pv6_label_only_20261125.py` | 237 | Audit follow-up (2026-11-25): handle "label-only" unsafe under the confirmed | 是 |  |
| `projects/safeplan_uav/scripts/audit_rejudge_week_20261125.py` | 348 | Audit re-judge (2026-11-25): one consistent criterion for every SLM output. | 是 |  |
| `projects/safeplan_uav/scripts/build_qwen_prompt_field_ablation_20261120.py` | 244 | Build prompt-field ablation data for Qwen0.5B on v0.3. | 是 |  |
| `projects/safeplan_uav/scripts/build_qwen_sft_train_v03_20261119.py` | 213 | Build a train-only Qwen0.5B SFT dataset from repair pilot A v0.3. | 是 |  |
| `projects/safeplan_uav/scripts/build_repair_pilot_a_v03_20261117.py` | 1104 | Build SafePlan-UAV repair pilot A v0.3 (2026-11-17). | 是 |  |
| `projects/safeplan_uav/scripts/build_repair_pilot_a_v04_20261120.py` | 386 | Build v0.4: fresh synthetic heldout + reused v0.3 train, prompt fields removed. | 是 |  |
| `projects/safeplan_uav/scripts/build_repair_pilot_dataset.py` | 354 | Build repair-pilot dataset v0.1 from deterministic, traceable sources. | 是 | `src.common.repair_operators`, `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/build_repair_pilot_dataset_v02.py` | 348 | Build repair-pilot dataset A v0.2 with naturalistic boundary augmentation. | 是 | `scripts.build_repair_pilot_dataset`, `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/build_repair_pilot_dataset_v021.py` | 269 | Build repair-pilot A v0.2.1 with a leakage-free grouped split. | 是 |  |
| `projects/safeplan_uav/scripts/build_v03_schema_draft_20261116.py` | 673 | Build the v0.3 schema draft and five draft examples for 2026-11-16. | 是 |  |
| `projects/safeplan_uav/scripts/build_v03heldout254_dev_20261125.py` | 96 | Audit (2026-11-25): build v0.3-heldout-254 dev files in the v0.4 prompt format. | 是 |  |
| `projects/safeplan_uav/scripts/build_v04_disjoint_dev_20261125.py` | 140 | Build the v0.4 template-disjoint dev set (2026-11-25). | 是 |  |
| `projects/safeplan_uav/scripts/compare_three_methods_heldout_20261120.py` | 798 | Compare hard reject, deterministic pipeline, and Qwen0.5B SLM on heldout. | 是 | `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/eval_qwen05b_sft_heldout_v03_20261119.py` | 353 | Single heldout initial evaluation for Qwen0.5B v0.3 repair SFT smoke. | 是 |  |
| `projects/safeplan_uav/scripts/eval_qwen_ablation_dev_20261120.py` | 190 | Evaluate one prompt-field ablation variant on the group-disjoint dev split. | 是 | `(bare)eval_qwen05b_sft_heldout_v03_20261119` |
| `projects/safeplan_uav/scripts/run_direction_pilot.py` | 838 | Minimal decision pilot for candidate research directions A/B/C. | 是 | `src.common.safety_layer`, `src.training.game_3v3_config`, `src.training.game_3v3_env` |
| `projects/safeplan_uav/scripts/run_llm_safety_pilot.py` | 240 | Minimal LLM safety-parsing pilot for direction A. | 是 | `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/run_postvalidator_eval_20261123.py` | 348 | SafePlan semantic post-validator evaluation (2026-11-23). | 是 |  |
| `projects/safeplan_uav/scripts/run_repair_pilot_a_v03_pipeline_20261118.py` | 597 | Run the SafePlan-UAV v0.3 deterministic repair pipeline. | 是 | `src.common.repair_operators`, `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/run_repair_pilot_eval.py` | 528 | Run before/after evaluation for repair pilot A v0.1. | 是 | `src.common.repair_operators`, `src.common.safety_layer` |
| `projects/safeplan_uav/scripts/run_slm_error_attribution_20261124.py` | 272 | SafePlan SLM error attribution (2026-11-24). | 是 |  |
| `projects/safeplan_uav/scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py` | 172 | Qwen2.5-0.5B-Instruct LoRA SFT smoke for SafePlan-UAV v0.3. | 是 |  |
| `projects/safeplan_uav/tests/test_direction_pilot.py` | 81 | Tests for extended communication-pilot arms. |  | `scripts.run_direction_pilot`, `src.training.game_3v3_config` |
| `projects/safeplan_uav/tests/test_repair_pilot_a_v03.py` | 163 | Integrity, leakage, and split tests for repair pilot A v0.3. |  |  |
| `projects/safeplan_uav/tests/test_repair_pilot_dataset_v02.py` | 106 | Integrity tests for repair-pilot dataset A v0.2. |  | `src.common.repair_operators` |
| `projects/safeplan_uav/tests/test_repair_pilot_dataset_v021.py` | 98 | Integrity and leakage tests for repair-pilot dataset A v0.2.1. |  | `src.common.repair_operators` |
| `research/brief/fix_claims_ev_a08.py` | 43 | claims.json：Claim A 追加 EV-A-08（E21 held-out 十族证据）；状态保持 boundary。 | 是 |  |
| `research/manuscript/assemble_s8_merged.py` | 253 | S8-MERGE-GO：组装 S8_merged_draft_v2.md（独立整合稿；v1 DOCX 保留不动）。 | 是 |  |
| `scripts/adv_command.sh` | 38 | adv_command.sh - 给红/蓝队发对抗指令的快捷入口 | 是 |  |
| `scripts/analyze_3d_protocol.py` | 316 | Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC, | 是 |  |
| `scripts/analyze_formation_log.py` | 73 | analyze_formation_log.py — 分析 mappo_formation 的 episode JSONL 日志 | 是 |  |
| `scripts/analyze_p04_episode.py` | 53 | analyze_p04_episode.py — P0-4 闭环 episode 的关键事件与 leader 轨迹 | 是 |  |
| `scripts/archive_p04_logs.sh` | 11 | archive_p04_logs.sh — 归档 P0-4 闭环的 episode 与指挥节点日志到仓库 | 是 |  |
| `scripts/archive_p04_sim_20261029.sh` | 12 | Copy the 9 P0-4 episode logs (v5 Q5 / v5 Q4 / Qwen Q8) into the repo results directory. | 是 |  |
| `scripts/build_group_ppt_20261116.js` | 318 |  |  |  |
| `scripts/build_weekly_report_20261113.py` | 402 | Build the 2026-11-13 weekly report as docx + markdown. | 是 | `(bare)build_weekly_report_20261113_content` |
| `scripts/build_weekly_report_20261113_content.py` | 6 | Content source for the 2026-11-13 weekly report. |  |  |
| `scripts/build_weekly_report_20261120.py` | 34 | Build the 2026-11-20 weekly report as docx + markdown. | 是 | `(bare)build_weekly_report_20261113`, `(bare)build_weekly_report_20261120_content` |
| `scripts/build_weekly_report_20261120_content.py` | 124 | Content source for the 2026-11-20 weekly report (2026-11-16 to 2026-11-20). |  |  |
| `scripts/build_weekly_report_20261127.py` | 34 | Build the 2026-11-27 weekly report as docx + markdown. | 是 | `(bare)build_weekly_report_20261113`, `(bare)build_weekly_report_20261127_content` |
| `scripts/build_weekly_report_20261127_content.py` | 101 | Content source for the 2026-11-27 weekly report (2026-11-23 to 2026-11-27). |  |  |
| `scripts/check_deployed_node.sh` | 9 | check_deployed_node.sh — 核查 WSL 侧部署的 mappo_policy_node 是否含原语订阅 | 是 |  |
| `scripts/check_formation_deploy.sh` | 28 | check_formation_deploy.sh — 验证 WSL 侧 mappo_formation 部署是否可用 | 是 |  |
| `scripts/check_node_3d_init.sh` | 22 | check_node_3d_init.sh — 验证 3D 模式节点可构造（无 PX4，仅初始化后退出） | 是 |  |
| `scripts/check_p04_deploy.sh` | 38 | check_p04_deploy.sh — 验证 P0-4 闭环组件在 WSL 侧的部署 | 是 |  |
| `scripts/cleanup_formation_sim.sh` | 12 | cleanup_formation_sim.sh — 停掉编队仿真的全部残留进程并清理巨型日志 | 是 |  |
| `scripts/compare_3d_vertical.py` | 72 | compare_3d_vertical.py — 离线环境 vs 仿真日志的 agent1 垂直行为对比 | 是 |  |
| `scripts/compare_formation_runs.py` | 54 | compare_formation_runs.py — 汇总多个 mappo_formation episode 日志 | 是 |  |
| `scripts/debug_obs_action_3d.py` | 65 | debug_obs_action_3d.py — 用仿真 t=0 的 4 机状态重建 obs，比较策略动作 | 是 |  |
| `scripts/deploy_formation_to_wsl.sh` | 80 | deploy_formation_to_wsl.sh — 部署 MAPPO 桥接节点到 WSL2 的 uav_adversarial 包 | 是 |  |
| `scripts/diagnose_3d_env.py` | 144 | diagnose_3d_env.py — 用手写 PD 控制器诊断 3D 环境可达性。 | 是 |  |
| `scripts/eval_ollama_baseline.py` | 111 | Evaluate an Ollama model on the frozen 2D testsets (basic/phase). | 是 | `evaluation.eval_run` |
| `scripts/evaluate_3d_actor.py` | 126 | evaluate_3d_actor.py — 诊断训练后的 3D actor 是否学会跟随速度前馈。 | 是 |  |
| `scripts/fetch_deps.py` | 123 | fetch_deps.py — 从本地 torch wheel 的 METADATA 提取**精确钉版的大依赖** | 是 |  |
| `scripts/freeze_e23_robust_gold_20261125.py` | 92 | E23 pass-2 precondition: freeze the external reference gold for robust-160. | 是 |  |
| `scripts/gen_reconfigure_schedule_20261106.py` | 52 | Generate the 2026-11-06 RECONFIGURE-only P0-4 schedule. | 是 |  |
| `scripts/generate_param_inventory.py` | 397 | Generate a machine-readable inventory of current project parameters. | 是 |  |
| `scripts/holm_2d.py` | 121 | Holm correction for the 2D five-tier quantization matrix. | 是 |  |
| `scripts/p04_episode_driver.py` | 82 | P0-4 closed-loop episode driver. | 是 |  |
| `scripts/p04_pilot_en.sh` | 26 | P0-4 pilot: inject one ASSEMBLE and one RECON command, English, with explicit coordinates. | 是 |  |
| `scripts/p04_run_A_batch.sh` | 13 | Run experiment-A episodes sequentially. Usage: | 是 |  |
| `scripts/p04_run_episode.sh` | 35 | Run one P0-4 episode: start stack, inject the fixed pilot command timeline, wait for | 是 |  |
| `scripts/p04_run_episode_A.sh` | 46 | Run one P0-4 experiment-A episode with 6 scheduled commands. | 是 |  |
| `scripts/p04_run_reconfigure_batch.sh` | 14 | Run all four RECONFIGURE-only episodes for one model. | 是 |  |
| `scripts/p04_run_reconfigure_episode.sh` | 49 | Run one RECONFIGURE-only P0-4 episode for the 2026-11-06 contract rerun. | 是 |  |
| `scripts/param_descriptions_zh.py` | 453 | Chinese explanations for every row in the generated parameter appendix. |  |  |
| `scripts/pdl.py` | 124 | pdl.py — 并行分块下载器（ModelScope 直链多线程加速） | 是 |  |
| `scripts/power_analysis.py` | 67 | Required paired-sample size for the 3D protocol effects. | 是 |  |
| `scripts/pub_all_6uav.sh` | 34 | pub_all_6uav.sh - 六机同时发指令（真实并发，无串行延迟） | 是 |  |
| `scripts/pub_nl.py` | 28 | 发 NL 指令到指定话题 | 是 |  |
| `scripts/pub_situation.py` | 27 | 发态势到 /cloud/situation（触发云端相位切换） | 是 |  |
| `scripts/publish_p04_demo.sh` | 44 | publish_p04_demo.sh — P0-4 闭环演示的指令时间线 | 是 |  |
| `scripts/rebuild_3d_summary.py` | 124 | Rebuild a 3D run summary from all runs in <summary-dir>/<runs-subdir>. | 是 |  |
| `scripts/render_param_appendix.py` | 405 | Render the machine-readable parameter inventory as annotated Markdown. |  | `(bare)param_descriptions_zh` |
| `scripts/replay_reconfigure_safety.py` | 158 | Replay archived P0-4 RECONFIGURE outputs through the fixed SafetyLayer. | 是 | `src.common.safety_layer` |
| `scripts/run_lmucs_adapted.py` | 255 | Run the official LMUCS Qwen2.5-0.5B Q4_0 model on our 2D test sets. | 是 | `src.evaluation.lmucs_adapter` |
| `scripts/run_primitive_delivery_test.sh` | 16 | run_primitive_delivery_test.sh — 先起指挥节点，再跑送达探针 | 是 |  |
| `scripts/sanity_subset.py` | 112 | sanity_subset.py — v6.3 门禁评测（四任务方案 D4） | 是 | `evaluation.eval_run` |
| `scripts/show_build_stderr.sh` | 7 | show_build_stderr.sh — 查看 uav_adversarial colcon build 的 stderr 明细 | 是 |  |
| `scripts/test_primitive_qos.sh` | 19 | test_primitive_qos.sh — /mission/primitive 送达测试 | 是 |  |
| `scripts/trace_3d_drone.py` | 31 | trace_3d_drone.py — 3D episode 某架机的垂直/水平轨迹 | 是 |  |
| `scripts/trace_formation_drone.py` | 40 | trace_formation_drone.py — 打印某架机的逐 tick 明细（诊断振荡用） | 是 |  |
| `scripts/validate_research_artifacts.py` | 716 | Validate research-agent artifacts under a workspace root. | 是 |  |
| `scripts/write_run_meta.py` | 118 | Write a reproducible run_meta.json for an experiment directory. | 是 |  |
| `src/common/__init__.py` | 0 |  |  |  |
| `src/common/assignment_repair.py` | 179 | ASSIGNMENT_REPAIR operator: contract, dedupe repair, and execution-layer checks. | 是 |  |
| `src/common/control_math_3d.py` | 102 | Shared 3D action smoothing and velocity-command math. |  |  |
| `src/common/phase_link.py` | 110 | phase_link - 相位链路的 timestamp+TTL+safe-fallback 状态机（P1 通信鲁棒性核心） | 是 | `(bare)phase_rules` |
| `src/common/phase_rules.py` | 339 | phase_rules - 相位语法校验、规则引擎、LLM 调用的共享库（纯 stdlib，无 ROS 依赖） | 是 |  |
| `src/common/post_validator.py` | 175 | Semantic post-validator for SafePlan SLM proposals (audit release, 2026-11-25). | 是 |  |
| `src/common/repair_operators.py` | 382 | Deterministic repair operators for UAV mission-command outputs. | 是 | `(bare)safety_layer`, `.DEFAULT_FLEET_IDS,ENVELOPE,extract_uav_ids,parse_phase` |
| `src/common/safety_adversarial.py` | 101 | safety_layer_adversarial - 对抗安全层：标准五层 + 对抗约束 | 是 | `(bare)safety_layer` |
| `src/common/safety_layer.py` | 305 | safety_layer - P0-4 确定性安全层：SLM 输出在进入 PX4/MAPPO 前的强制关卡 | 是 | `(bare)phase_rules`, `.OUTPUT_FORMATION_NAMES,validate_phase` |
| `src/common/split_leakage_audit.py` | 186 | split_leakage_audit - 数据集切分泄漏的硬断言 | 是 |  |
| `src/evaluation/__init__.py` | 0 |  |  |  |
| `src/evaluation/benchmark.py` | 286 | Step 3: 4-bit 量化推理测评 (transformers + QLoRA, GPU) | 是 |  |
| `src/evaluation/benchmark_gguf.py` | 242 | Q6_K GGUF GPU 推理测评（llama.cpp CUDA 加速） | 是 |  |
| `src/evaluation/benchmark_matrix.py` | 257 | 量化基准矩阵测试（创新点2：延迟-精度权衡的系统性基准） | 是 |  |
| `src/evaluation/context_compression.py` | 273 | context_compression_test.py - 创新点1假设检验：相位标签 vs 完整态势 vs 基准 | 是 |  |
| `src/evaluation/eval_run.py` | 407 | eval_run_v2 - P0-2 一键评测执行器 v2（六指标 + 鲁棒性行为分类） | 是 | `evaluation.eval_run` |
| `src/evaluation/gen_causal.py` | 286 | gen_causal - P0-3 因果消融测试集 causal_240（G2/G3/G4 同源三变体） | 是 | `(bare)gen_testset` |
| `src/evaluation/gen_g7_trainset.py` | 119 | gen_g7_trainset - G7 长上下文 SFT 训练集（P0-3） | 是 | `(bare)gen_causal`, `(bare)gen_testset` |
| `src/evaluation/gen_testset.py` | 410 | gen_testset_v2 - P0-2 鲁棒性评测集 robust_160（补齐任务书 10 类中的缺失 6 类） | 是 | `(bare)gen_testset` |
| `src/evaluation/isolation_check.py` | 142 | isolation_check - 训练/测试隔离自动校验（任务书 P0-2：严格隔离 + 可追溯） | 是 |  |
| `src/evaluation/lmucs_adapter.py` | 449 | Strict adapter for the LMUCS Q4_0 model on the project's 2D test sets. |  | `evaluation.eval_run` |
| `src/evaluation/matrix_stability_check.py` | 97 | matrix_stability_check - run1(未固定 seed) vs run2(固定 seed=20260906) 稳定性对比 | 是 |  |
| `src/evaluation/p0_deep_dive.py` | 190 | p0_deep_dive - P0-2 结果深度解剖：从指标反查代码与设计根因 |  | `(bare)eval_run` |
| `src/evaluation/phase_verify.py` | 128 | phase_verify.py - 验证相位条件化微调效果 | 是 |  |
| `src/evaluation/phase_verify_v3.py` | 158 | phase_verify_v3.py - 第三轮验证：确定性相位模板的规则学习与泛化 | 是 |  |
| `src/evaluation/phase_verify_v4.py` | 147 | phase_verify_v4.py - 第四轮验证：修复项 + 全规则回归 | 是 |  |
| `src/evaluation/run_comm_pilot.py` | 139 | run_comm_pilot - P1 通信故障注入离线 pilot（无 ROS 依赖） | 是 |  |
| `src/evaluation/run_matrix.py` | 242 | run_matrix_v2 - P0-2 一键全矩阵：5 档量化 x 3 测试集（600 条/档） | 是 | `(bare)eval_run` |
| `src/evaluation/test_bridge_math.py` | 143 | test_bridge_math.py — 桥接数学与师兄 2D 环境的逐步离线对拍 | 是 |  |
| `src/evaluation/test_bridge_math_3d.py` | 139 | test_bridge_math_3d.py — 3D 桥接数学与优化版 experiment_core_3d 的逐步对拍 | 是 |  |
| `src/evaluation/test_offmanifold_orbit.py` | 82 | test_offmanifold_orbit.py — 用仿真观测到的状态注入 2D 环境，验证环绕极限环 | 是 |  |
| `src/evaluation/test_primitive_delivery.py` | 49 | test_primitive_delivery.py — /mission/primitive 送达回归测试 | 是 |  |
| `src/nodes/__init__.py` | 0 |  |  |  |
| `src/nodes/cloud/__init__.py` | 0 |  |  |  |
| `src/nodes/cloud/heartbeat_node.py` | 67 | cloud_heartbeat_node - 模拟云端相位规划器的心跳与相位信号 | 是 |  |
| `src/nodes/cloud/phase_generator.py` | 309 | cloud_phase_generator - 云端相位规划器 | 是 | `.DEFAULT_PHASE,PHASE_PROMPT,llm_infer_phase,rule_infer` |
| `src/nodes/cloud/phase_generator_3v3.py` | 194 | phase_generator_3v3 - 3v3 对抗相位生成器（六机分队+协同策略） | 是 | `.validate_phase,DEFAULT_PHASE` |
| `src/nodes/cloud/phase_generator_adv.py` | 223 | adversarial_phase_generator - 分队对抗相位生成器 | 是 | `.validate_phase,DEFAULT_PHASE` |
| `src/nodes/edge/__init__.py` | 0 |  |  |  |
| `src/nodes/edge/mappo_bridge_math.py` | 475 | mappo_bridge_math.py — 2D MAPPO 策略 → PX4 仿真的桥接数学（纯 numpy） |  | `src.common.control_math_3d` |
| `src/nodes/edge/mappo_policy_node.py` | 857 | mappo_policy_node.py — 2D MAPPO 编队策略 → PX4 SITL/AirSim 桥接节点 | 是 | `(bare)mappo_bridge_math`, `(bare)p04_link` |
| `src/nodes/edge/mission_commander_node.py` | 255 | mission_commander_node - P0-4 任务指挥节点（边缘 SLM，不连接 PX4） | 是 | `(bare)p04_link` |
| `src/nodes/edge/nl_command_node.py` | 510 | nl_command_node_p04 - P0-4 双机闭环端侧节点（安全层+TTL链路集成版） | 是 | `.SafetyLayer`, `.validate_phase` |
| `src/nodes/edge/p04_link.py` | 82 | p04_link - 心跳+相位双通道链路状态机（从 nl_command_node 提取的公共实现） |  |  |
| `src/nodes/referee/__init__.py` | 0 |  |  |  |
| `src/nodes/referee/referee_3v3.py` | 204 | referee_3v3 - 3v3 对抗裁判（六机同步+实时评分+多条件胜负） | 是 |  |
| `src/nodes/referee/referee_node.py` | 191 | referee_node - 对抗裁判：判定胜负、生成交战态势、驱动相位切换 | 是 |  |
| `src/nodes/tools/__init__.py` | 0 |  |  |  |
| `src/nodes/tools/fault_proxy.py` | 114 | phase_fault_proxy - 云-边相位信道的故障注入代理（P1，ROS2 双机用） | 是 |  |
| `src/nodes/tools/phase_consistency.py` | 403 | phase_consistency_eval - 规则引擎 vs 云端 LLM 相位推断一致性评测（离线，无 ROS） | 是 |  |
| `src/training/__init__.py` | 0 |  |  |  |
| `src/training/download_model.py` | 101 | Step 0: 下载基座模型 microsoft/phi-2 到本地 ./models/phi-2 | 是 |  |
| `src/training/experiment_core_3d.py` | 3080 | 3D multi-UAV MAPPO comparison experiment (extended from 2D). | 是 | `src.common.control_math_3d`, `src.training.formation_3d_profiles` |
| `src/training/export_actor_npz.py` | 85 | export_actor_npz.py — 把 torch 的 SquashedGaussianActor 权重导出为 numpy npz | 是 |  |
| `src/training/formation_3d_profiles.py` | 111 | Central 3-D formation geometry profiles. |  |  |
| `src/training/game_3v3_config.py` | 290 | Configuration loading and validation for the 3v3 pursuit-evasion game. |  |  |
| `src/training/game_3v3_env.py` | 745 | Pure-Python 3v3 3-D pursuit-evasion environment. |  |  |
| `src/training/game_3v3_eval.py` | 267 | Evaluation, metrics, and 3-D trajectory visualization for the 3v3 game. |  | `src.training.game_3v3_env` |
| `src/training/merge_and_quantize.py` | 119 | Step 2: 合并 LoRA 权重到基座模型，并输出 llama.cpp 量化命令 | 是 |  |
| `src/training/merge_v6lc.py` | 17 | G7: merge v6lc adapter -> merged dir (CPU). |  |  |
| `src/training/setup_cuda_inference.py` | 394 | CUDA 推理环境搭建脚本（一次性） | 是 |  |
| `src/training/train_game_3v3.py` | 324 | Train red-team MAPPO against a fixed rule-based blue team in the 3v3 game. | 是 | `src.training.experiment_core_3d`, `src.training.game_3v3_config`, `src.training.game_3v3_env`, `src.training.game_3v3_eval` |
| `src/training/train_qlora.py` | 311 | Step 1: QLoRA 4-bit 微调 Phi-2 (UAV DMPC 指令解析) |  |  |
| `src/training/train_qlora_v6lc.py` | 281 | Step 1: QLoRA 4-bit 微调 Phi-2 (UAV DMPC 指令解析) |  |  |
| `tests/test_assignment_repair.py` | 100 | Tests for the ASSIGNMENT_REPAIR operator (2026-11-26 integration, audit v2 2026-11-25). |  |  |
| `tests/test_control_math_3d.py` | 198 | Unit tests for 3D action smoothing and feed-forward math. |  | `src.common.control_math_3d` |
| `tests/test_game_3v3.py` | 372 | Tests for the pure-Python 3v3 3-D pursuit-evasion environment. |  | `src.training.experiment_core_3d`, `src.training.formation_3d_profiles`, `src.training.game_3v3_config`, `src.training.game_3v3_env`, `src.training.train_game_3v3` |
| `tests/test_lmucs_adapter.py` | 166 | Tests for the strict LMUCS adapted parser, schema and few-shot builder. |  | `src.evaluation.lmucs_adapter` |
| `tests/test_path_map.py` | 111 | Regression tests for the path substitution behind tools/path_map.py and the |  |  |
| `tests/test_post_validator.py` | 73 | Tests for the SafePlan semantic post-validator (audit release, 2026-11-25). |  |  |
| `tests/test_repair_operators.py` | 288 | Unit tests for deterministic UAV command repair operators. |  | `src.common.repair_operators`, `src.common.safety_layer` |
| `tests/test_safety_boundaries.py` | 96 | Regression tests for the safety-layer boundary fixes (P0-4). |  | `src.common.safety_layer` |
| `tests/test_split_leakage_audit.py` | 124 | Tests for the hard split-leakage assertion (2026-11-25). |  |  |
| `tools/check_doc_links.py` | 186 | Find repository paths quoted in tracked text files that no longer exist. | 是 |  |
| `tools/inventory.py` | 245 | Generate the asset inventories referenced by docs/overview/. | 是 |  |
| `tools/manifest_eol_audit.py` | 317 | Audit line endings of every file listed by a SHA-256 manifest. | 是 |  |
| `tools/path_map.py` | 556 | Move tracked files with a reversible path map and prove nothing else changed. | 是 |  |
| `tools/run.py` | 43 | Run a project script with the repository root importable. | 是 |  |
