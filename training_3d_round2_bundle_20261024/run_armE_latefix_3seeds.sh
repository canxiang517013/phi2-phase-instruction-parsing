#!/usr/bin/env bash
# Arm E: prompt 修复 + late>=1600 + late 最小有效变化 0.3%
# 目的：同时解决 late 的两个阻塞点（越权参数 + 平滑后变化 <1%），检验 late 通道能否真正生效。
# baseline 复用 Arm A（results_3d_fix_prompt，同 3 seeds，同环境）。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_fix_late_threshold}"
SEEDS="${SEEDS:-21 618 2024}"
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
LOG="logs/armE_latefix_$(date +%Y%m%d_%H%M%S).log"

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

Arm E 完成。先看机制门槛，再看性能：
  python analyze_3d_protocol.py --results-dir $RESULTS_DIR
- late_applied > 0 才算 late 通道真正生效；
- 若仍为 0，查 llm_calls.jsonl 的 rejection_reason（应为 minimum_effective_change 之外的其它原因）；
- 性能比较用 results_3d_fix_prompt 的 baseline 同 seed 结果。
EOF
