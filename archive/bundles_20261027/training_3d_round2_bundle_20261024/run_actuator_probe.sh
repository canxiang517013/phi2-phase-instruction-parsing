#!/usr/bin/env bash
# 执行器课程对齐 probe：tau=2.0、baseline、seed 21、2500 集。
# 两个配置各 1 个 run：
#   probe400：leader 强制起步 150 -> 400（给约 40 s 集结）
#   probe600：leader 强制起步 150 -> 600（给约 60 s 集结）
# 目的：确认 tau=2.0 下 FULL100 能否从 0% 变为非零；不产生可报告主结果。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
SEED="${SEED:-21}"
EPISODES="${EPISODES:-2500}"
EPISODE_LEN="${EPISODE_LEN:-600}"
TAU="${TAU:-2.0}"
ACCEL_MAX="${ACCEL_MAX:-1.3}"

mkdir -p logs

run_probe () {
  local tag="$1"; local forced="$2"
  local results="results_3d_actuator_probe${tag}"
  local log="logs/actuator_probe${tag}_$(date +%Y%m%d_%H%M%S).log"
  local args=(
    --results-dir "$results"
    --methods baseline
    --seeds "$SEED"
    --episodes "$EPISODES"
    --episode-len "$EPISODE_LEN"
    --actuator-tau "$TAU"
    --actuator-accel-max "$ACCEL_MAX"
    --curriculum-forced-start-step "$forced"
  )
  if [[ -n "${DEVICE:-}" ]]; then args+=(--device "$DEVICE"); fi
  echo "命令: $PYTHON experiment_core_3d.py ${args[*]}"
  "$PYTHON" experiment_core_3d.py "${args[@]}" 2>&1 | tee "$log"
}

run_probe 400 400
run_probe 600 600

cat <<EOF

Probe 完成。看每个 run 的日志/结果：
- FULL100 是否出现非零（目标：>0，最好 >50%）；
- ACQ100 是否仍在 ep 1100-1800 后达到 100%；
- 若 probe400 已 FULL>0，用 400 作为 3-seed 重训的课程设置；
- 若 probe600 仍为 0，问题不只是起步时机，需要降 leader 速度或加动作前馈。
EOF
