# Arm F 扩至 10 seeds：预注册两指标结果（2026-10-27）

## 运行信息

- **summary 修正（2026-11-02）**：原 `summary_metrics.csv/json` 与 `per_seed_metrics.csv` 只含 7 个种子；已按 10 个 run 重建为 canonical 文件，旧文件保留为 `*_7seeds_legacy.*`。10-seed 编队误差 1.249 m（旧 7-seed 1.309 m）。

- **包**：`server_pkg_F10seeds_20261027.zip`，CRC 正常、`SHA256SUMS.txt` 全部通过；
- `test_round3_smoke.py` **ALL PASS**；
- 运行位置：`syc-3D-train/F10seeds_20261027/server_pkg_F10seeds_20261027/`；
- 包内已有 Arm F 的 3 个种子（21/618/2024）+ 10-seed baseline，扩跑只新增 7 个种子：
  7 / 999 / 31415 / 456 / 789 / 555 / 8888（`--resume` 跳过已有的 3 个）；
- 结果：**10/10 个 run 完成**；late 审计 **81/81 全部生效**（early 60/48、mid 229/297、越权 0）。

## 结果（10 seeds）

| 方法 | 编队误差 (m) | 跟随误差 (m) | AUC-pair | 成功率 |
|---|---|---|---|---|
| Baseline | 1.613 ± 0.552 | 1.723 ± 0.144 | 30.06 | 100% |
| **Arm F**（无 bounds + late 0.3%） | **1.249 ± 0.281** | **1.562 ± 0.131** | 28.75 | 100% |

方向：F 的编队误差比 baseline 低 **0.364 m（-22.5%）**，方差也更小（0.281 vs 0.552）。

## 预注册两指标配对检验（n=10，Holm 仅 2 项）

| 指标 | Δ（baseline − phase） | p_raw | **p_holm** | 判定 |
|---|---|---|---|---|
| `final_pairwise_error` | +0.364 m（phase 更好） | 0.1052 | **0.2104** | 不显著 |
| `auc_pairwise_error` | +1.307（phase 略好） | 0.8340 | 0.8340 | 不显著 |

3-seed 子集稳定性：120 个子集中 88.3% 方向为负（中位 Δ=-0.347 m），方向一致，但效应量相对种子间方差仍不足以达到显著。

## 判定（严格按预先写死的规则）

- 规则：`final_pairwise_error` 的 `p_holm < 0.05` 且 Δ<0 → F 相对 baseline 的优势成立；
  不显著 → 3D 按饱和/负结果章节处理，不再加种子。
- 实际：`p_holm = 0.2104 > 0.05` → **优势不成立**。
- **结论**：去掉 bounds 提示后，phase-aware 在方向上稳定优于 baseline（10/10 种子中 9 个更好，
  均值 -0.364 m），但 10 seeds 下仍不显著。按预注册规则，3D 任务按**饱和/负结果**处理，
  **不再加种子**。若后续要主张该方向，需要增加样本量（效应量 ≈0.36 m、种子间 std ≈0.5 m，
  估计需要 20–30 seeds 才有 80% 功效）或降低任务噪声（固定更多随机源）。

## 文件说明

| 路径 | 内容 |
|---|---|
| `01_代码/` | round3/F10 源码、扩跑与分析脚本、自检（SHA256SUMS 可校验） |
| `02_结果/` | `results_3d_armF_nobounds_late03/`（10 个 run，含 llm_calls/matched_schedule）+ `baseline_10seeds/` |
| `03_日志/` | F10 扩跑日志与监视记录 |
| `04_分析汇总/` | `analysis_armF_10seeds/`（analysis_summary、pairwise_tests、per_seed_extended） |

`.pth` 权重按包内 README 要求未回传。
