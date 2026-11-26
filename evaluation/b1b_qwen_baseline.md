# B1b：Qwen2.5-0.5B-Instruct 公平外部基线（2026-10-28）

> 目的：补上 P0-1 的“同任务、同数据、同步数”外部基线，回答“为什么必须用 2.7B，而不是任意 0.5B”。
> 训练：Qwen2.5-0.5B-Instruct，4-bit NF4 QLoRA，r=8/α=16，lr 2e-4，400 步，batch 1×8，max_length 256，与 Phi-2 v5 完全同一份 `dataset_phased_v5.jsonl`（330 条）和同一 prompt 模板。
> 评测：与 v5 相同的 `eval_run_v2` 六指标、同一批冻结测试集、同一采样 seed 20260906。

## 0. 结果

| 模型 | 量化 | basic 240 | phase 200 | robust 160 | 训练峰值显存 |
|---|---|---|---|---|---|
| Qwen2.5-0.5B LoRA | Q8_0 | **1.7%** (4/240) | **35.5%** (71/200) | 66.9% (107/160) | 4379 MB |
| Qwen2.5-0.5B LoRA | Q4_K_M | 16.2% (39/240) | **21.5%** (43/200) | 63.7% (102/160) | — |
| Phi-2 2.7B 服务器 seed 20261027 | Q8_0 | 100% | 93.0% | — | — |
| Phi-2 2.7B 服务器 seed 20261028 | Q8_0 | 100% | 87.5% | — | — |
| Phi-2 2.7B 服务器 seed 20261029 | Q8_0 | 100% | 68.0% | — | — |
| Phi-2 2.7B 本地 seed 20261027 | Q8_0 | 100% | 54.5% | — | 5967 MB |
| Phi-2 2.7B 本地 seed 20261028 | Q8_0 | 100% | 75.0% | — | 5929 MB |
| Qwen2.5-0.5B zero-shot（B1） | Q4 | 0% | 0% | — | — |

配对 McNemar（phase_200，同条目）：

| 对比 | A 正确 | B 正确 | 不一致 A>B / B>A | exact p |
|---|---|---|---|---|
| Qwen Q8 vs Qwen Q4 | 71 | 43 | 34 / 6 | 8.4e-6 |
| Qwen Q8 vs Phi-2 服务器 seed 20261027 | 71 | 186 | 4 / 119 | 1.8e-30 |
| Qwen Q8 vs Phi-2 服务器 seed 20261028 | 71 | 175 | 3 / 107 | 3.4e-28 |
| Qwen Q8 vs Phi-2 服务器 seed 20261029 | 71 | 136 | 6 / 71 | 3.4e-15 |
| Qwen Q8 vs Phi-2 本地 seed 20261027 | 71 | 109 | 10 / 48 | 4.5e-7 |
| Qwen Q8 vs Phi-2 本地 seed 20261028 | 71 | 150 | 3 / 82 | 5.3e-21 |

## 1. 三个可写进论文的点

1. **同预算下 0.5B 明显欠拟合**：phase 35.5% vs Phi-2 的服务器 68.0–93.0%（本地 54.5–75.0%）；basic 1.7% vs 100%。这不是“0.5B 不可能”，而是“330 条数据 + 400 步的预算下，0.5B 学不会严格 schema”。A 可以写“2.7B 是当前数据/步数预算下的最低可用容量”，不能写“任意 0.5B 都不可用”。[事实]
2. **量化敏感度随容量下降而放大**：Qwen 0.5B 的 Q4−Q8 phase 差为 **−14.0pp**（p=8.4e-6），而 Phi-2 2.7B 在服务器同环境 3 seeds 上只有 **−0.17 ± 1.89pp**。B 的边界主张可以从“Q4 伤 z”扩展为“容量越小，Q4 的代价越大；端侧模型的量化预算应按容量分级”。[事实+推断，n=1 个 0.5B seed；2.7B 为服务器 3 seeds]
3. **robust_160 不能当能力指标**：Qwen 的 robust 66.9% 反而高于 Phi-2 的 13% 左右，因为该测试集的“正确行为”包含拒绝/追问，弱模型更容易碰巧命中；不要用 robust 排序模型。[推断]

## 2. 失败模式

- basic 的 single-agent 90 条全部 0 分、schema 0/90；Qwen 输出的键名混入 `uav_id`、`drone_id`、`drone_position`、`distance` 等训练集中不存在的字段。模型在训练样本上能复现 `uav_ids/target`，但在测试的“UAV 3, travel to …”这类**省略 mode 线索**的句子上退回预训练 JSON 先验。[事实]
- 训练集的 single-agent 样本大多显式写“single-agent mode”，而 basic 测试的 in-split 句子不写；这是测试集构念效度的一个已知弱点（对 Phi-2 同样存在，但 Phi-2 能补出 mode）。[事实/待核]
- phase 的 schema 有效率仅 4.0%（8/200），HOLD 子类靠容差判分仍得 92.5%，其余相位 0–32.5%。[事实]

## 3. 解释与边界

- **单 seed**：Qwen 只训练了 1 个 seed；0.5B 的方差未知，不能给区间。
- **步数预算**：400 步是“与 Phi-2 对齐”的预算，不是“0.5B 收敛”的预算；若给 0.5B 更多步数/数据，结论可能变化。论文必须写“under the same 330-example, 400-step budget”。
- **tokenizer 警告**：transformers 4.57 对 Qwen2.5 tokenizer 的 regex 有已知警告（`fix_mistral_regex=True`）；训练/推理使用同一 tokenizer，内部一致，但可能影响绝对性能。[待核]
- **Q4 反而提高 basic（1.7→16.2）**：这是欠拟合模型在量化后输出分布漂移的副产物，不应解释为“Q4 更好”；phase 的 −14pp 才是主结论。[推断]

## 4. 产物与复现

```bash
# 训练（400 步，约 30 min，峰值 4.4GB）
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 ./.venv/Scripts/python.exe src/training/train_qlora.py

# 合并 + FP16 GGUF + Q8/Q4
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 ./.venv/Scripts/python.exe src/training/merge_and_quantize.py
./.venv/Scripts/python.exe llama.cpp/convert_hf_to_gguf.py phi2-qwen05b_v5-merged \
  --outtype f16 --outfile qwen05b-v5-fp16.gguf
./llama.cpp/build/bin/llama-quantize.exe qwen05b-v5-fp16.gguf qwen05b-v5-Q8_0.gguf Q8_0
./llama.cpp/build/bin/llama-quantize.exe qwen05b-v5-fp16.gguf qwen05b-v5-Q4_K_M.gguf Q4_K_M

# 评测
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model qwen05b-v5-Q8_0.gguf --label qwen05b-v5-LoRA-Q8 --testset all
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model qwen05b-v5-Q4_K_M.gguf --label qwen05b-v5-LoRA-Q4 --testset all
```

- 基座：`models/Qwen2.5-0.5B-Instruct/`（ModelScope 下载，988,097,824 B）。
- Adapter：`adapters/dmpc_qwen05b_v5/`（2.19MB）。
- 结果：`evaluation/results_v2/qwen05b-v5-LoRA-Q{8,4}_*`。
- 训练日志：`runs/train_qwen05b_v5/`、`/tmp/qwen_train.log`。
