# dmpc_v5ctrl — dmpc_v5 的复量化控制副本

> 这不是一次新的训练，而是 `adapters/dmpc_v5/` 的**逐字节副本**，用于“同一 adapter 重新量化”的对照实验。

## 1. 为什么存在

`merge_and_quantize.py` 通过 `PHI2_VER` 决定 adapter 目录和输出名。把 `dmpc_v5` 复制成 `dmpc_v5ctrl` 后，设 `PHI2_VER=v5ctrl` 就能生成 `phi2-v5ctrl-merged/`、`v5ctrl-fp16.gguf`、`v5ctrl-Q8_0.gguf`、`v5ctrl-Q4_K_M.gguf`，**不会覆盖**原始的 `dmpc_v5` 及其 GGUF。

## 2. 来源

| 项 | 值 |
|---|---|
| 源 adapter | `adapters/dmpc_v5/`（2026-10-15 本机复训的 v5 权重） |
| 创建时间 | 2026-10-26 |
| 基座 | `models/phi-2`（Phi-2 2.7B） |
| LoRA | r=8, alpha=16, dropout=0.05, targets=`q_proj,k_proj,v_proj,dense` |
| 用途 | Q4 悬崖复现：同一 adapter、同一工具链重新合并/量化 |

## 3. 结果（phase_200，v2 评测器）

| 模型 | phase 主指标 |
|---|---|
| v5ctrl-Q8_0 | 58.5%（117/200） |
| v5ctrl-Q4_K_M | 52.5%（105/200） |
| Δ(Q4−Q8) | **−6.0pp**（McNemar p=0.043） |

- 旧 `phi2-v5-q4_k_m.gguf`（2026-09-06 产物）重跑仍是 41.5%，Q8 58.0%；因此 16.5pp 的“悬崖”不能从同一 adapter 复现，差异被隔离在旧量化产物本身。
- 详细对照见 `evaluation/quant_replication_20261028.md`。

## 4. 重建命令

```bash
cp -r adapters/dmpc_v5 adapters/dmpc_v5ctrl
PHI2_VER=v5ctrl python src/training/merge_and_quantize.py
python llama.cpp/convert_hf_to_gguf.py phi2-v5ctrl-merged \
  --outtype f16 --outfile v5ctrl-fp16.gguf
./llama.cpp/build/bin/llama-quantize.exe v5ctrl-fp16.gguf v5ctrl-Q8_0.gguf Q8_0
./llama.cpp/build/bin/llama-quantize.exe v5ctrl-fp16.gguf v5ctrl-Q4_K_M.gguf Q4_K_M
python src/evaluation/eval_run.py --model v5ctrl-Q8_0.gguf --label v5ctrl-Q8_0 --testset phase
python src/evaluation/eval_run.py --model v5ctrl-Q4_K_M.gguf --label v5ctrl-Q4_K_M --testset phase
```

> 权重当前未入库（untracked）。clone 后若缺少 `adapter_model.safetensors`，直接从 `adapters/dmpc_v5/` 复制即可（两者应完全一致）。
