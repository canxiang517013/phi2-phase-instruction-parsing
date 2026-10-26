# Arm F 10-seed 结果（2026-10-27）

- **来源**：`返还主机_20261022/12_F10seeds_20261027/`
- **运行**：服务器 4090 / conda `mappo3d` / Ollama `deepseek-r1:14b`；包内已有 3 个 F run + 10-seed baseline，扩跑新增 7 个种子。
- **规模**：F 10 run、baseline 10 run；本目录 90 个文件、3.8 MB（`.pth` 未回传）。
- **完整决策**：`docs/3D定位决策_20261027.md`

## 结果（10 seeds）

| 方法 | 编队误差（m） | 跟随误差（m） | AUC-pair | 成功率 |
|---|---|---|---|---|
| Baseline | 1.613 ± 0.552 | 1.723 ± 0.144 | 30.06 | 100% |
| **Arm F**（无 bounds + late 0.3%） | **1.249 ± 0.281** | **1.562 ± 0.131** | 28.75 | 100% |

- 编队差值：**−0.364 m**（−22.5%），方差也更小（0.281 vs 0.552）。
- 配对检验（n=10，Holm 仅 2 项）：`final_pairwise_error` p_raw=0.105、**p_holm=0.210**；`auc_pairwise_error` p_holm=0.834。
- 逐种子：编队 **6/10 更好**、4/10 更差；跟随 **9/10 更好**。
- 效应量 dz=0.583；80% 功效约需 **25 个配对种子**。
- late 审计：81 次咨询、81 次生效；越权 0。

> 注意：服务器说明中的“9/10 个种子更好”指跟随误差；编队误差是 6/10，不能混用。

## 判定

按预注册规则（`final_pairwise_error` 的 `p_holm<0.05` 且 Δ<0 才算优势成立）：**不成立**。3D 按饱和/负结果章节处理，不再加种子。

## 目录

| 路径 | 内容 |
|---|---|
| `00_F10seeds结果说明.md` | 服务器端原始说明 |
| `results_3d_armF_nobounds_late03/runs/` | 10 个 phase run 的 `results.json.gz`、config、llm_calls、matched_schedule |
| `baseline_10seeds/runs/` | 10 个 baseline run 的 `results.json.gz`、config |
| `analysis_armF_10seeds/` | 预注册两指标分析（summary、pairwise、per_seed） |
| `03_日志/` | F10 扩跑与监视日志 |
| `MANIFEST.sha256` | 本目录全部文件的 SHA256 |

## 后续

- 3D 不再加种子；主线转 2D 论文整理。
- 若审稿人要求 3D 正结果：补到 25 seeds（约 4–5 h）或加难度轴，当前不主动做。
