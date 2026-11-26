#!/usr/bin/env bash
# 优化后快速验收：400 episodes，单种子，静态阶段缩短到 100 集，
# 用于在服务器上先确认"编队获取 + 跟踪 + 首次成功"能出现。
# 预计 4090 上 3-5 分钟；CPU 上约 5-8 分钟。
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_probe_opt}"
SEED="${SEED:-21}"

mkdir -p logs
LOG="logs/probe_opt_$(date +%Y%m%d_%H%M%S).log"

ARGS=(
  --results-dir "$RESULTS_DIR"
  --methods baseline
  --seeds "$SEED"
  --episodes 400
  --episode-len 600
  --curriculum-static-episodes 100
  --curriculum-forced-start-step 150
)
if [[ -n "${DEVICE:-}" ]]; then
  ARGS+=(--device "$DEVICE")
fi

echo "命令: $PYTHON experiment_core_3d.py ${ARGS[*]}"
echo "日志: $LOG"
"$PYTHON" experiment_core_3d.py "${ARGS[@]}" 2>&1 | tee "$LOG"

echo
echo "验收标准（第 300-400 集滚动窗口）："
echo "  - 编队获取率 ACQ100 > 80%"
echo "  - 跟随误差 < 10 m"
echo "  - FULL100 出现非零（理想 > 50%）"
echo "若未达到，先不要开 3 种子正式训练，把日志和 results.json 发回分析。"
