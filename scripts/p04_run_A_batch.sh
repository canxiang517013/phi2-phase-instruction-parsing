#!/bin/bash
# Run experiment-A episodes sequentially. Usage:
#   PREFIX=A_v5 START=0 END=19 bash p04_run_A_batch.sh
PREFIX="${PREFIX:?PREFIX}"
START="${START:-0}"
END="${END:-19}"
for i in $(seq "$START" "$END"); do
  TAG=$(printf "%s_e%02d" "$PREFIX" "$i")
  echo "===== $TAG ====="
  bash scripts/p04_run_episode_A.sh "$TAG" "$i"
  echo "RET=$? $TAG"
done
echo "BATCH_DONE $PREFIX $START-$END"
