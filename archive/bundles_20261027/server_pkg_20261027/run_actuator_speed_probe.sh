#!/usr/bin/env bash
# 执行器降速 probe：forced_start=600、tau=2.0、baseline、seed 21、2500 集。
# speed0.5 = 课程速度乘 0.5（3/4/5 m/s）；speed0.7 = 乘 0.7（4.2/5.6/7 m/s）。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
SEED="${SEED:-21}"
EPISODES="${EPISODES:-2500}"
EPISODE_LEN="${EPISODE_LEN:-600}"
TAU="${TAU:-2.0}"
ACCEL_MAX="${ACCEL_MAX:-1.3}"
FORCED_START="${FORCED_START:-600}"

mkdir -p logs

run_probe () {
  local tag="$1"; local scale="$2"
  local results="results_3d_actuator_speed${tag}"
  local log="logs/actuator_speed${tag}_$(date +%Y%m%d_%H%M%S).log"
  local args=(
    --results-dir "$results"
    --methods baseline
    --seeds "$SEED"
    --episodes "$EPISODES"
    --episode-len "$EPISODE_LEN"
    --actuator-tau "$TAU"
    --actuator-accel-max "$ACCEL_MAX"
    --curriculum-forced-start-step "$FORCED_START"
    --curriculum-speed-scale "$scale"
  )
  if [[ -n "${DEVICE:-}" ]]; then args+=(--device "$DEVICE"); fi
  echo "命令: $PYTHON experiment_core_3d.py ${args[*]}"
  "$PYTHON" experiment_core_3d.py "${args[@]}" 2>&1 | tee "$log"
}

run_probe 05 0.5
run_probe 07 0.7

echo "Probe 完成。看两个 run 的日志里 FULL100 是否出现非零。"
