#!/bin/bash
# Copy the 9 P0-4 episode logs (v5 Q5 / v5 Q4 / Qwen Q8) into the repo results directory.
set -e
D="/mnt/d/2026-2027/Phi-2 QLoRA/results/p04_sim_20261029"
mkdir -p "$D"
for t in v5q5_e1 v5q5_e2 v5q5_e3 q4_e1 q4_e2 q4_e3 qwen_e1 qwen_e2 qwen_e3; do
  cp "/tmp/commander_${t}.jsonl" "$D/" 2>/dev/null || true
  cp "/tmp/mappo_${t}.jsonl" "$D/" 2>/dev/null || true
  cp "/tmp/p04_${t}.log" "$D/" 2>/dev/null || true
done
ls -1 "$D" | wc -l
du -sh "$D"
