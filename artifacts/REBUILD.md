# artifacts/REBUILD.md：大文件重建命令

> 目的：大文件移到 `F:/phi2_artifacts/` 后，任何 GGUF/merged 都能从 adapter + 基座重建。
> 记录：adapter、基座版本、转换/量化命令、llama.cpp build、SHA256。

## Phi-2 v5（原始/复量化）

```bash
# base: models/phi-2；adapter: adapters/dmpc_v5
PHI2_VER=v5 python src/training/merge_and_quantize.py          # -> phi2-v5-merged/
python llama.cpp/convert_hf_to_gguf.py phi2-v5-merged --outtype f16 --outfile v5-fp16.gguf
for q in Q8_0 Q6_K Q5_K_M Q4_K_M; do
  llama-quantize v5-fp16.gguf v5-${q}.gguf ${q}
done
```

## Phi-2 v5 3 seeds（服务器矩阵）

```bash
for s in 20261027 20261028 20261029; do
  PHI2_VER=v5 PHI2_SEED=$s python src/training/train_qlora.py
  PHI2_VER=v5 PHI2_SEED=$s python src/training/merge_and_quantize.py
  python llama.cpp/convert_hf_to_gguf.py phi2-v5_s${s}-merged --outtype f16 --outfile v5_s${s}-fp16.gguf
  for q in Q8_0 Q6_K Q5_K_M Q4_K_M; do llama-quantize v5_s${s}-fp16.gguf v5_s${s}-${q}.gguf ${q}; done
done
```

## Qwen2.5-0.5B B1b

```bash
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 python src/training/train_qlora.py
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 python src/training/merge_and_quantize.py
python llama.cpp/convert_hf_to_gguf.py phi2-qwen05b_v5-merged --outtype f16 --outfile qwen05b-v5-fp16.gguf
llama-quantize qwen05b-v5-fp16.gguf qwen05b-v5-Q8_0.gguf Q8_0
llama-quantize qwen05b-v5-fp16.gguf qwen05b-v5-Q4_K_M.gguf Q4_K_M
```

## 注意

- 旧 `phi2-v5-q4_k_m.gguf`（2026-09-06）构建记录缺失，**不要**用它重建；只用同 adapter 复量化 `v5ctrl-*`。
- 量化档位与 llama.cpp build 必须记录；不同 build 的 Q4 可能不可复现（见 `evaluation/quant_replication_20261028.md`）。
- 重建后先跑 `src/evaluation/eval_run.py --testset phase`，与 `evaluation/results_v2/` 对齐再替换。
