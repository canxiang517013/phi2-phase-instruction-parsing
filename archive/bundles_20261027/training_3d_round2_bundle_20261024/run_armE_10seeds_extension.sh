#!/usr/bin/env bash
# Arm E 扩到 10 seeds：在 Arm E 的 3 个种子上追加 7 个（同代码、同配置）。
# 只在 Arm E 的 late_applied > 0 且 3-seed 无退化时才运行。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_fix_late_threshold}"
SEEDS="${SEEDS:-7 999 31415 456 789 555 8888}"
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
LOG="logs/armE_10seeds_$(date +%Y%m%d_%H%M%S).log"

ARGS=(
  --results-dir "$RESULTS_DIR"
  --methods phase_aware
  --seeds "${SEED_ARR[@]}"
  --episodes "$EPISODES"
  --episode-len "$EPISODE_LEN"
  --ollama-url "$OLLAMA_URL"
  --llm-model "$LLM_MODEL"
  --prompt-only-allowed
  --mid-late-min-episode "$LATE_MIN_EPISODE"
  --late-min-effective-change "$LATE_MIN_CHANGE"
  --resume
)
if [[ -n "${DEVICE:-}" ]]; then
  ARGS+=(--device "$DEVICE")
fi

echo "命令: $PYTHON experiment_core_3d.py ${ARGS[*]}"
echo "日志: $LOG"
"$PYTHON" experiment_core_3d.py "${ARGS[@]}" 2>&1 | tee "$LOG"

cat <<EOF

Arm E 10 seeds 完成。配对比较：
  baseline 取 results_3d_paper 的 10 seeds（同协议、同环境、无 prompt 修复）；
  phase 取 $RESULTS_DIR 的 10 个 run。
建议用 analyze_3d_protocol.py 分别导出 per-seed 后合并，或把两个目录的 run 复制到同一临时目录再分析。
EOF
