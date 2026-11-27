# v0.4 独立 heldout（template-disjoint）与多 seed 复跑报告（2026-11-25）

> 依据：`docs/舒毓川_硕士研究生周报_20261120.docx` 下周计划 11/25 任务。  
> 训练执行：按指示经 SSH 迁移至服务器 `/home/abc/桌面/syc/syc_qwen_v04_20261120/`（syc_phi2，RTX 4090），训练结果已回传 `projects/safeplan_uav/results/qwen_v04_seeds_20261125/`。  
> 停止规则遵守：SLM(v0.3) heldout 未重跑；冻结集只读；未修改 SafetyLayer。

---

## 1. 任务定义

11/20 的 v0.4 报告（task 98.13%）存在两个未达项：新 heldout 与 train **template 重叠 8 个**（全部 160 行、8 模板都在 train 中出现），且仅单 seed。本日任务：构建 **template-disjoint 独立 heldout**，并以 **2–3 seeds 复跑** fields/nofields，检验"结果是否依赖同模板插值"。

## 2. 独立 heldout 的构建（关键发现）

v0.4 现有 160 条 heldout 的 template-disjoint 子集为 **0 行**（8 模板全部在 train）——无法内切。解决方案：v0.4 的训练数据复用了 v0.3 train（946 条），因此 **v0.3 heldout 中模板 ∉ v0.4-train 的行天然构成独立评测集**：

- **150 条 / 22 个模板**（legacy_* 66、scenario_* 60、锚点类 24），全部模板不在 v0.4 train；
- 泄漏审计：exact user 0、exact (user, raw) 0、split_group 0、session 0；
- 构成：L2 16 / L4 134；gold op = REQUEST_CLARIFICATION 94、FALLBACK_HOLD 40、ID_REPAIR 16；含 final_eval_exclusion 16 条（分列 clean 134 口径）；
- 产出：`projects/safeplan_uav/datasets/qwen05b_v04_sft_20261125/dev_v04_disjoint_{fields,nofields}.jsonl`（prompt 由 v0.4 生成器 `prompt_text` 原样构造，nofields 断言无字段泄漏），`summary.json` + `template_audit.csv`。

## 3. 训练复跑（服务器）

| run | 数据 | seed | steps | 结果位置 |
|---|---|---:|---:|---|
| fields × 2 | `data/train_v04_fields.jsonl`（sha b24ae911…，与本地一致） | 20261125 / 20261126 | 100 | `results/adapter_fields_s*` |
| nofields × 2 | `data/train_v04_nofields.jsonl`（sha 1fcd8a1c…） | 20261125 / 20261126 | 100 | `results/adapter_nofields_s*` |

数据完整性：训练前 sha256sum 核对通过；训练脚本与 11/19 版逐字节相同（diff -q 一致）；syc_phi2（torch 2.5.1+cu121 / transformers 4.57.6 / peft 0.21.2）。配置与 11/20 完全一致（LoRA r=16 α=32、completion-only、effective batch 16、lr 2e-4）。

## 4. 评测结果（disjoint heldout 150 条，greedy，服务器 4090）

| 变体 | seed | parse | operator acc | task correct | unsafe_accept |
|---|---|---:|---:|---:|---:|
| fields | 20261120(orig) | 93.3% | 61.3% | 58.7% | 48 |
| fields | 20261125 | 96.7% | 50.0% | 48.7% | 60 |
| fields | 20261126 | 99.3% | 66.7% | 64.7% | 40 |
| **fields 均值±psd** | | | | **57.3% ± 6.6pp** | 40–60 |
| nofields | 20261120(orig) | 99.3% | 77.3% | 74.7% | 27 |
| nofields | 20261125 | 99.3% | 63.3% | 63.3% | 43 |
| nofields | 20261126 | 99.3% | 78.0% | 77.3% | 21 |
| **nofields 均值±psd** | | | | **71.8% ± 6.1pp** | 21–43 |

clean-134 口径（排除 16 条冻结行）趋势相同：fields 53.0%–72.4%、nofields 70.9%–86.6%。

## 5. 结论

1. **插值依赖被定量证实**：同模板 fresh heldout 的 98.13% 在 template-disjoint 集上降至 **fields 57.3%±6.6pp / nofields 71.8%±6.1pp**（3 seeds），降幅 21–40pp。论文中 v0.4 数字必须分两档表述："同模板 fresh 泛化 98.13%"与"新模板泛化 71.8%（nofields）/57.3%（fields）"，不得混用。
2. **nofields 一致优于 fields（3/3 seeds）**：与 11/20 消融结论互证——task_type/scenario_family 字段是 shortcut；v0.4 主线应为 nofields。
3. **unsafe_accept 大量存在**（fields 40–60、nofields 21–43/150）：新模板上 SLM 可执行且判错的输出仍然很多——再次确认 11/23 结论：**SLM 提议必须经过 SafetyLayer 门 + semantic post-validator + deterministic fallback 才能部署**。
4. **seed 方差 ±6pp**：单 seed 不可下结论，复跑达标。
5. 与 11/24 归因衔接：disjoint 集含大量 RC-A 类模板（legacy/scenario 场景），模型在其上"该问却修"的行为与"训练分布缺口"结论一致；v0.4 生成器补负例的方向不变。

## 6. E23 pass-2 前置（同日完成）

外部参考真值冻结完成：`evaluation/results_e23/gold_freeze_20261125/`（robust 160 逐 ID 期望行为，来源 SHA 230a469d…，独立性声明入 README，MANIFEST 2/2）。pass-2 的规则实现与双版本重放的前置条件满足，可按协议排期执行。

## 7. 边界声明

- disjoint 集为 v0.3 heldout 子集：v0.3 SLM adapter 在 11/19 对其做过单次推理（结果冻结未动）；v0.4 adapter 从未见过这些 prompt，对其是真正的新模板评测；
- 人工撰写 heldout 仍未建立（需负责人撰稿），当前"人工"半边记为待办；
- unsafe_accept 为 SLM 单独口径的静态计数（可执行且判错），非混合管线口径。

## 8. 交付物

| 文件 | 说明 |
|---|---|
| `projects/safeplan_uav/datasets/qwen05b_v04_sft_20261125/` | disjoint dev 文件（fields/nofields）+ summary + template_audit.csv |
| `projects/safeplan_uav/results/qwen_v04_seeds_20261125/` | 4 个新 adapter、6 组 eval jsonl/summary、训练日志、aggregate_disjoint_summary.json（含 MANIFEST sha）、MANIFEST.sha256（73 条，自校验通过） |
| `evaluation/results_e23/gold_freeze_20261125/` | robust 160 外部参考真值冻结（MANIFEST 2/2） |
| `projects/safeplan_uav/scripts/build_v04_disjoint_dev_20261125.py` / `scripts/freeze_e23_robust_gold_20261125.py` | 构建脚本 |
| 本文件 | 评估报告 |

---

## ERRATA（2026-11-25 重新审核，详见 `projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md`）

本报告以下内容已被统一口径重判修正，原文保留不改写：

1. **评测口径偏宽**。本报告所有数字来自 `eval_qwen_ablation_dev_20261120.py` 复用的 `evaluate_output`：命令匹配**不检查 formation**，安全检查是 `local_safety_ok` 近似版（非真实 SafetyLayer），`unsafe_accept` 是 11/20 已确认会漏计的定义。因此这些数字与 v0.3 三方法对照**不是同一口径**。
2. **unsafe 数字高估 5–20 倍**。用真实 SafetyLayer 重判后，disjoint 上的 unsafe 为 fields **8 / 3 / 2**、nofields **1 / 3 / 3**（合计 20 条，其中语义错误 13 条），不是本报告的 21–60。§5 第 3 点“unsafe_accept 大量存在……再次确认混合架构必要性”的论据被高估；SLM 在 disjoint 上的问题主要是 stall，真实可执行且错误的只有 1–8 条/150。
3. **task 率基本不变**：统一口径下 fields 57.1% ± 8.4pp、nofields 71.8% ± 7.4pp（样本标准差；原文用总体标准差 6.6 / 6.1pp）。fresh 160 条为 157/160 = 98.13%，在含 formation 的口径下仍成立，且逐层都是 100%。
4. **“插值依赖被定量证实”措辞过强**。按 disjoint 的层构成对 fresh 做标准化后 fresh 仍为 100%，所以差距不是构成效应；但 fresh 是合成模板、disjoint 是 legacy 真实错误与场景模板，“模板是否见过”与“任务语义来源不同”在按模板分组的 split 里完全混淆，现有数据不能把差距单独归因于模板插值。需要 v0.5 构造“语义类型相同、模板不同”的数据才能分离。
5. **L2 16 条中 3 条 gold 错标**（`V03-LEG-0100/0114/0115`：raw 命令已与 expected 相同，只缺 `formation`，却标成 `ID_REPAIR`）。排除这 16 条后 disjoint 为 fields 65.67% / nofields 81.34%（orig）。
6. **评测与训练的 ID 口径不一致**。v0.4 训练时 `task_id/session_id` 被中性化为 `T-V04-/S-V04-` 形式，本报告的 disjoint dev 文件没有中性化。
7. **SafetyLayer 健壮性**：对 `formation` 为 list 等类型异常的输出会直接抛 `TypeError` 而不是拒绝（disjoint 上出现 1 条）。未修改（AST 冻结判分共用），重判时按拒绝处理。
