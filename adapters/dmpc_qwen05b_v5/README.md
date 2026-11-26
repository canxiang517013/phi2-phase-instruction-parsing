# dmpc_qwen05b_v5 — Qwen2.5-0.5B-Instruct LoRA（B1b 公平外部基线）

> 本目录是 **B1b 公平基线**，不是主模型。主模型是 `adapters/dmpc_v5/`（Phi-2 2.7B）。

## 1. 来源与用途

| 项 | 值 |
|---|---|
| 基座 | `models/Qwen2.5-0.5B-Instruct`（Qwen2.5-0.5B-Instruct） |
| 训练数据 | `datasets/dataset_phased_v5.jsonl`（330 条，与 Phi-2 v5 完全相同） |
| 训练预算 | 400 步、10 epoch、batch=1；与 Phi-2 v5 的 400 步/LoRA r=8 对齐 |
| LoRA | r=8, alpha=16, dropout=0.05, targets=`q_proj,k_proj,v_proj,o_proj` |
| 产物 | `adapter_model.safetensors`（约 2.1MB）+ tokenizer |
| 运行记录 | `runs/train_qwen05b_v5/checkpoint-400/`（含 `trainer_state.json`，最终 loss 0.1253） |
| 用途 | 回答“同数据/同步数预算下，0.5B 能否替代 2.7B” |

## 2. 结果（phase_200 / basic_240，v2 评测器）

| 档位 | basic | phase |
|---|---|---|
| Q8_0 | 1.7% | 35.5% |
| Q4_K_M | 16.2% | 21.5% |

- Q4−Q8 phase = **−14.0pp**（p=8.4e-6，单 seed）；同预算 Phi-2 v5 的服务器 3-seed phase 为 68.0–93.0%，basic 100%。
- 详细口径与对照见 `evaluation/b1b_qwen_baseline.md`。
- ⚠ 单 seed、400 步，只能说明“该预算下 0.5B 欠拟合”，不能说明 0.5B 收敛后的上限。

## 3. 重建命令

权重当前未入库（untracked）。若 clone 后缺少 `adapter_model.safetensors`，按以下命令重建（以仓库根为 cwd）：

```bash
# 1) 训练（需要 models/Qwen2.5-0.5B-Instruct）
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 python src/training/train_qlora.py

# 2) 合并（CPU）
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 python src/training/merge_and_quantize.py

# 3) 转 GGUF + 量化
python llama.cpp/convert_hf_to_gguf.py phi2-qwen05b_v5-merged \
  --outtype f16 --outfile qwen05b-v5-fp16.gguf
./llama.cpp/build/bin/llama-quantize.exe qwen05b-v5-fp16.gguf qwen05b-v5-Q8_0.gguf Q8_0
./llama.cpp/build/bin/llama-quantize.exe qwen05b-v5-fp16.gguf qwen05b-v5-Q4_K_M.gguf Q4_K_M

# 4) 评测
python src/evaluation/eval_run.py --model qwen05b-v5-Q8_0.gguf \
  --label qwen05b-v5-LoRA-Q8 --testset all
python src/evaluation/eval_run.py --model qwen05b-v5-Q4_K_M.gguf \
  --label qwen05b-v5-LoRA-Q4 --testset all
```

> 注：`merge_and_quantize.py` 默认打印的 FP16 文件名是 `qwen05b_v5-fp16.gguf`（下划线）；
> 上面用 `convert_hf_to_gguf.py` 显式指定为仓库现有的 `qwen05b-v5-fp16.gguf`（连字符），二者等价。
