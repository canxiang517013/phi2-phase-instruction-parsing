# results/：SafePlan-UAV 的训练与仿真运行产物

> 状态：现行说明（2026-11-27）。每个实验目录应有 `run_meta.json`、`MANIFEST.sha256`、汇总与逐条原始数据；规范见 `docs/platform/03_数据与结果存储规范.md`。下表的"清单"一栏如实反映现状，缺的就是缺的。

本目录是 `projects/safeplan_uav/results/`。下表第一列是它下面的子目录名。

| 目录 | 内容 | 清单 | `run_meta.json` |
|---|---|---|---|
| `qwen_sft_v03_20261119/` | Qwen0.5B v0.3 SFT 冒烟：训练日志、heldout 逐条推理 | 有 | 有 |
| `qwen_ablation_prompt_fields_20261120/` | 提示字段消融与依赖测试（G1） | 有 | 有 |
| `qwen_v04_20261120/` | v0.4 去字段重训（G2） | 有 | 有 |
| `qwen_v04_seeds_20261125/` | **冻结之后**：v0.4 模板不相交 heldout 上的多 seed 复训 | 有 | 无 |
| `audit_week_20261125/` | **冻结之后**：11-25 重新审核的逐条推理 | 无（由 `projects/safeplan_uav/evaluation/audit_week_20261125/MANIFEST.sha256` 覆盖） | 无 |
| `game_3v3_randomized_3seeds_20261120/` | 3v3 随机化 + 3 seeds，已退役为负对照（H） | 有 | 有 |
| `comm_factorial_20261111/`、`comm_pilot_extended_ttl20_20261110/` | 方向 B（通信扰动）的最小实验，已并入 SafePlan | 无 | 前者有 |
| `alloc_enhanced_40_20261112/`、`alloc_enhanced_smoke_20261111/` | 方向 C（任务分配）的最小实验，已并入 SafePlan | 无 | 前者有 |
| `direction_pilot_20261105/`、`llm_safety_full_20261105/`、`llm_safety_pilot_qwen_drone_20261105/` | 方向选择的 pilot | 无 | 无 |
| `game_3v3_smoke/`、`_smoke_v2/`、`_smoke_v3/`、`_train20/`、`_train20_v2/`、`_train100/`、`_rule_baseline/` | 3v3 的冒烟与小规模训练，均为预实验 | 无 | 仅 `game_3v3_train100/` 有 |

## 清单的基准

本目录的清单都相对于清单所在目录。`cd` 进目录后 `sha256sum -c MANIFEST.sha256`。`audit_week_20261125/` 是例外：它自己的目录里没有清单，文件由 `projects/safeplan_uav/evaluation/audit_week_20261125/MANIFEST.sha256` 覆盖，那份清单的条目相对于项目目录。

## 不入库的内容

各目录下的 LoRA adapter（`adapter/`、`adapter_*/`）与 3v3 的 `*.pth` 策略检查点不入库。它们的哈希记录在所属清单中，并在 `configs/manifest_external_assets.json` 里声明。干净检出里 `sha256sum -c` 会对这些条目报失败，验证器则以 `EXTERNAL_MISSING` 警告列出，不算错误。

## 历史 `run_meta.json`

归位之前写下的 `run_meta.json` 里，`datasets`、`config` 等字段记的是当时的路径，例如：

```
datasets/repair_pilot_a_v0.3.jsonl
```

这些文件受哈希保护，保持原样；读的时候记得，这个写法指的是本项目数据目录里的文件，完整的仓库根相对路径要多一层 `projects/safeplan_uav/` 前缀。
