# Round3 结果：Arm F / Arm G / 执行器降速 probe（2026-10-27）

## 运行信息

- **包**：`server_pkg_20261027.zip`，CRC 正常、`SHA256SUMS.txt` 8/8 通过；
- `test_round3_smoke.py` **ALL PASS**（prompt bounds 开关、课程速度缩放、late 阈值 + 执行器回归）；
- 运行位置：`syc-3D-train/round3_20261027/server_pkg_20261027/`；
- 一键流程 `run_all_remaining.sh` 完整跑完（F → G → speed probe → 配对分析）；
- 环境：RTX 4090 / conda `mappo3d` / Ollama deepseek-r1:14b。

## 机制结果

| Arm | 配置 | late 咨询/生效 | 成功率 | 跟随误差 | 编队误差 |
|---|---|---|---|---|---|
| **F** | 无 bounds 提示 + late 0.3% | **24 / 24** | 100% | 1.569 ± 0.236 | **1.109 ± 0.097** |
| **G** | 有 bounds 提示 + late 1.0% | **4 / 25** | 100% | 3.056 ± 1.224 | 2.816 ± 1.704 |
| baseline（包内） | 无修复 | — | 100% | 1.726 ± 0.127 | 2.212 ± 0.350 |

### 归因结论（3 seeds，只写方向）

| 对照 | 编队误差 | 说明 |
|---|---|---|
| B（第一轮：无 bounds，late 不生效） | 1.246 m | 历史参考 |
| E（第二轮：有 bounds，late 生效） | 3.08 m | 历史参考 |
| **F（本轮：无 bounds，late 生效）** | **1.109 m** | ≈ B，甚至更好 |
| **G（本轮：有 bounds，late 1.0%）** | **2.816 m** | ≈ E |

**F ≈ B 且 G ≈ E → bounds 提示（"已到边界不要再同方向调整"）是 E 臂退化的主因**，
而 late 更新本身并不有害；第二轮"late 生效导致变差"的结论应修正为"bounds 提示与 late 生效的组合导致变差"。

**一处与预期不符**：Arm G 预期 `late_applied = 0`（1.0% 阈值挡住），实际为 **4/25**——
bounds 提示下 LLM 偶尔会给出更大的幅度，经平滑后仍能超过 1.0%。因此 G 应视为
"bounds 主导、late 少量生效"的归因臂，而非纯 late-off 臂。

## 执行器降速 probe（forced_start=600，tau=2.0，seed 21）

| 速度缩放 | FULL100 | ACQ100 | 跟随误差 | 编队误差 |
|---|---|---|---|---|
| speed ×0.5（3/4/5 m/s） | **0%** | 100% | 42.2 m | 64.2 m |
| speed ×0.7（4.2/5.6/7 m/s） | **0%** | 100% | 54.7 m | 37.9 m |

降速到 0.5 后 FULL100 仍为 0，但 ACQ100 已能到 100% → 按预注册规则，
下一步应加**动作前馈/平滑**（或缩短初始距离），继续降 leader 速度不是有效方向。

## 说明

- 3 seeds 下置换检验最小双侧 p=0.25，本轮只做机制归因与方向判断，不写显著性结论；
- 所有结果目录均为新建，未覆盖第一/二轮结果；
- 回传内容已按 README 要求整理在 `02_结果/` 与 `04_分析汇总/`（`.pth` 权重未回传）。

## 文件说明

| 路径 | 内容 |
|---|---|
| `01_代码/` | round3 源码、F/G/probe 脚本、自检与分析脚本（SHA256SUMS 可校验） |
| `02_结果/` | `results_3d_armF_nobounds_late03/`、`results_3d_armG_bounds_nolate/`、`results_3d_actuator_speed05/`、`...speed07/`、`baseline_3seeds/` |
| `03_日志/` | 一键流程与各 arm 训练日志、监视记录 |
| `04_分析汇总/` | `analysis_armF/`、`analysis_armG/`（summary、pairwise、per_seed） |
