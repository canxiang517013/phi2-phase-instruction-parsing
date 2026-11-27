# datasets/：SafePlan-UAV 的数据集

> 状态：现行说明（2026-11-27）。条数沿用 2026-11-26 的实测值。Phi-2 的训练集不在这里，在仓库根的 `datasets/`。

## Repair 数据集与 SFT 数据

| 文件或目录 | 条数 | 说明 |
|---|---|---|
| `repair_pilot_a_v0.1.jsonl` | 165 | 最初的 repair pilot |
| `repair_pilot_a_v0.2.jsonl` | 265 | 加自然语言边界增强。按 `SHA-256(repair_id) % 5` 做条目级划分，**heldout 与 train 高度重叠** |
| `repair_pilot_a_v0.2.1.jsonl` | 265 | 改为分组划分（210 / 55），精确泄漏清零 |
| `repair_pilot_a_v0.3.jsonl` | 1200 | 946 train / 254 heldout（84 组）。其中 52 条带 `final_eval_exclusion=true`，不进主分析 |
| `repair_pilot_a_v0.3_examples_draft.jsonl` | 5 | v0.3 schema 设计草案的 5 条示例 |
| `repair_pilot_a_v0.4.jsonl` | 1746 | 提示里去掉 `task_type`、`scenario_family` 两个捷径字段 |
| `repair_pilot_a_v0.3_schema_draft.json`、`repair_pilot_a_v0.4_schema.json` | — | 字段定义 |
| `qwen05b_repair_sft_train_v03_20261119.jsonl` | 946 | 从 v0.3 训练集构建的 SFT 数据 |
| `qwen_ablation_prompt_fields_20261120/` | 752 / 194 | 提示字段消融：三个变体各有 train 与 dev |
| `qwen05b_v04_sft_20261120/` | 1586 / 160 | v0.4 SFT 数据（fields、nofields）与同模板 heldout |
| `qwen05b_v04_sft_20261125/` | 150 | v0.4 模板不相交 dev 集（22 个模板）。**没有清单** |
| `audit_week_20261125/` | 254 | v0.3 heldout 转成 v0.4 提示口径的 dev 集 |

字段结构见各 `_schema.json` 与仓库根的 `docs/platform/03_数据与结果存储规范.md`。

## 清单

本目录的 4 份清单都是跨目录的，条目相对于**项目目录**（`projects/safeplan_uav/`），不是相对于清单所在的目录：

| 清单 | 覆盖 |
|---|---|
| `repair_pilot_a_v0.3_manifest.sha256` | v0.3 数据集、汇总、schema 草案，以及生成脚本 `build_repair_pilot_a_v03_20261117.py` |
| `repair_pilot_a_v0.4_manifest.sha256` | v0.4 数据集、schema、`qwen05b_v04_sft_20261120/summary.json`，以及生成脚本 `build_repair_pilot_a_v04_20261120.py` |
| `qwen05b_v04_sft_20261120/MANIFEST.sha256` | 该目录的 5 个数据文件 |
| `qwen_ablation_prompt_fields_20261120/MANIFEST.sha256` | 该目录的 7 个数据文件 |

`audit_week_20261125/` 由 `projects/safeplan_uav/evaluation/audit_week_20261125/MANIFEST.sha256` 覆盖。`qwen05b_v04_sft_20261125/` 没有任何清单，是已有的缺口。

在项目目录下校验：

```bash
cd projects/safeplan_uav && sha256sum -c datasets/repair_pilot_a_v0.3_manifest.sha256
```

两份生成脚本被清单记了哈希，属于冻结证据：**不改名、不改内容**。

## 历史记录里的路径

归位之前写下的文档、`run_meta.json` 里，本目录的文件写作 `datasets/<文件名>`（当时相对于仓库根）。这个写法现在恰好等于"相对于项目目录"，所以脚本里的路径不用改；要换算成仓库根相对的完整路径，前面加上 `projects/safeplan_uav/`。
