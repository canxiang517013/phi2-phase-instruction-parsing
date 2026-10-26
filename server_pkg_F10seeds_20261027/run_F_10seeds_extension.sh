#!/usr/bin/env bash
# Arm F 扩到 10 seeds：只跑新增的 7 个种子（21/618/2024 已在包内，--resume 会跳过）
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_armF_nobounds_late03}"
SEEDS="${SEEDS:-7 999 31415 456 789 555 8888}"
EPISODES="${EPISODES:-2500}"
EPISODE_LEN="${EPISODE_LEN:-600}"
OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
LLM_MODEL="${LLM_MODEL:-deepseek-r1:14b}"
LATE_MIN_EPISODE="${LATE_MIN_EPISODE:-1600}"
LATE_MIN_CHANGE="${LATE_MIN_CHANGE:-0.3}"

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
LOG="logs/F10_$(date +%Y%m%d_%H%M%S).log"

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
echo "日志: $LOG"
"$PYTHON" experiment_core_3d.py "${ARGS[@]}" 2>&1 | tee "$LOG"

echo "当前 F 臂 run 数：$(ls -d "$RESULTS_DIR"/phase_aware_seed* 2>/dev/null | wc -l)（应为 10）"
echo "下一步：bash analyze_F_10seeds.sh"
