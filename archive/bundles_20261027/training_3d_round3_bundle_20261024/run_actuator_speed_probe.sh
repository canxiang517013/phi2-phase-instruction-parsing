#!/usr/bin/env bash
# 执行器降速 probe：forced_start=600、tau=2.0、baseline、seed 21、2500 集。
# 两个速度尺度：
#   speed0.5：leader 3/4/5 m/s（原 6/8/10 的一半）
#   speed0.7：leader 4.2/5.6/7 m/s
# 目的：forced_start 600 已能让 ACQ=100%，但 FULL=0；检验是否 leader 速度过快。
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

cat <<EOF

Probe 完成。判定：
- FULL100 > 0：速度是主因，选对应 scale 跑 3 seeds（baseline + phase）；
- FULL100 仍为 0 但 ACQ=100%：需要动作前馈/平滑，或继续降到 0.3；
- ACQ 也下降：速度过低导致 follower 与 leader 的运动学差异变小，需重新调课程。
EOF
