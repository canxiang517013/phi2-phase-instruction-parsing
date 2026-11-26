# 阶段 3a：SafePlan-UAV 线归位的路径映射（待审阅）
> 状态：**计划，尚未执行**（2026-11-26）。本文件是关口 B 的审阅材料。机器可读的版本在同目录的 `stage3a_safeplan.map.json`，移动清单是 `stage3a_safeplan.moves.json`。
共映射 **439 个文件**，分成 **111 个移动单元**（整目录移动的算一个单元），目标位置没有冲突。文件名一律不变，只是换目录。

## 按类别汇总

| 类别 | 文件数 | 从 | 到 |
|---|---|---|---|
| 科研工作区 | 27 | `research_safeplan/` | `projects/safeplan_uav/research/` |
| 数据集 | 34 | `datasets/` | `projects/safeplan_uav/datasets/` |
| 评测产物 | 75 | `evaluation/` | `projects/safeplan_uav/evaluation/` |
| 运行产物 | 243 | `results/` | `projects/safeplan_uav/results/` |
| 脚本 | 26 | `scripts/` | `projects/safeplan_uav/scripts/` |
| 测试 | 4 | `tests/` | `projects/safeplan_uav/tests/` |
| 文档 | 30 | `docs/` | `projects/safeplan_uav/docs/` |

## 移动方式
整目录移动的单元保留目录内的全部文件和子目录；单个文件移动的只列文件。

### 科研工作区（1 个单元，27 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `research_safeplan` | `research` | 27 |

### 数据集（17 个单元，34 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `datasets/audit_week_20261125` | `datasets/audit_week_20261125` | 3 |
| `datasets/qwen05b_repair_sft_train_v03_20261119.jsonl` | `datasets/qwen05b_repair_sft_train_v03_20261119.jsonl` |  |
| `datasets/qwen05b_repair_sft_train_v03_20261119_summary.json` | `datasets/qwen05b_repair_sft_train_v03_20261119_summary.json` |  |
| `datasets/qwen05b_v04_sft_20261120` | `datasets/qwen05b_v04_sft_20261120` | 6 |
| `datasets/qwen05b_v04_sft_20261125` | `datasets/qwen05b_v04_sft_20261125` | 4 |
| `datasets/qwen_ablation_prompt_fields_20261120` | `datasets/qwen_ablation_prompt_fields_20261120` | 8 |
| `datasets/repair_pilot_a_v0.1.jsonl` | `datasets/repair_pilot_a_v0.1.jsonl` |  |
| `datasets/repair_pilot_a_v0.2.1.jsonl` | `datasets/repair_pilot_a_v0.2.1.jsonl` |  |
| `datasets/repair_pilot_a_v0.2.jsonl` | `datasets/repair_pilot_a_v0.2.jsonl` |  |
| `datasets/repair_pilot_a_v0.3.jsonl` | `datasets/repair_pilot_a_v0.3.jsonl` |  |
| `datasets/repair_pilot_a_v0.3_examples_draft.jsonl` | `datasets/repair_pilot_a_v0.3_examples_draft.jsonl` |  |
| `datasets/repair_pilot_a_v0.3_manifest.sha256` | `datasets/repair_pilot_a_v0.3_manifest.sha256` |  |
| `datasets/repair_pilot_a_v0.3_schema_draft.json` | `datasets/repair_pilot_a_v0.3_schema_draft.json` |  |
| `datasets/repair_pilot_a_v0.3_summary.json` | `datasets/repair_pilot_a_v0.3_summary.json` |  |
| `datasets/repair_pilot_a_v0.4.jsonl` | `datasets/repair_pilot_a_v0.4.jsonl` |  |
| `datasets/repair_pilot_a_v0.4_manifest.sha256` | `datasets/repair_pilot_a_v0.4_manifest.sha256` |  |
| `datasets/repair_pilot_a_v0.4_schema.json` | `datasets/repair_pilot_a_v0.4_schema.json` |  |

### 评测产物（13 个单元，75 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `evaluation/audit_l0l1_design_basis_20261125` | `evaluation/audit_l0l1_design_basis_20261125` | 8 |
| `evaluation/audit_week_20261125` | `evaluation/audit_week_20261125` | 9 |
| `evaluation/repair_pilot_a_v0.1_before_after_20261110` | `evaluation/repair_pilot_a_v0.1_before_after_20261110` | 5 |
| `evaluation/repair_pilot_a_v0.1_summary.json` | `evaluation/repair_pilot_a_v0.1_summary.json` |  |
| `evaluation/repair_pilot_a_v0.2.1_policy_check_20261112` | `evaluation/repair_pilot_a_v0.2.1_policy_check_20261112` | 15 |
| `evaluation/repair_pilot_a_v0.2.1_summary.json` | `evaluation/repair_pilot_a_v0.2.1_summary.json` |  |
| `evaluation/repair_pilot_a_v0.2_policy_check_20261112` | `evaluation/repair_pilot_a_v0.2_policy_check_20261112` | 5 |
| `evaluation/repair_pilot_a_v0.2_summary.json` | `evaluation/repair_pilot_a_v0.2_summary.json` |  |
| `evaluation/repair_pilot_a_v0.3_assignment_capability_20261126` | `evaluation/repair_pilot_a_v0.3_assignment_capability_20261126` | 3 |
| `evaluation/repair_pilot_a_v0.3_pipeline_20261118` | `evaluation/repair_pilot_a_v0.3_pipeline_20261118` | 7 |
| `evaluation/repair_pilot_a_v0.3_postvalidator_20261123` | `evaluation/repair_pilot_a_v0.3_postvalidator_20261123` | 5 |
| `evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124` | `evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124` | 5 |
| `evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120` | `evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120` | 10 |

### 运行产物（20 个单元，243 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `results/alloc_enhanced_40_20261112` | `results/alloc_enhanced_40_20261112` | 18 |
| `results/alloc_enhanced_smoke_20261111` | `results/alloc_enhanced_smoke_20261111` | 6 |
| `results/audit_week_20261125` | `results/audit_week_20261125` | 6 |
| `results/comm_factorial_20261111` | `results/comm_factorial_20261111` | 7 |
| `results/comm_pilot_extended_ttl20_20261110` | `results/comm_pilot_extended_ttl20_20261110` | 6 |
| `results/direction_pilot_20261105` | `results/direction_pilot_20261105` | 8 |
| `results/game_3v3_randomized_3seeds_20261120` | `results/game_3v3_randomized_3seeds_20261120` | 23 |
| `results/game_3v3_rule_baseline` | `results/game_3v3_rule_baseline` | 4 |
| `results/game_3v3_smoke` | `results/game_3v3_smoke` | 13 |
| `results/game_3v3_smoke_v2` | `results/game_3v3_smoke_v2` | 13 |
| `results/game_3v3_smoke_v3` | `results/game_3v3_smoke_v3` | 13 |
| `results/game_3v3_train100` | `results/game_3v3_train100` | 19 |
| `results/game_3v3_train20` | `results/game_3v3_train20` | 13 |
| `results/game_3v3_train20_v2` | `results/game_3v3_train20_v2` | 13 |
| `results/llm_safety_full_20261105` | `results/llm_safety_full_20261105` | 3 |
| `results/llm_safety_pilot_qwen_drone_20261105` | `results/llm_safety_pilot_qwen_drone_20261105` | 2 |
| `results/qwen_ablation_prompt_fields_20261120` | `results/qwen_ablation_prompt_fields_20261120` | 24 |
| `results/qwen_sft_v03_20261119` | `results/qwen_sft_v03_20261119` | 7 |
| `results/qwen_v04_20261120` | `results/qwen_v04_20261120` | 14 |
| `results/qwen_v04_seeds_20261125` | `results/qwen_v04_seeds_20261125` | 31 |

### 脚本（26 个单元，26 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `scripts/analyze_alloc_enhanced_20261112.py` | `scripts/analyze_alloc_enhanced_20261112.py` |  |
| `scripts/audit_assignment_v2_20261125.py` | `scripts/audit_assignment_v2_20261125.py` |  |
| `scripts/audit_expD_rcA_20261125.py` | `scripts/audit_expD_rcA_20261125.py` |  |
| `scripts/audit_l0l1_design_basis_20261125.py` | `scripts/audit_l0l1_design_basis_20261125.py` |  |
| `scripts/audit_pv6_label_only_20261125.py` | `scripts/audit_pv6_label_only_20261125.py` |  |
| `scripts/audit_rejudge_week_20261125.py` | `scripts/audit_rejudge_week_20261125.py` |  |
| `scripts/build_qwen_prompt_field_ablation_20261120.py` | `scripts/build_qwen_prompt_field_ablation_20261120.py` |  |
| `scripts/build_qwen_sft_train_v03_20261119.py` | `scripts/build_qwen_sft_train_v03_20261119.py` |  |
| `scripts/build_repair_pilot_a_v03_20261117.py` | `scripts/build_repair_pilot_a_v03_20261117.py` |  |
| `scripts/build_repair_pilot_a_v04_20261120.py` | `scripts/build_repair_pilot_a_v04_20261120.py` |  |
| `scripts/build_repair_pilot_dataset.py` | `scripts/build_repair_pilot_dataset.py` |  |
| `scripts/build_repair_pilot_dataset_v02.py` | `scripts/build_repair_pilot_dataset_v02.py` |  |
| `scripts/build_repair_pilot_dataset_v021.py` | `scripts/build_repair_pilot_dataset_v021.py` |  |
| `scripts/build_v03_schema_draft_20261116.py` | `scripts/build_v03_schema_draft_20261116.py` |  |
| `scripts/build_v03heldout254_dev_20261125.py` | `scripts/build_v03heldout254_dev_20261125.py` |  |
| `scripts/build_v04_disjoint_dev_20261125.py` | `scripts/build_v04_disjoint_dev_20261125.py` |  |
| `scripts/compare_three_methods_heldout_20261120.py` | `scripts/compare_three_methods_heldout_20261120.py` |  |
| `scripts/eval_qwen05b_sft_heldout_v03_20261119.py` | `scripts/eval_qwen05b_sft_heldout_v03_20261119.py` |  |
| `scripts/eval_qwen_ablation_dev_20261120.py` | `scripts/eval_qwen_ablation_dev_20261120.py` |  |
| `scripts/run_direction_pilot.py` | `scripts/run_direction_pilot.py` |  |
| `scripts/run_llm_safety_pilot.py` | `scripts/run_llm_safety_pilot.py` |  |
| `scripts/run_postvalidator_eval_20261123.py` | `scripts/run_postvalidator_eval_20261123.py` |  |
| `scripts/run_repair_pilot_a_v03_pipeline_20261118.py` | `scripts/run_repair_pilot_a_v03_pipeline_20261118.py` |  |
| `scripts/run_repair_pilot_eval.py` | `scripts/run_repair_pilot_eval.py` |  |
| `scripts/run_slm_error_attribution_20261124.py` | `scripts/run_slm_error_attribution_20261124.py` |  |
| `scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py` | `scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py` |  |

### 测试（4 个单元，4 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `tests/test_direction_pilot.py` | `tests/test_direction_pilot.py` |  |
| `tests/test_repair_pilot_a_v03.py` | `tests/test_repair_pilot_a_v03.py` |  |
| `tests/test_repair_pilot_dataset_v02.py` | `tests/test_repair_pilot_dataset_v02.py` |  |
| `tests/test_repair_pilot_dataset_v021.py` | `tests/test_repair_pilot_dataset_v021.py` |  |

### 文档（30 个单元，30 个文件）

| 从 | 到（`projects/safeplan_uav/` 下） | 文件数 |
|---|---|---|
| `docs/11月16-20日工作核验与偏差清单_20261120.md` | `docs/11月16-20日工作核验与偏差清单_20261120.md` |  |
| `docs/3v3随机化3seeds_20261120.md` | `docs/3v3随机化3seeds_20261120.md` |  |
| `docs/A方向RepairBeforeAfter_20261110.md` | `docs/A方向RepairBeforeAfter_20261110.md` |  |
| `docs/A方向RepairPilot_v0.2_20261112.md` | `docs/A方向RepairPilot_v0.2_20261112.md` |  |
| `docs/A方向v0.2.1_证据修复_20261112.md` | `docs/A方向v0.2.1_证据修复_20261112.md` |  |
| `docs/B方向通信因子分析_20261111.md` | `docs/B方向通信因子分析_20261111.md` |  |
| `docs/B方向通信扰动实验_20261110.md` | `docs/B方向通信扰动实验_20261110.md` |  |
| `docs/C方向增强分配40集_20261112.md` | `docs/C方向增强分配40集_20261112.md` |  |
| `docs/C方向增强场景Smoke_20261111.md` | `docs/C方向增强场景Smoke_20261111.md` |  |
| `docs/HiddenCheck迁移对照表_20261116.md` | `docs/HiddenCheck迁移对照表_20261116.md` |  |
| `docs/HiddenCheck迁移对照表_定稿_20261125.md` | `docs/HiddenCheck迁移对照表_定稿_20261125.md` |  |
| `docs/Qwen05BRepairSFT_smoke_20261119.md` | `docs/Qwen05BRepairSFT_smoke_20261119.md` |  |
| `docs/Qwen05B提示字段消融_20261120.md` | `docs/Qwen05B提示字段消融_20261120.md` |  |
| `docs/RepairPilotA_v0.3三方法heldout对照_20261120.md` | `docs/RepairPilotA_v0.3三方法heldout对照_20261120.md` |  |
| `docs/RepairPilotA_v0.3数据生成_20261117.md` | `docs/RepairPilotA_v0.3数据生成_20261117.md` |  |
| `docs/RepairPilotA_v0.3确定性Pipeline_20261118.md` | `docs/RepairPilotA_v0.3确定性Pipeline_20261118.md` |  |
| `docs/RepairPilotA_v0.3语义后置校验_20261123.md` | `docs/RepairPilotA_v0.3语义后置校验_20261123.md` |  |
| `docs/RepairPilotA_v0.3错误归因与GRPO建议_20261124.md` | `docs/RepairPilotA_v0.3错误归因与GRPO建议_20261124.md` |  |
| `docs/RepairPilotA_v0.4独立heldout与seeds复跑_20261125.md` | `docs/RepairPilotA_v0.4独立heldout与seeds复跑_20261125.md` |  |
| `docs/SafePlanUAV_ASSIGNMENT_REPAIR接入与契约_20261126.md` | `docs/SafePlanUAV_ASSIGNMENT_REPAIR接入与契约_20261126.md` |  |
| `docs/SafePlanUAV_deterministic_L0L1恢复为零的设计依据_20261125.md` | `docs/SafePlanUAV_deterministic_L0L1恢复为零的设计依据_20261125.md` |  |
| `docs/SafePlanUAV_mission_recovery指标定义_20261126.md` | `docs/SafePlanUAV_mission_recovery指标定义_20261126.md` |  |
| `docs/SafePlanUAV_v0.3_schema设计_20261116.md` | `docs/SafePlanUAV_v0.3_schema设计_20261116.md` |  |
| `docs/SafePlan_实验基座_20261120.md` | `docs/SafePlan_实验基座_20261120.md` |  |
| `docs/v0.4提示去字段重训与新heldout_20261120.md` | `docs/v0.4提示去字段重训与新heldout_20261120.md` |  |
| `docs/方向选择memo_20261113.md` | `docs/方向选择memo_20261113.md` |  |
| `docs/最小实验汇总表_20261113.md` | `docs/最小实验汇总表_20261113.md` |  |
| `docs/最小方向决策实验结果_20261105.md` | `docs/最小方向决策实验结果_20261105.md` |  |
| `docs/本周工作重新审核报告_20261125.md` | `docs/本周工作重新审核报告_20261125.md` |  |
| `docs/问题成因与影响分析_20261120.md` | `docs/问题成因与影响分析_20261120.md` |  |

## 留在原地的（有意不移）

| 路径 | 原因 |
|---|---|
| `configs/game_3v3.json`、`configs/game_3v3_randomized.json` | `src/training/train_game_3v3.py` 等留在公共层的代码按"仓库根相对路径"读取它们，移走会弄坏默认参数 |
| `tests/test_repair_operators.py`、`test_assignment_repair.py`、`test_post_validator.py`、`test_split_leakage_audit.py`、`test_safety_boundaries.py` | 测的是 `src/common/` 里的公共模块，属于公共测试 |
| `evaluation/audit_e21_signoff_timeline_v2.md`、`evaluation/repair_bprime_iter2.py` | 名字像 SafePlan 的，实际属于 AST 线 |
| `docs/安全边界说明_20261112.md`、`docs/RUN_META.md`、勘误与整改记录 | 跨线或仓库级文档 |
| `docs/舒毓川_*周报*`、工作记录、下周计划 | 跨两条线的记录，计划归入 `docs/reports/`，与 AST 线的文档一起处理 |
| `docs/文献精读2026/` | 两条线的文献笔记混在一起，本轮不动 |
| `src/common/` 下的后置校验、分配修复、泄漏断言 | 公共模块，两条线都可能用 |

## 移动之后要跟着改的

| 类别 | 内容 | 方式 |
|---|---|---|
| Markdown 文档 | 试改写显示 82 个文件里有指向旧位置的引用 | 工具机械替换，逐个做反向校验；全部可逆 |
| 证据台账、实验台账、claim–证据矩阵 | `research_safeplan/` 下的三个登记文件里记的是仓库相对路径 | 逐个点名改写 |
| 两份数据集清单 | `repair_pilot_a_v0.3_manifest.sha256`、`v0.4_manifest.sha256` 里的条目是仓库根相对路径 | 逐条改写；原件另存为 `.orig` |
| 外部资产声明、工作区索引 | `configs/` 下的两个 JSON | 逐个点名改写 |
| `.gitattributes`、`.gitignore` | 路径规则 | 改写后逐文件比对换行属性 |
| 验证器 | 写死的路径常量改成读工作区自带的登记文件 | 人工修改 |
| `tests/test_split_leakage_audit.py` | 它读 SafePlan 的数据集，数据搬走后路径失效 | 改一处路径 |
| 决策日志 | 追加一条 ADR，记录这次迁移与重新冻结 | 人工撰写 |

## 不会改的
- 所有被清单锁定的文件：内容逐字节不变。它们里面记录的旧路径保持原样，用 `python tools/path_map.py resolve` 查新位置。
- 所有冻结脚本的代码：它们按"脚本所在目录的上一级"取数据，移进项目目录后上一级正好是项目根，不需要改。运行时用 `python tools/run.py safeplan_uav scripts/<脚本>.py`。
- 归档、基线记录、迁移记录。

## 执行时的验证
1. `verify`：439 个移动文件的 blob 与移动前完全相同，只有上面点名的登记类文件例外。
2. `attrs-check`：每个移动文件的换行属性与移动前相同。
3. 清单审计：全部清单校验 0 失败。
4. 验证器：两个工作区都 OK。
5. pytest：通过数不少于 146。
6. 断链检查：没有新增的失效引用。
7. 在一个临时检出里重跑第 3、4 步，确认换行规则在干净检出下成立。
