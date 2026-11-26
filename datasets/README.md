# datasets/：数据集

> 状态：现行说明（2026-11-26）。条数为 2026-11-26 实测行数。规范见 `docs/platform/03_数据与结果存储规范.md`。

## Phi-2 指令解析训练集（AST 线，冻结资产，只读）

每行 `{instruction, input, output}`，`output` 是 JSON 字符串 `{mode, formation, uav_ids, target}`。

| 文件 | 条数 | 语义版本 | 说明 |
|---|---|---|---|
| `dataset_original_109.jsonl` | 109 | v0 | 8 月初始，基础 DMPC 指令 |
| `dataset.jsonl` | 287 | v1 | 扩展 + 多机编队 |
| `dataset_phased.jsonl` | 209 | v2 | + 相位前缀 |
| `dataset_phased_v2.jsonl` | 399 | **v3** | 迭代（⚠ 文件名编号与语义版本差一位） |
| `dataset_phased_v3.jsonl` | 233 | **v4** | 迭代 |
| `dataset_phased_v4.jsonl` | 287 | v4 前身 | v5 的直接前身 |
| `dataset_phased_v5.jsonl` | 330 | **v5 ★主力** | 相位条件化解析（训练默认） |
| `dataset_v6.jsonl` | 485 | v6 | z 去指纹实验（失败：mode 偏置 + EOS 退化，勿用） |
| `dataset_v6_3.jsonl` | 485 | v6.3 | v6 修机号 bug 重训版（方案 D7）：v5 全量 330 + v6 保留 139 + 16 条修复样本 |
| `dataset_v6lc.jsonl` | 450 | v6lc | 长上下文版（G7） |
| `g7_long_120.jsonl` | 120 | g7 | G7 增强长态势（v6lc 增量原料） |

训练入口（src/training/）：
```bash
python src/training/train_qlora.py                    # v5 主力 → adapters/dmpc_v5（入库）
PHI2_SMOKE=40 python src/training/train_qlora.py      # 冒烟，产物 adapters/dmpc_v5_smoke，不覆盖正式权重
PHI2_DATA=dataset_v6_3.jsonl PHI2_VER=v6_3 python src/training/train_qlora.py   # 环境变量切换数据集/版本
python src/training/train_qlora_v6lc.py               # v6lc 长上下文
```

## Repair 数据集与 SFT 数据（SafePlan 线）

| 文件或目录 | 条数 | 说明 |
|---|---|---|
| `repair_pilot_a_v0.1.jsonl` | 165 | 最初的 repair pilot |
| `repair_pilot_a_v0.2.jsonl` | 265 | 加自然语言边界增强。按 `SHA-256(repair_id) % 5` 做条目级划分，**heldout 与 train 高度重叠** |
| `repair_pilot_a_v0.2.1.jsonl` | 265 | 改为分组划分（210 / 55），精确泄漏清零 |
| `repair_pilot_a_v0.3.jsonl` | 1200 | 946 train / 254 heldout（84 组）。其中 52 条带 `final_eval_exclusion=true`，不进主分析 |
| `repair_pilot_a_v0.4.jsonl` | 1746 | 提示里去掉 `task_type`、`scenario_family` 两个捷径字段 |
| `repair_pilot_a_v0.3_schema_draft.json`、`repair_pilot_a_v0.4_schema.json` | — | 字段定义 |
| `qwen05b_repair_sft_train_v03_20261119.jsonl` | 946 | 从 v0.3 训练集构建的 SFT 数据 |
| `qwen_ablation_prompt_fields_20261120/` | 752 / 194 | 提示字段消融：三个变体各有 train 与 dev |
| `qwen05b_v04_sft_20261120/` | 1586 / 160 | v0.4 SFT 数据（fields、nofields）与同模板 heldout |
| `qwen05b_v04_sft_20261125/` | 150 | v0.4 模板不相交 dev 集（22 个模板） |
| `audit_week_20261125/` | 254 | v0.3 heldout 转成 v0.4 提示口径的 dev 集 |

字段结构见各 `_schema.json` 与 `docs/platform/03_数据与结果存储规范.md` §6.3。

清单有两种写法：`qwen*/` 目录内是 `MANIFEST.sha256`（路径相对目录）；`repair_pilot_a_v0.3_manifest.sha256`、`repair_pilot_a_v0.4_manifest.sha256` 在本目录下，路径相对**仓库根**，验证器对这两种都支持。
