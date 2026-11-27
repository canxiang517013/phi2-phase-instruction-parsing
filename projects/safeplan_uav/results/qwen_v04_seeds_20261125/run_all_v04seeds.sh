#!/usr/bin/env bash
# 2026-11-25: v0.4 seed reruns (fields/nofields x 2 seeds) + disjoint-dev eval, on server.
# All paths are fixed literals (no variable expansion into command names).
set -euo pipefail
source ~/miniconda3/etc/profile.d/conda.sh
conda activate syc_phi2
cd /home/abc/桌面/syc/syc_qwen_v04_20261120

echo "== data integrity check =="
sha256sum data/train_v04_fields.jsonl data/train_v04_nofields.jsonl

echo "== train fields seed=20261125 =="
python scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py \
  --data data/train_v04_fields.jsonl \
  --output results/run_fields_s20261125 \
  --adapter results/adapter_fields_s20261125 \
  --seed 20261125 --max-steps 100 2>&1 | tee /home/abc/桌面/syc/syc_qwen_v04_seeds_20261125/train_fields_s20261125.log | tail -2

echo "== train nofields seed=20261125 =="
python scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py \
  --data data/train_v04_nofields.jsonl \
  --output results/run_nofields_s20261125 \
  --adapter results/adapter_nofields_s20261125 \
  --seed 20261125 --max-steps 100 2>&1 | tee /home/abc/桌面/syc/syc_qwen_v04_seeds_20261125/train_nofields_s20261125.log | tail -2

echo "== train fields seed=20261126 =="
python scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py \
  --data data/train_v04_fields.jsonl \
  --output results/run_fields_s20261126 \
  --adapter results/adapter_fields_s20261126 \
  --seed 20261126 --max-steps 100 2>&1 | tee /home/abc/桌面/syc/syc_qwen_v04_seeds_20261125/train_fields_s20261126.log | tail -2

echo "== train nofields seed=20261126 =="
python scripts/train_qwen05b_repair_sft_smoke_v03_20261119.py \
  --data data/train_v04_nofields.jsonl \
  --output results/run_nofields_s20261126 \
  --adapter results/adapter_nofields_s20261126 \
  --seed 20261126 --max-steps 100 2>&1 | tee /home/abc/桌面/syc/syc_qwen_v04_seeds_20261125/train_nofields_s20261126.log | tail -2

cd /home/abc/桌面/syc/syc_qwen_v04_seeds_20261125

echo "== eval orig_fields =="
python eval_qwen_ablation_dev_20261120.py \
  --adapter /home/abc/桌面/syc/syc_qwen_v04_20261120/results/adapter_fields \
  --dev dev_v04_disjoint_fields.jsonl \
  --out eval_disjoint_orig_fields.jsonl \
  --summary eval_disjoint_orig_fields_summary.json \
  > eval_orig_fields.log 2>&1
tail -3 eval_orig_fields.log

echo "== eval orig_nofields =="
python eval_qwen_ablation_dev_20261120.py \
  --adapter /home/abc/桌面/syc/syc_qwen_v04_20261120/results/adapter_nofields \
  --dev dev_v04_disjoint_nofields.jsonl \
  --out eval_disjoint_orig_nofields.jsonl \
  --summary eval_disjoint_orig_nofields_summary.json \
  > eval_orig_nofields.log 2>&1
tail -3 eval_orig_nofields.log

echo "== eval fields_s20261125 =="
python eval_qwen_ablation_dev_20261120.py \
  --adapter /home/abc/桌面/syc/syc_qwen_v04_20261120/results/adapter_fields_s20261125 \
  --dev dev_v04_disjoint_fields.jsonl \
  --out eval_disjoint_fields_s20261125.jsonl \
  --summary eval_disjoint_fields_s20261125_summary.json \
  > eval_fields_s20261125.log 2>&1
tail -3 eval_fields_s20261125.log

echo "== eval nofields_s20261125 =="
python eval_qwen_ablation_dev_20261120.py \
  --adapter /home/abc/桌面/syc/syc_qwen_v04_20261120/results/adapter_nofields_s20261125 \
  --dev dev_v04_disjoint_nofields.jsonl \
  --out eval_disjoint_nofields_s20261125.jsonl \
  --summary eval_disjoint_nofields_s20261125_summary.json \
  > eval_nofields_s20261125.log 2>&1
tail -3 eval_nofields_s20261125.log

echo "== eval fields_s20261126 =="
python eval_qwen_ablation_dev_20261120.py \
  --adapter /home/abc/桌面/syc/syc_qwen_v04_20261120/results/adapter_fields_s20261126 \
  --dev dev_v04_disjoint_fields.jsonl \
  --out eval_disjoint_fields_s20261126.jsonl \
  --summary eval_disjoint_fields_s20261126_summary.json \
  > eval_fields_s20261126.log 2>&1
tail -3 eval_fields_s20261126.log

echo "== eval nofields_s20261126 =="
python eval_qwen_ablation_dev_20261120.py \
  --adapter /home/abc/桌面/syc/syc_qwen_v04_20261120/results/adapter_nofields_s20261126 \
  --dev dev_v04_disjoint_nofields.jsonl \
  --out eval_disjoint_nofields_s20261126.jsonl \
  --summary eval_disjoint_nofields_s20261126_summary.json \
  > eval_nofields_s20261126.log 2>&1
tail -3 eval_nofields_s20261126.log

echo DONE > /home/abc/桌面/syc/syc_qwen_v04_seeds_20261125/DONE
echo ALL_DONE
