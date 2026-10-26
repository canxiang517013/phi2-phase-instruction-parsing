# 3D 第二轮实验结果（2026-10-24）

> **2026-10-27 更新**：第三轮 F/G 对照见 `results/3d_round3_20261027/`。F（无 bounds，late 24/24）编队 1.109 m，G（有 bounds，late 4/25）2.816 m；F≈B、G≈E，说明 Arm E 的退化主因是 **bounds 提示**，不是 late 更新。

- **来源**：`返还主机_20261022/10_round2_late阈值修复_20261024/`
- **内容**：Arm E 10 seeds（prompt 边界 + late≥1600 + late 阈值 0.3%）+ 执行器 probe400/600
- **本目录**：12 个 run 的文本产物（`results.json.gz`、config、matched_schedule、llm_calls）、汇总、日志、分析、SHA256
- **完整分析**：`docs/3D第二轮实验结果与归因_20261024.md`

## 核心结果

### Arm E（10 seeds）

| 指标 | Baseline（10-seed 协议） | Arm E | Δ | p_holm |
|---|---|---|---|---|
| 最终编队误差 | 1.613 ± 0.552 | 2.416 ± 1.013 | **+0.803** | **0.0044** |
| AUC 编队误差 | 30.057 ± 24.751 | 29.180 ± 22.008 | −0.877 | 0.752 |

- late 咨询 82 次、生效 82 次（100%），越权 0；
- **10/10 个种子全部变差**，跟随误差 1.723 → 2.554 m，成功率仍 100%。

### 归因警告

Arm E 同时改了 prompt 边界显示与 late 阈值，不能把退化直接归因于 late：

- 训练末 `w_success`：B 臂 5.8–6.8，E 臂 9.1–18.4；
- mid 阶段 `w_success` 更新：B 减少 18/增加 4，E 增加 44/减少 27；
- `w_success` 与编队误差 r=0.78（p=0.0073）；late 更新次数恒定 8–9，与误差 r=0.01。

### 执行器 probe

| 配置 | 成功率 | ACQ100 | 跟随误差 |
|---|---|---|---|
| forced_start 400 | 0% | 0% | 109.4 m |
| forced_start 600 | 0% | 100% | 57.9 m |

起步时机不是主因；600 能集结但不能完成全程跟随，指向 leader 速度/动作前馈。

## 目录

| 路径 | 内容 |
|---|---|
| `00_round2结果说明.md` | 服务器端原始说明 |
| `results_3d_fix_late_threshold/` | 10 个 phase run + 汇总 + analysis |
| `results_3d_actuator_probe400/`、`probe600/` | 各 1 个 baseline run |
| `03_日志/` | Arm E 3/10 seeds、probe、自检日志 |
| `04_分析汇总/` | 预注册两指标、逐种子、配对检验 |
| `MANIFEST.sha256` | 本目录全部文件的 SHA256 |

## 后续

第三轮归因对照：`training_3d_round3_bundle_20261024/`（Arm F/G 各 3 seeds + 降速 probe）。
