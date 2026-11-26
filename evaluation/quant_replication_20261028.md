# Q4 悬崖复现报告（2026-10-28）

> 目的：检验 P1-1 的“Q4 相对 Q8 掉 16.5pp、几乎全在 z 轴”能否在**同一 adapter 的重新量化**和**新训练 seed** 上复现。
> 数据：`evaluation/results_v2/*_phase_results.jsonl`（phase_200，评测器 v2，采样 seed 20260906）。
> 统计：同条目配对 McNemar exact（双侧），字段级准确率按有金标准条目计。

## 0. 结论（先看这里）

1. **“Q4 悬崖”没有复现。** 旧 `phi2-v5-q4_k_m.gguf`（2026-09-06 构建）确实只有 41.5%（重跑仍是 41.5%），但用当前工具链从**同一 adapter** 重新合并、转 FP16、量化 Q4_K_M，得到 52.5%，Q8 为 58.5%。16.5pp 的悬崖缩到 6.0pp。
2. **两个新训练 seed 的 Q4−Q8 差值更小**：−2.0pp（p=0.585）与 −3.5pp（p=0.210），均不显著。
3. **本地三个实例的 Q4 主要伤 z**（tz −4.5～−5.5pp），x/y 不变或上升；但服务器 3-seed 回传后，这一幅度缩小到 tz 均值 −1.7pp（3 seeds），说明“约 5pp 的 z 代价”是本地环境现象，不是跨环境常数。详见 `evaluation/quant_3seeds_server_20261027.md`。
4. **训练 seed 方差远大于量化效应**：本地同一数据/超参只换 seed，Q8 phase 从 54.5% 到 75.0%（20.5pp）；服务器同环境 3 seeds 为 68.0–93.0%（25.0pp）。任何单模型 Q4-vs-Q8 对比都不足以下结论。
5. **最终 B 主张**：2.7B 服务器环境下 Q4−Q8 phase = **−0.17 ± 1.89pp（3 seeds，0/3 显著）**，basic ≥97.9%；不存在 Q4 悬崖，也不存在跨环境稳定的 5pp z 代价。旧 41.5% 只作为“不可复现产物”的负结果。容量轴（0.5B 的 −14pp）作为假设级证据。

## 1. 四点对照

| 模型实例 | 来源 | Q8 主指标 | Q4 主指标 | Δ(Q4−Q8) | McNemar p | tz Q8→Q4 |
|---|---|---|---|---|---|---|
| 旧 v5 Q4（2026-09-06 构建） | `phi2-v5-q4_k_m.gguf` | 58.0% (116/200) | 41.5% (83/200) | **−16.5pp** | <0.0001 | 60.5→42.0（−18.5） |
| 旧 v5 adapter 复量化 | `v5ctrl-*`（本次） | 58.5% (117/200) | 52.5% (105/200) | **−6.0pp** | 0.043 | 58.5→53.6（−4.9） |
| 新 seed 20261027 | `v5_s20261027-*` | 54.5% (109/200) | 52.5% (105/200) | **−2.0pp** | 0.585 | 58.5→53.0（−5.5） |
| 新 seed 20261028 | `v5_s20261028-*` | 75.0% (150/200) | 71.5% (143/200) | **−3.5pp** | 0.210 | 76.0→71.5（−4.5） |

- 旧 v5 Q8 与复量化 Q8 相差 0.5pp（58.0 vs 58.5），说明 `adapters/dmpc_v5` 与旧 Q8 来自同一模型，adapter 身份没有问题。[事实]
- 旧 Q4 与复量化 Q4 的 SHA256 不同（`87b9f70d…` vs `14506adb…`），且同一评测器下重跑旧 Q4 仍为 41.5%（schema 97.0%、tz 42.0%），排除“旧结果是评测口径问题”。[事实]
- 所以差异被隔离在**量化产物本身**：旧 Q4 的构建记录（用哪个 FP16、哪版 llama.cpp、是否用过 imatrix）已缺失，无法归因。[待核]

## 2. Q8 的训练 seed 方差

| 实例 | Q8 phase 主指标 | Q8 tz | Q8 formation |
|---|---|---|---|
| seed 20261027 | 54.5% | 58.5% | 36.5% |
| 旧 v5（原始训练） | 58.0% | 60.5% | 37.0% |
| 旧 v5 adapter 复量化 | 58.5% | 58.5% | 37.5% |
| seed 20261028 | 75.0% | 76.0% | 40.5% |

- 只换训练 seed，Q8 主指标极差 20.5pp；tz 极差 17.5pp。[事实]
- 量化效应（2.0–6.0pp）小于 seed 方差，因此**必须按 seed 配对比较**，且 3 seeds 只能给方向性区间，不能给高置信度的总体结论。[推断]
- seed 20261028 的 tx/ty 已接近饱和（99.0/99.5%），seed 20261027 的 tx/ty 只有 90/91%，说明不同 seed 的收敛质量差异主要体现在坐标解析，而非 schema。[事实]

## 3. 逐轴与分相位

- 三个可复现实例的 Q4 退化都集中在 z：−4.9、−5.5、−4.5pp；x/y 的变化在 −1～+12pp 之间且方向不一致。[事实]
- **basic 底线在 4/4 个 Q8/Q4 × 2 seed 组合上都是 240/240 = 100%**（seed 20261027/20261028 的 Q8 与 Q4 basic 全 100%），说明 Q4 不影响格式/单机指令解析，损失只在相位相关的 z 身份判断。[事实，`evaluation/results_v2/v5_s*_basic_summary.md`]
- 旧 Q4 的异常点也在 z（−18.5pp），且 ids 反而 +8.5pp；说明旧产物不是“整体变笨”，而是 z 身份判断被特定量化误差打穿。[推断]
- 分相位上，旧 Q4 的 ASSEMBLE/OBSTACLE/RECON 退化与 z 同幅；复量化与两个新 seed 的分相位表待服务器 3-seed 矩阵补齐 600 条后再汇总。[待核]

## 4. 为什么会这样（机制假设，未定论）

1. **量化工具链版本差异**：旧 Q4 构建于 2026-09-06，当前 llama.cpp build 为 10218；Q4_K_M 的 recipe 虽稳定，但 Phi-2 的 `lm_head`/注意力张量在旧版转换器下可能有不同的打包方式。[推断]
2. **旧 Q4 可能不是从 v5 的 FP16 转出**：旧目录里同时存在 2026-08-20 的 `phi2-fp16.gguf` 与 2026-09-06 的 Q8/Q6/Q4；若 Q4 误用了更早的 FP16，Q8 仍可能碰巧接近，而 Q4 因误差放大而崩。[推断，证据弱]
3. **纯量化噪声的 seed 敏感性**：Q4 的误差落在 z 的低边际决策边界上；不同 LoRA 解对这些边界的裕度不同，导致同一 recipe 的掉点从 2pp 到 16pp 不等。[推断，与数据一致]

以上三条都无法从现有记录中唯一确定；论文只能报告“不可复现”，不能挑一个故事写死。

## 5. 对论文与后续实验的影响

- **贡献 B 改写（服务器回传后的最终版）**：
  - 保留：2.7B 服务器环境下 Q4−Q8 phase = −0.17 ± 1.89pp（3 seeds，0/3 显著），basic ≥97.9%；Q4 可作为 2.7B 的部署档，Q5+ 作为留裕度推荐。
  - 删除：“16.5pp 悬崖”“Q4 稳定伤 z 约 5pp”“Q4 整体能力崩塌”“Q4 只做 basic”这类强表述（约 5pp 只是本地环境现象，服务器 tz 均值 −1.7pp）。
  - 新增：seed/环境方差与产物可复现性作为 limitation；旧 Q4 作为“单产物异常”的负结果；0.5B 的 −14pp 作为“容量×量化”假设。
- **P1-1 文档**：`evaluation/q4_axis_analysis.md` 顶部加修订横幅；方向结论保留，幅度数字全部改为“旧产物观测值，未复现”。
- **服务器 3-seed 矩阵**：已完成（39/39），结果见 `evaluation/quant_3seeds_server_20261027.md`；论文主表只用服务器同环境矩阵，本地预检不与之合并。
- **主表口径**：只收服务器同环境产物（FP16 phase + Q8/Q6/Q5/Q4 × 3 seeds）；旧 `phi2-v5-q4_k_m.gguf` 不进主表，只在复现性段落引用。
- **仿真闭环**：Q4 仍值得跑（验证 Q4 的 ~0–2pp 离线差异是否传导到任务成功率），不再预期“悬崖式”失败。

## 6. 复现命令

```bash
# 旧 Q4 重跑（确认 41.5% 不是评测器问题）
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model phi2-v5-q4_k_m.gguf --label redo-v5orig-Q4 --testset phase

# 同一 adapter 复量化（控制实验）
cp -r adapters/dmpc_v5 adapters/dmpc_v5ctrl
PHI2_VER=v5ctrl ./.venv/Scripts/python.exe src/training/merge_and_quantize.py
./.venv/Scripts/python.exe llama.cpp/convert_hf_to_gguf.py phi2-v5ctrl-merged \
  --outtype f16 --outfile v5ctrl-fp16.gguf
./llama.cpp/build/bin/llama-quantize.exe v5ctrl-fp16.gguf v5ctrl-Q8_0.gguf Q8_0
./llama.cpp/build/bin/llama-quantize.exe v5ctrl-fp16.gguf v5ctrl-Q4_K_M.gguf Q4_K_M
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model v5ctrl-Q8_0.gguf --label v5ctrl-Q8_0 --testset phase
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model v5ctrl-Q4_K_M.gguf --label v5ctrl-Q4_K_M --testset phase

# 新 seed 对照（训练见 P0 执行手册 §3）
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model v5_s20261027-Q8_0.gguf --label v5_s20261027-Q8_0 --testset phase
./.venv/Scripts/python.exe src/evaluation/eval_run.py \
  --model v5_s20261027-Q4_K_M.gguf --label v5_s20261027-Q4_K_M --testset phase
# seed 20261028 同理
```

## 7. 附：磁盘与产物位置

- 本次为腾出 D: 盘空间（曾写满导致一次 FP16 转换截断），把可再生的 `phi2-dmpc-merged`（11GB）与 `phi2-v6-merged`（5.2GB）移动到 `F:/phi2_intermediate/`，未删除任何数据。
- 控制实验产物：`v5ctrl-fp16.gguf`、`v5ctrl-Q8_0.gguf`、`v5ctrl-Q4_K_M.gguf`、`adapters/dmpc_v5ctrl/`、`phi2-v5ctrl-merged/`。
