# scripts/：SafePlan-UAV 的实验脚本

> 状态：现行说明（2026-11-27）。本目录 26 个脚本全部是冻结的实验记录：它们生成了 `datasets/`、`evaluation/`、`results/` 里已有的产物，文件名带日期是刻意的。其中 4 个被清单记了哈希（`build_repair_pilot_a_v03_20261117.py`、`build_repair_pilot_a_v04_20261120.py`、`eval_qwen05b_sft_heldout_v03_20261119.py`、`eval_qwen_ablation_dev_20261120.py`），其余不在清单里，但同样**不要修改**：改了就对不上它们当初生成的产物。要做新的实验，写新脚本。

## 怎么运行

脚本用 `ROOT = Path(__file__).resolve().parents[1]` 取项目目录，同时要从仓库根导入 `src`，所以**经 `tools/run.py` 启动**，在仓库根执行：

```bash
python tools/run.py safeplan_uav scripts/<脚本>.py --help
```

直接按路径运行会报 `ModuleNotFoundError: No module named 'src'`。

## 不带参数的 10 个脚本：不要直接运行

它们不解析命令行参数，`--help` 也会被忽略，一运行就执行完整流程并写回输出目录。**2026-11-27 实测过其中两个**（表中标 ⚠）：它们直接重写了两个带 `MANIFEST.sha256` 的冻结目录。其余 8 个没有试跑，按同样的写法对待。输出一栏读自各脚本的 `OUT` / `OUT_DIR` 常量。

| 脚本 | 做什么 | 写回 |
|---|---|---|
| ⚠ `run_postvalidator_eval_20261123.py` | 语义后置校验（PV-1..4、PV-6a/6c）评估 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/` |
| ⚠ `run_slm_error_attribution_20261124.py` | SLM 错误归因与 GRPO go/no-go 建议 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/` |
| `audit_assignment_v2_20261125.py` | 审计实验 C：在 v0.3 上复验 `ASSIGNMENT_REPAIR` v2 | `projects/safeplan_uav/evaluation/audit_week_20261125/assignment_repair_v2/` |
| `audit_expD_rcA_20261125.py` | 审计实验 D：捷径字段与训练分布的差距 | `projects/safeplan_uav/evaluation/audit_week_20261125/` |
| `audit_l0l1_design_basis_20261125.py` | deterministic 管线在 L0/L1 上恢复为 0 的设计依据 | `projects/safeplan_uav/evaluation/audit_l0l1_design_basis_20261125/` |
| `audit_pv6_label_only_20261125.py` | PV-6 "label-only" unsafe 的补充审计 | `projects/safeplan_uav/evaluation/audit_week_20261125/` |
| `audit_rejudge_week_20261125.py` | 用统一口径复判全部 SLM 输出 | `projects/safeplan_uav/evaluation/audit_week_20261125/` |
| `build_v03_schema_draft_20261116.py` | 生成 v0.3 schema 草案与 5 条示例 | `projects/safeplan_uav/datasets/repair_pilot_a_v0.3_schema_draft.json`（**受清单哈希保护**）、`projects/safeplan_uav/datasets/repair_pilot_a_v0.3_examples_draft.jsonl` |
| `build_v03heldout254_dev_20261125.py` | 把 v0.3 heldout-254 转成 v0.4 提示格式的 dev 文件 | `projects/safeplan_uav/datasets/audit_week_20261125/` |
| `build_v04_disjoint_dev_20261125.py` | 生成 v0.4 模板不相交 dev 集 | `projects/safeplan_uav/datasets/qwen05b_v04_sft_20261125/` |

## 带参数的 16 个脚本

`--help` 可以安全使用。带 ★ 的会调用模型，需要 GPU 环境与基座模型。

| 用途 | 脚本 | 第三方依赖 |
|---|---|---|
| 数据构建 | `build_repair_pilot_dataset.py`（v0.1）、`build_repair_pilot_dataset_v02.py`、`build_repair_pilot_dataset_v021.py` | 无 |
| 数据构建 | `build_repair_pilot_a_v03_20261117.py`、`build_repair_pilot_a_v04_20261120.py` | `jsonschema` |
| 数据构建 | `build_qwen_sft_train_v03_20261119.py`、`build_qwen_prompt_field_ablation_20261120.py` | 无 |
| 评测 | `run_repair_pilot_eval.py`（v0.1 修复前后对照）、`run_repair_pilot_a_v03_pipeline_20261118.py`（v0.3 确定性管线） | 无 |
| 评测 | `compare_three_methods_heldout_20261120.py`（硬拒绝、确定性管线、SLM 三方对照） | `jsonschema` |
| 评测 | ★ `eval_qwen05b_sft_heldout_v03_20261119.py`、★ `eval_qwen_ablation_dev_20261120.py` | `torch`、`transformers`、`peft` |
| 训练 | ★ `train_qwen05b_repair_sft_smoke_v03_20261119.py` | `torch`、`transformers`、`peft`、`trl`、`datasets` |
| 方向选择 pilot | `run_llm_safety_pilot.py`（方向 A）、`run_direction_pilot.py`（方向 B/C）、`analyze_alloc_enhanced_20261112.py` | `numpy` |

`run_postvalidator_eval_20261123.py` 与 `run_slm_error_attribution_20261124.py` 在运行时按路径加载 `compare_three_methods_heldout_20261120.py`，所以也依赖 `jsonschema`。本机 `.venv` 没有装 `jsonschema`，Anaconda base 有；环境矩阵见仓库根的 `docs/platform/06_环境与依赖.md`。

## 与证据链的关系

实验台账 `research/experiments/experiments.json` 的 `code` 字段按仓库根相对的路径引用这些脚本（E19–E23）。其中 10 个在仓库根的 `.gitattributes` 里有逐文件的换行规则，保证任何平台上检出得到的字节与当初一致；新增脚本如果进入清单，要跑 `python tools/manifest_eol_audit.py --root . --verify` 并按提示补规则。
