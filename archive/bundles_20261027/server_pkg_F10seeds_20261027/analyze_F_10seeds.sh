#!/usr/bin/env bash
# Arm F 10 seeds 预注册分析：只检验 final_pairwise_error 与 auc_pairwise_error（Holm 2 项）
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"
RESULTS_DIR="${RESULTS_DIR:-results_3d_armF_nobounds_late03}"
BASELINE_DIR="${BASELINE_DIR:-baseline_10seeds}"

if [[ ! -d "$BASELINE_DIR" ]]; then
  echo "错误: 缺少 $BASELINE_DIR" >&2
  exit 1
fi

echo "== late 生效统计 =="
"$PYTHON" check_late.py "$RESULTS_DIR"

echo "== 预注册两指标配对分析 =="
"$PYTHON" analyze_3d_protocol.py \
  --results-dir "$RESULTS_DIR" \
  --extra-dir "$BASELINE_DIR" \
  --out-dir analysis_armF_10seeds \
  --metrics final_pairwise_error,auc_pairwise_error

echo "完成：analysis_armF_10seeds/analysis_summary.md"
