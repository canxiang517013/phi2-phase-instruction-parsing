# evaluation/：SafePlan-UAV 的判定产物

> 状态：现行说明（2026-11-27）。本目录只放产物：给定模型或策略在数据集上的逐条判定、汇总与审计包。生成它们的脚本在 `scripts/`。规范见仓库根的 `docs/platform/03_数据与结果存储规范.md`。

| 目录 | 内容 | 清单 | `run_meta.json` |
|---|---|---|---|
| `repair_pilot_a_v0.1_before_after_20261110/` | v0.1 的修复前后对照 | 无 | 有 |
| `repair_pilot_a_v0.2_policy_check_20261112/`、`…v0.2.1_…` | v0.2、v0.2.1 的策略检查（后者分 `full/` 与 `heldout/`） | 无 | 有 |
| `repair_pilot_a_v0.3_pipeline_20261118/` | v0.3 确定性管线（full 1200） | 有 | 有 |
| `repair_pilot_a_v0.3_three_method_heldout_20261120/` | 五方法对照（stress 254 / clean 202） | 有 | 有 |
| `repair_pilot_a_v0.3_postvalidator_20261123/` | 语义后置校验评估 | 有 | 有 |
| `repair_pilot_a_v0.3_slm_error_attribution_20261124/` | SLM 错误归因 | 有 | 有 |
| `repair_pilot_a_v0.3_assignment_capability_20261126/` | `ASSIGNMENT_REPAIR` 能力验证（v1 结论已被 v2 推翻） | 有 | 无 |
| `audit_week_20261125/` | 11-25 重新审核的产物（实验 C、D、PV-6 补充、统一口径复判） | 有 | 无 |
| `audit_l0l1_design_basis_20261125/` | L0、L1 恢复为零的设计依据 | 有 | 有 |

另有三份汇总直接放在本目录下：`repair_pilot_a_v0.1_summary.json`、`repair_pilot_a_v0.2_summary.json`、`repair_pilot_a_v0.2.1_summary.json`。

## 清单的基准

带清单的目录里，条目的写法有两种：

- **相对于清单所在目录**：`repair_pilot_a_v0.3_pipeline_20261118/`、`…three_method_heldout_20261120/`、`…postvalidator_20261123/`、`…slm_error_attribution_20261124/`、`…assignment_capability_20261126/`。`cd` 进目录后 `sha256sum -c MANIFEST.sha256`。
- **相对于项目目录**：`audit_week_20261125/MANIFEST.sha256`（它同时覆盖本项目 `results/` 与 `datasets/` 下的同名目录）、`audit_l0l1_design_basis_20261125/MANIFEST.sha256`。在 `projects/safeplan_uav/` 下执行 `sha256sum -c evaluation/<目录>/MANIFEST.sha256`。

`audit_week_20261125/assignment_repair_v2/` 里另有一份自己的清单，相对于它所在的目录。验证器会自己判断是哪一种。

## 两个会被直接覆盖的目录

`run_postvalidator_eval_20261123.py` 和 `run_slm_error_attribution_20261124.py` 不解析命令行参数，运行即重算并覆盖 `…postvalidator_20261123/`、`…slm_error_attribution_20261124/`，包括其中的 `run_meta.json` 与 `MANIFEST.sha256`。要复现数值，先把输出目录另存一份，或改脚本的 `OUT_DIR` 后另存为新脚本。详见 `scripts/README.md`。

## 不入库的内容

逐条推理产生的 adapter 不入库，哈希记录在所属清单里，并在仓库根的 `configs/manifest_external_assets.json` 中声明。
