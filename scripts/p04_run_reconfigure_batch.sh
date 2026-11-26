#!/usr/bin/env bash
# Run all four RECONFIGURE-only episodes for one model.
# Usage:
#   PREFIX=R_v5 PHI2_MODEL=phi2-phased-v5-q5_k_m.gguf bash scripts/p04_run_reconfigure_batch.sh
set -e
PREFIX="${PREFIX:?PREFIX}"
START="${START:-0}"
END="${END:-3}"
for i in $(seq "$START" "$END"); do
  TAG=$(printf "%s_e%02d" "$PREFIX" "$i")
  echo "===== $TAG ====="
  bash scripts/p04_run_reconfigure_episode.sh "$TAG" "$i"
done
echo "RECONFIGURE_BATCH_DONE $PREFIX $START-$END"
