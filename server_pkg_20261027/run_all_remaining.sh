#!/usr/bin/env bash
# 一键跑完剩余服务器任务：Arm F -> Arm G -> 执行器降速 probe -> 配对分析
# 预计总耗时约 1.7 h（F ~40 min、G ~40 min、probe ~22 min）。
set -euo pipefail
cd "$(dirname "$0")"

export PYTHON="${PYTHON:-python3}"

echo "===== 0/5 自检 ====="
"$PYTHON" test_round3_smoke.py

echo "===== 1/5 Arm F（无 bounds + late 0.3%）====="
bash run_armF_nobounds_late03_3seeds.sh
echo "--- late 生效统计 ---"
"$PYTHON" check_late.py results_3d_armF_nobounds_late03

echo "===== 2/5 Arm G（有 bounds + late 1.0%）====="
bash run_armG_bounds_nolate_3seeds.sh
echo "--- late 生效统计（预期 0）---"
"$PYTHON" check_late.py results_3d_armG_bounds_nolate

echo "===== 3/5 执行器降速 probe ====="
bash run_actuator_speed_probe.sh

echo "===== 4/5 配对分析 ====="
bash analyze_F_G.sh

echo "===== 5/5 全部完成 ====="
echo "需要回传：results_3d_armF_nobounds_late03/、results_3d_armG_bounds_nolate/、"
echo "          results_3d_actuator_speed05/、results_3d_actuator_speed07/、"
echo "          logs/、analysis_armF/、analysis_armG/"
