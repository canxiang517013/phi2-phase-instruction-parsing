#!/usr/bin/env bash
# 生成 Arm F / Arm G 的配对分析（baseline 来自本包 baseline_3seeds）
set -euo pipefail
cd "$(dirname "$0")"

PYTHON="${PYTHON:-python3}"

if [[ ! -d baseline_3seeds ]]; then
  echo "错误: 缺少 baseline_3seeds/（应包含 baseline_seed21/618/2024）" >&2
  exit 1
fi

for arm in F:nobounds_late03 G:bounds_nolate; do
  tag="${arm%%:*}"; dir="${arm##*:}"
  results="results_3d_arm${tag}_${dir}"
  if [[ ! -d "$results" ]]; then
    echo "跳过 Arm $tag：$results 不存在"
    continue
  fi
  echo "== 分析 Arm $tag =="
  "$PYTHON" analyze_3d_protocol.py \
    --results-dir "$results" \
    --extra-dir baseline_3seeds \
    --out-dir "analysis_arm${tag}"
done

echo "完成：analysis_armF/、analysis_armG/（若对应结果目录存在）"
