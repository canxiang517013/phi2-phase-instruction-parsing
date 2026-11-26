# 第二轮修复结果：late 安全层阈值 + 参数边界（2026-10-24）

## 运行信息

- **summary 修正（2026-11-02）**：原 `summary_metrics.csv/json` 与 `per_seed_metrics.csv` 只含 7 个种子；已按 10 个 run 重建为 canonical 文件，旧文件保留为 `*_7seeds_legacy.*`。10-seed 编队误差 2.416 m（旧 7-seed 2.132 m）。

- **包**：`training_3d_round2_bundle_20261024.zip`，CRC 正常、`SHA256SUMS.txt` 8/8 通过；
- `test_round2_smoke.py` 全部 PASS（prompt 边界、late 阈值、执行器滞后、legacy）；
- **Arm E 3 seeds**：prompt 修复 + late≥1600 + late 最小有效变化 0.3%，结果目录 `results_3d_fix_late_threshold`；
- **Arm E 10 seeds**：追加 7 个种子（7/999/31415/456/789/555/8888），同目录同配置；
- **执行器 probe**：`forced_start=400/600` 各 1 个 baseline run（tau=2.0、seed 21、2500 集）；
- 环境：RTX 4090 / conda `mappo3d` / Ollama deepseek-r1:14b。

## 机制门槛（3 seeds）

| 指标 | 结果 | 判定 |
|---|---|---|
| `late_applied` | **25 > 0**（late 咨询 25 次全部生效） | ✅ 通过 |
| late 越权参数 | 0 | ✅ prompt 边界修复生效 |
| 相位分布 | early 203 / mid 1400 / late 897 | ✅ late≥1600 生效 |
| 3-seed 性能 | 编队均值 3.08 m（A 臂 1.388 m） | ⚠ 明显退化（按 bundle 规则应暂停，但按用户指令继续扩 10 seeds） |

10 seeds 汇总的 late 审计：总咨询 356、生效更新 410；early 60/48、mid 214/280、**late 82/82（100%）**、越权 0。

## 预注册检验（10 seeds，仅两个指标，Holm 校正 2 项）

配对方式：Arm E 的 phase 与 `results_3d_paper` 的 baseline 按同种子配对（n=10）。

| 指标 | Baseline | Phase (Arm E) | Δ = phase − baseline | p_raw | **p_holm（2 项）** | 方向 |
|---|---|---|---|---|---|---|
| `final_pairwise_error` | 1.613 ± 0.552 | 2.416 ± 1.013 | **+0.803 ± 0.798** | 0.0022 | **0.0044** | **phase 更差** |
| `auc_pairwise_error` | 30.057 ± 24.751 | 29.180 ± 22.008 | -0.877 ± 5.588 | 0.7519 | 0.7519 | 无差异 |

逐种子（final_pairwise_error）：

| seed | baseline | phase | Δ |
|---|---|---|---|
| 7 | 0.988 | 1.634 | +0.647 |
| 21 | 2.529 | 3.132 | +0.602 |
| 456 | 2.106 | 2.753 | +0.647 |
| 555 | 0.978 | 1.248 | +0.271 |
| 618 | 1.837 | 1.850 | +0.013 |
| 789 | 1.444 | 1.751 | +0.306 |
| 999 | 1.589 | 2.641 | +1.052 |
| 2024 | 2.270 | 4.255 | +1.985 |
| 8888 | 1.235 | 1.344 | +0.109 |
| 31415 | 1.152 | 3.552 | +2.400 |

10 个种子里 phase 有 10/10 更差（差值全部为正）。

## 判定（严格按预先写死的规则）

- 规则：`p_holm < 0.05` **且方向为负**（phase 更好）→ 修复后 phase 优势成立；否则按饱和/负结果处理，不再加种子。
- 实际：`final_pairwise_error` 的 `p_holm = 0.0044 < 0.05`，但**方向为正（phase 显著更差）**；
  `auc_pairwise_error` 不显著。
- **结论：不成立，且是一次显著的负向效应**。机制修复让 late 通道 100% 生效，
  但这些晚期 LLM 干预系统性地损害了最终编队精度（+0.80 m，p_holm=0.0044）。
  按规则：3D 按饱和/负结果章节处理，**不再加种子**。
- 同时注意：`final_follow_error` 也从 1.723 恶化到 2.554 m；成功率仍为 100%（任务本身仍饱和）。

## 执行器 probe 结果

| 配置 | 成功率 | ACQ100 | 跟随误差 | 编队误差 |
|---|---|---|---|---|
| forced_start 400 | 0% | **0%** | 109.4 m | 29.6 m |
| forced_start 600 | 0% | **100%** | 57.9 m | 32.9 m |

判定：forced start 400 不能使 `FULL100 > 0`，反而因集结时间不足导致 ACQ=0；
600 能达到 ACQ=100% 但 FULL 仍为 0。按预注册规则，问题不在课程对齐，
而在 **leader 速度过快 / 缺少动作前馈**——应降 leader 速度或加动作平滑/前馈，而不是继续调 forced_start。

## 文件说明

| 路径 | 内容 |
|---|---|
| `01_代码/` | 第二轮修复版源码、Arm E/扩展/probe 脚本、自检与分析脚本（SHA256SUMS 可校验） |
| `02_结果/` | `results_3d_fix_late_threshold/`（10 run）、`results_3d_actuator_probe400/`、`...probe600/` |
| `03_日志/` | Arm E 3 seeds、10 seeds、probe、自检日志 |
| `04_分析汇总/` | `analysis_summary.md`、`pairwise_tests.csv`、`per_seed_extended.csv`、`preregistered_two_metrics.md` |

复算：`python 01_代码/analyze_3d_protocol.py --results-dir 02_结果/results_3d_fix_late_threshold`
（10-seed 配对需把 `results_3d_paper/baseline_seed*` 与本目录 `phase_aware_seed*` 放入同一分析目录）。
