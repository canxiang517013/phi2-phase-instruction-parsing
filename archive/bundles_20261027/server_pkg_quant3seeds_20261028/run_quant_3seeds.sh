#!/usr/bin/env bash
# 3-seed v5 QLoRA training + 5-tier quantization + 600-item evaluation.
# Run at the repository root on the server, after activating the QLoRA env.
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
SEEDS="20261027 20261028 20261029"
TIERS="Q8_0 Q6_K Q5_K_M Q4_K_M"
TESTSETS="basic phase robust"
if [[ -x "./llama.cpp/build/bin/llama-quantize" ]]; then
  QUANTIZE="./llama.cpp/build/bin/llama-quantize"
elif [[ -f "./llama.cpp/build/bin/llama-quantize.exe" ]]; then
  QUANTIZE="./llama.cpp/build/bin/llama-quantize.exe"
else
  QUANTIZE="./llama.cpp/build/bin/llama-quantize"
fi

if [[ ! -f "models/phi-2/config.json" ]]; then
  echo "错误: 缺少 models/phi-2（基座模型）" >&2
  exit 1
fi
if [[ ! -f "datasets/dataset_phased_v5.jsonl" ]]; then
  echo "错误: 缺少 datasets/dataset_phased_v5.jsonl" >&2
  exit 1
fi
if [[ ! -f "llama.cpp/convert_hf_to_gguf.py" ]]; then
  echo "错误: 缺少 llama.cpp/convert_hf_to_gguf.py（先准备 llama.cpp）" >&2
  exit 1
fi
if [[ ! -x "$QUANTIZE" && ! -f "$QUANTIZE" ]]; then
  echo "错误: 缺少 $QUANTIZE（先编译 llama.cpp）" >&2
  exit 1
fi

mkdir -p logs

for seed in $SEEDS; do
  echo "===== seed $seed: train ====="
  PHI2_SEED="$seed" PHI2_VER=v5 PHI2_DATA=dataset_phased_v5.jsonl \
    "$PYTHON" src/training/train_qlora.py 2>&1 | tee "logs/train_v5_s${seed}.log"

  echo "===== seed $seed: merge ====="
  PHI2_SEED="$seed" PHI2_VER=v5 \
    "$PYTHON" src/training/merge_and_quantize.py 2>&1 | tee "logs/merge_v5_s${seed}.log"

  echo "===== seed $seed: FP16 GGUF ====="
  "$PYTHON" llama.cpp/convert_hf_to_gguf.py "phi2-v5_s${seed}-merged" \
    --outtype f16 --outfile "v5_s${seed}-fp16.gguf" 2>&1 | tee "logs/gguf_v5_s${seed}.log"

  for tier in $TIERS; do
    echo "===== seed $seed: quantize $tier ====="
    "$QUANTIZE" "v5_s${seed}-fp16.gguf" "v5_s${seed}-${tier}.gguf" "$tier" \
      2>&1 | tee "logs/quant_v5_s${seed}_${tier}.log"
  done

  echo "===== seed $seed: evaluate ====="
  # FP16 约 4 s/条，只跑 phase 作为量化上界参考
  "$PYTHON" src/evaluation/eval_run.py \
    --model "v5_s${seed}-fp16.gguf" --label "v5_s${seed}-FP16" --testset phase \
    2>&1 | tee "logs/eval_v5_s${seed}_FP16_phase.log"
  for ts in $TESTSETS; do
    for tier in $TIERS; do
      "$PYTHON" src/evaluation/eval_run.py \
        --model "v5_s${seed}-${tier}.gguf" --label "v5_s${seed}-${tier}" --testset "$ts" \
        2>&1 | tee "logs/eval_v5_s${seed}_${tier}_${ts}.log"
    done
  done
done

echo "===== summary ====="
"$PYTHON" scripts/summarize_quant_seeds.py > evaluation/quant_3seeds_summary.md
cat evaluation/quant_3seeds_summary.md
echo "完成。需要回传：evaluation/results_v2/v5_s*-*_results.jsonl、evaluation/quant_3seeds_summary.md、logs/"
