#!/usr/bin/env bash
# Arm A: prompt fix only (phase_aware + baseline, 3 seeds)
# 目的：让 LLM 只看到白名单内参数，验证 late 通道是否从 0 生效恢复。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_fix_prompt}"
SEEDS="${SEEDS:-21 618 2024}"
EPISODES="${EPISODES:-2500}"
EPISODE_LEN="${EPISODE_LEN:-600}"
OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
LLM_MODEL="${LLM_MODEL:-deepseek-r1:14b}"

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
LOG="logs/fix_prompt_$(date +%Y%m%d_%H%M%S).log"

ARGS=(
  --results-dir "$RESULTS_DIR"
  --methods phase_aware baseline
  --seeds "${SEED_ARR[@]}"
  --episodes "$EPISODES"
  --episode-len "$EPISODE_LEN"
  --ollama-url "$OLLAMA_URL"
  --llm-model "$LLM_MODEL"
  --prompt-only-allowed
  --resume
)
if [[ -n "${DEVICE:-}" ]]; then
  ARGS+=(--device "$DEVICE")
fi

echo "命令: $PYTHON experiment_core_3d.py ${ARGS[*]}"
echo "日志: $LOG"
"$PYTHON" experiment_core_3d.py "${ARGS[@]}" 2>&1 | tee "$LOG"

cat <<EOF

Arm A 完成。检查 late 通道是否恢复：
  python ../scripts/analyze_3d_protocol.py --results-dir $RESULTS_DIR
重点看 analysis_summary.md 的 late_applied 是否 > 0。

注意：本 arm 的 baseline 与 10-seed 协议完全同配置，
若不想重跑，可用 RESULTS_DIR=$RESULTS_DIR 只跑 phase_aware，
再从 results_3d_paper 复用 baseline 结果做配对比较。
EOF
