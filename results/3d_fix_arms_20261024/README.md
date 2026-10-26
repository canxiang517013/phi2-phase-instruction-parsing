# 3D 修复四臂实验结果（2026-10-24）

- **来源**：`返还主机_20261022/09_控制器修复与执行器滞后_20261024/`
- **运行**：2026-10-24 10:09–14:25，4 h 16 min；RTX 4090 / conda `mappo3d` / Ollama `deepseek-r1:14b`
- **规模**：4 arm × 18 run（A 6、B 3、C 6、D 3），全部完成
- **本目录**：18 个 run 的文本产物（`results.json.gz`、`config_snapshot`、`matched_schedule`、`llm_calls`、`best_checkpoint`）+ 汇总 + 日志 + SHA256；`.pth` 权重不入库
- **完整分析**：`docs/3D修复四臂实验结果_20261024.md`

## 臂定义

| Arm | 配置 | run |
|---|---|---|
| A | `--prompt-only-allowed` | phase + baseline ×3 |
| B | prompt 修复 + `--mid-late-min-episode 1600` | phase ×3（baseline 复用 A） |
| C | `--actuator-tau 2.0 --actuator-accel-max 1.3` | phase + baseline ×3 |
| D | 滞后 + prompt + late≥1600 | phase ×3（baseline 复用 C） |

## 核心数字（3 seeds：21 / 618 / 2024）

| 指标 | baseline | A | B | 冻结 10-seed 的 phase 均值 |
|---|---|---|---|---|
| 编队误差（m） | 2.212 ± 0.350 | 1.388 ± 0.252 | **1.246 ± 0.392** | 1.366 |
| 跟随误差（m） | 1.726 ± 0.127 | 1.715 ± 0.095 | **1.534 ± 0.160** | 1.664 |
| 成功率 | 100% | 100% | 100% | 100% |

- A/B 的 baseline 正是 10-seed 协议中偏高尾的 3 个种子（2.212 m，120 个三种子子集的 98.3 分位）。
- A 的 1.388 m 与 10-seed phase 均值 1.366 m 基本持平；B 的 1.246 m 比 10-seed baseline 均值低 0.367 m。
- 3 seeds 下置换检验最小双侧 p=0.25，Holm 校正后必然为 1.0；**不能把 p_holm=1.0 读成“无效应”**。

## late 通道审计

| Arm | late 咨询 | late 生效 | 拒绝原因 |
|---|---|---|---|
| A | 51 | 2 | `minimum_effective_change` 49 |
| B | 24 | 0 | `minimum_effective_change` 24 |
| C | 14 | 0 | 未加 prompt 修复，14 次越权 |
| D | 17 | 5 | `minimum_effective_change` 12 |

B 的 late 建议全是白名单内 `w_position` “轻微增加”，但它已到上限 2.0，裁剪后乘平滑 0.25 → 变化 0.38% < 1% → 全部拒绝。B 的性能增益来自 **mid 生效 95 次**（A 为 23 次），不是 late 语义。

## 执行器臂

C/D 的 FULL（leader 到达 + 全程跟随）为 0%，但滚动 ACQ100 在 ep 1100–1700 后能达到 100%：

- τ=2.0 时有效加速度约 0.73 m/s²，从静止到 10 m/s 约需 14 s；
- 课程在每集第 150 步强制 leader 起步，跟随者初始距离可达 200 m，0.73 m/s² 下集结约需 23 s；
- 结论：课程与动力学不匹配，不是“控制器无效”。下一步用 `--curriculum-forced-start-step 400/600` 做 1-seed probe。

## 目录

| 路径 | 内容 |
|---|---|
| `00_修复实验说明.md` | 服务器端原始说明 |
| `armA/`、`armB/`、`armC/`、`armD/` | 每臂 `experiment_config.json`、`summary_metrics.*`、`per_seed_metrics.csv`、`analysis/`、`runs/` |
| `03_日志/` | 四臂训练日志、串联日志、自检日志、监视记录 |
| `MANIFEST.sha256` | 本目录全部文件的 SHA256 |

## 后续

第二轮修复包：`training_3d_round2_bundle_20261024/`（late 阈值 0.3% + prompt 参数边界 + Arm E + 执行器 probe）。
