# 3D 四面体编队 · 论文完整协议结果（10 seeds）

- **运行时间**：2026-10-22 16:14 → 2026-10-23 约 02:00（服务器 RTX 4090 24GB，conda `mappo3d`，torch 2.5.1+cu121，Ollama `deepseek-r1:14b`）
- **协议**：5 方法 × 10 个预注册种子 × 2500 集 × 600 步（`training_3d_bundle/README_训练指南.md` §6.5）
- **种子**：`21 618 2024 7 999 31415 456 789 555 8888`
- **原始包**：`返还主机_20261022/08_10seeds完整协议_20261023/`（163 MB，含 50 个 run 的 `.pth` 权重与 TensorBoard）
- **本目录**：文本产物归档（9.9 MB）。`.pth` 权重不入库；`results.json` 已 gzip 压缩为 `results.json.gz`（原 41 MB → 约 6 MB）。

## 结果（均值 ± 样本标准差，n=10）

| 方法 | 首次成功（集） | 稳定突破（集） | 跟随误差（m） | 编队误差（m） | 成功率 | 碰撞 |
|---|---|---|---|---|---|---|
| Baseline MAPPO | 585.6 ± 144.3 | 816.3 ± 184.2 | 1.723 ± 0.144 | 1.613 ± 0.552 | 100% | 0% |
| Random Meta-Control（matched） | 607.1 ± 113.6 | 826.0 ± 113.8 | 1.674 ± 0.162 | 1.467 ± 0.328 | 100% | 0% |
| Uniform LLM（matched） | 633.0 ± 75.6 | 797.5 ± 65.7 | 1.636 ± 0.100 | 1.354 ± 0.234 | 100% | 0% |
| Rule-Based Phase Controller | **555.2 ± 109.4** | **732.2 ± 124.6** | 1.642 ± 0.088 | **1.280 ± 0.350** | 100% | 0% |
| Phase-Aware LLM（Ours） | 580.6 ± 127.2 | 782.6 ± 168.0 | 1.664 ± 0.113 | 1.366 ± 0.466 | 100% | 0% |

配对检验（10 个配对种子，配对置换 20000 次）：

- Phase-Aware vs Baseline：编队误差 Δ=−0.247 m（p=0.063，边缘未达显著）、跟随 Δ=−0.058 m（p=0.198）、首次成功 Δ=−5.0 集（p=0.931）。
- Phase-Aware vs Rule-Based：编队 Δ=+0.086 m（p=0.714）、跟随 Δ=+0.023 m（p=0.563）、首次成功 Δ=+25.4 集（p=0.395）。
- Phase-Aware vs Uniform：编队 Δ=−0.012 m（p=0.94），统计上不可区分。

## 结论（如实记录）

1. **任务饱和**：5 种方法全部 100% 成功率、0% 碰撞，最终编队误差集中在 1.28–1.61 m，最终窗口无区分空间。
2. **无可测差异**：全部两两比较在 Holm 校正后均不显著；此前 3-seed 的 −18.5% 编队增益不成立。
3. **增益不来自相位语义**：Phase-Aware 与 Uniform（同一 LLM、去掉相位信息）几乎相同，Rule-Based 数值最好；相对 Baseline 的差异只能归因于“存在元控制调节”。
4. **3-seed 高估是小样本效应**：原 3 个种子（21/618/2024）的 Baseline 编队误差均值 2.212 m 位于全部 120 个三种子子集的 98.3 分位；120 个子集的 Δ 中位数 −0.244 m、91.7% 为负（方向稳定、幅度被高估）。
5. **最终指标与样本效率指标一致**：补算前 1000 集 AUC 后，80 项配对检验经 Holm 校正**无一项显著**；phase vs baseline 的 `auc_acquisition` 原始 p=0.041、校正后 p=1.0，`auc_pairwise_error` 亦不显著。说明不是"只看最终窗口"造成的假阴性。
6. **晚期相位通道失效**：292 次 LLM 咨询中仅 76 次产生更新（107 条）；late 阶段 172 次咨询 **0 次生效**。原因是提示词列出了白名单外参数（`w_success`、`entropy_coef`），LLM 每轮都提议这两项，全部被判 unauthorized；同时指标型相位检测在 ep≈600 就切到 late，`episodes_by_phase = {early: 203, mid: 400, late: 1897}`，76% 的训练时间落在失效的晚期。

> 因此该结果只能说明“当前实现的 phase-aware 在 3D 饱和任务上无可测优势”，不能据此否定相位语义。修复晚期通道（prompt 只列白名单参数 + 校准 late 触发）后需重跑 3-seed 对照。

## 文件说明

| 路径 | 内容 |
|---|---|
| `00_协议结果说明.md` | 服务器端原始说明（含运行信息与结论） |
| `01_汇总/summary_metrics.csv|json` | 5 方法均值 ± 样本标准差 |
| `01_汇总/per_seed_metrics.csv` | 50 行逐种子指标 |
| `01_汇总/experiment_config.json` | 本次协议完整配置 |
| `01_汇总/fig_*.png` | 9 张对比/收敛图 |
| `02_逐run文本/<method>_seed<k>/` | `results.json.gz`、`config_snapshot.json`、`matched_schedule.json`、`best_checkpoint.json`、`llm_calls.jsonl` |
| `03_日志/` | 协议完整日志（含每 100 集进度行） |
| `analysis/` | `analyze_3d_protocol.py` 的输出：逐种子扩展指标、80 项配对检验（Holm）、3-seed 子集稳定性、晚期 LLM 审计 |
| `MANIFEST.sha256` | 本目录全部文件的 SHA256 |

## 复现与校验

```bash
# 校验归档完整性
cd results/3d_paper_10seeds && sha256sum -c MANIFEST.sha256

# 解压单个 run 的完整历史
python -c "import gzip,shutil; shutil.copyfileobj(gzip.open('02_逐run文本/phase_aware_seed21/results.json.gz'), open('/tmp/r.json','w'))"

# 从仓库根复算汇总指标（文本归档即可，不需要 .pth）
python scripts/analyze_3d_protocol.py \
  --results-dir results/3d_paper_10seeds \
  --out-dir results/3d_paper_10seeds/analysis
```

## 相关文档

- 实验记录与撤回说明：`docs/实验记录_撤回_3seed_3D优势_20261024.md`
- 第 4 周周报：`docs/舒毓川_2026年10月第4周周报.md`
- 3D 桥接差距：`docs/3D桥接仿真差距记录_2026-10.md`
