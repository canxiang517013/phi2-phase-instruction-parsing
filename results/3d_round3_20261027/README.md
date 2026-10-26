# 3D 第三轮结果：Arm F / Arm G / 降速 probe（2026-10-27）

> **2026-10-27 晚更新**：Arm F 已扩到 10 seeds，结果见 `results/3d_f10seeds_20261027/`：
> 编队 1.249 ± 0.281 vs baseline 1.613 ± 0.552（Δ −0.364，p_holm=0.210，不显著）；
> 3D 按饱和/负结果章节处理，不再加种子。决策见 `docs/3D定位决策_20261027.md`。

- **来源**：`返还主机_20261022/11_round3_F_G与降速probe_20261027/`
- **运行**：服务器 RTX 4090 / conda `mappo3d` / Ollama `deepseek-r1:14b`，`run_all_remaining.sh` 全流程
- **规模**：F 3 run、G 3 run、probe 2 run、baseline 3 run；本目录 74 个文件、3.4 MB（`.pth` 未回传）
- **完整分析**：`docs/3D第三轮归因结果_20261027.md`

## 核心结果（3 seeds：21 / 618 / 2024）

| Arm | 配置 | late 生效 | 跟随误差 | 编队误差 |
|---|---|---|---|---|
| F | 无 bounds + late 0.3% | 24/24 | 1.569 ± 0.236 | **1.109 ± 0.097** |
| G | 有 bounds + late 1.0% | 4/25 | 3.056 ± 1.224 | 2.816 ± 1.704 |
| baseline | 无修复 | — | 1.726 ± 0.127 | 2.212 ± 0.350 |

- F − baseline：编队 **−1.104 ± 0.443 m**（t p=0.050；3 seeds 置换最小 p=0.25，不判显著）。
- 历史锚点：B（无 bounds，late 0）1.246 m；E（有 bounds，late 生效）3.08 m（3 seeds）。
- **归因**：F≈B、G≈E → **bounds 提示是 E 退化的主因，late 更新本身不有害**。
- Arm G 并非纯 late-off：4 次 late 生效（阈值 1.0% 下“中等/显著”幅度偶尔超过 1%）；但不影响主结论。
- 执行器降速 probe：×0.5 / ×0.7 的 FULL100 均为 0%，ACQ100 均为 100% → 继续降速无效，下一步做动作前馈/平滑。

## 逐 seed 编队误差

| seed | baseline | F | G |
|---|---|---|---|
| 21 | 2.529 | 1.002 | 2.006 |
| 618 | 1.837 | 1.194 | 1.669 |
| 2024 | 2.270 | 1.129 | 4.774 |

## 目录

| 路径 | 内容 |
|---|---|
| `00_round3结果说明.md` | 服务器端原始说明 |
| `armF/`、`armG/` | `experiment_config.json`、`summary_metrics.*`、`per_seed_metrics.csv`、`analysis/`、`runs/<seed>/` |
| `probe05/`、`probe07/` | 降速 probe 的 1 个 baseline run + config |
| `baseline_3seeds/` | 包内 baseline（3 seeds） |
| `analysis_armF/`、`analysis_armG/` | 配对分析输出（summary、pairwise、per_seed） |
| `03_日志/` | 一键流程与各 arm 日志 |
| `MANIFEST.sha256` | 本目录全部文件的 SHA256 |

## 后续

- Arm F 扩到 10 seeds（补 7 个种子，约 1.6 h）是当前性价比最高的实验：F 的 1.109 m 比 10-seed baseline 均值 1.613 m 低 0.504 m（未配对，仅参考），需要 10 seeds 才能判显著。
- 执行器：先做动作前馈/平滑的 1-seed probe，不再继续降 leader 速度。
