#!/usr/bin/env bash
# Arm F：关掉参数边界显示 + late 阈值 0.3%（隔离 late 阈值的影响）
# 与 Arm B 的唯一差异：late 最小有效变化 1.0% -> 0.3%，因此 late 会真正生效。
# baseline 复用 Arm A（results_3d_fix_prompt）。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_armF_nobounds_late03}"
SEEDS="${SEEDS:-21 618 2024}"
EPISODES="${EPISODES:-2500}"
EPISODE_LEN="${EPISODE_LEN:-600}"
OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
LLM_MODEL="${LLM_MODEL:-deepseek-r1:14b}"
LATE_MIN_EPISODE="${LATE_MIN_EPISODE:-1600}"
LATE_MIN_CHANGE="${LATE_MIN_CHANGE:-0.3}"

read -r -a SEED_ARR <<< "$SEEDS"

if ! curl -fsS --max-time 5 "$OLLAMA_URL/api/tags" >/dev/null; then
  echo "错误: Ollama 不可达 ($OLLAMA_URL)。" >&2
  exit 1
fi
mkdir -p logs
LOG="logs/armF_$(date +%Y%m%d_%H%M%S).log"

ARGS=(
  --results-dir "$RESULTS_DIR"
  --methods phase_aware
  --seeds "${SEED_ARR[@]}"
  --episodes "$EPISODES"
  --episode-len "$EPISODE_LEN"
  --ollama-url "$OLLAMA_URL"
  --llm-model "$LLM_MODEL"
  --prompt-only-allowed
  --prompt-hide-bounds
  --mid-late-min-episode "$LATE_MIN_EPISODE"
  --late-min-effective-change "$LATE_MIN_CHANGE"
  --resume
)
if [[ -n "${DEVICE:-}" ]]; then ARGS+=(--device "$DEVICE"); fi

echo "命令: $PYTHON experiment_core_3d.py ${ARGS[*]}"
"$PYTHON" experiment_core_3d.py "${ARGS[@]}" 2>&1 | tee "$LOG"

cat <<EOF

Arm F 完成。判定：
- late_applied > 0 且性能接近 B（1.246 m）→ bounds 提示是 E 退化的主因；- late_applied > 0 且性能接近 E（3.08 m，3 seeds）→ late 更新本身有害。
baseline 取 results_3d_fix_prompt 同 seed。
EOF
