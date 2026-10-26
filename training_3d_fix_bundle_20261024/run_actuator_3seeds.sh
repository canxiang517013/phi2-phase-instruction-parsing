#!/usr/bin/env bash
# Arm C: 一阶执行器滞后（tau=2.0 s, accel cap=1.3 m/s^2）
# 目的：复现 PX4 速度环的 ~11 s 满速爬升，检验 sim-to-sim gap 是否收敛。
# 该 arm 不加 prompt 修复，用于单独隔离执行器动力学的影响。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_actuator}"
SEEDS="${SEEDS:-21 618 2024}"
EPISODES="${EPISODES:-2500}"
EPISODE_LEN="${EPISODE_LEN:-600}"
OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
LLM_MODEL="${LLM_MODEL:-deepseek-r1:14b}"
TAU="${TAU:-2.0}"
ACCEL_MAX="${ACCEL_MAX:-1.3}"

read -r -a SEED_ARR <<< "$SEEDS"

if ! curl -fsS --max-time 5 "$OLLAMA_URL/api/tags" >/dev/null; then
  echo "错误: Ollama 不可达 ($OLLAMA_URL)。先启动: ollama serve" >&2
  exit 1
fi
if ! curl -fsS --max-time 5 "$OLLAMA_URL/api/tags" | grep -q "\"$LLM_MODEL\""; then
  echo "错误: Ollama 中找不到模型 $LLM_MODEL。先执行: ollama pull $LLM_MODEL" >&2
  exit 1
fi

echo "预热 Ollama 模型..."
curl -fsS --max-time 300 "$OLLAMA_URL/api/generate" \
  -H 'Content-Type: application/json' \
  -d "{\"model\":\"$LLM_MODEL\",\"prompt\":\"ping\",\"stream\":false}" >/dev/null || true

mkdir -p logs
LOG="logs/actuator_$(date +%Y%m%d_%H%M%S).log"

ARGS=(
  --results-dir "$RESULTS_DIR"
  --methods phase_aware baseline
  --seeds "${SEED_ARR[@]}"
  --episodes "$EPISODES"
  --episode-len "$EPISODE_LEN"
  --ollama-url "$OLLAMA_URL"
  --llm-model "$LLM_MODEL"
  --actuator-tau "$TAU"
  --actuator-accel-max "$ACCEL_MAX"
  --resume
)
if [[ -n "${DEVICE:-}" ]]; then
  ARGS+=(--device "$DEVICE")
fi

echo "命令: $PYTHON experiment_core_3d.py ${ARGS[*]}"
echo "日志: $LOG"
"$PYTHON" experiment_core_3d.py "${ARGS[@]}" 2>&1 | tee "$LOG"

cat <<EOF

Arm C 完成。验收：
- 训练环境里 per-axis 速度爬升应约 0.73 m/s^2、满速约 11 s；
- 若编队仍 100% 且误差与旧环境接近，说明滞后不足以制造区分度；
- 下一步再把训练好的策略接回 AirSim 桥接，复测 25 m 编队阈值。
EOF
