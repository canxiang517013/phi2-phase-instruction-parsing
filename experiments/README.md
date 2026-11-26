# experiments/：E1–E18 实验索引

> 目标：一个实验一个入口，回答“问题/方法/运行/结果/状态/证据”。代码不复制，指向 `src/`、`scripts/`、`phase-aware-repro/`；结果指向 `results/` 或 `evaluation/`。
> 当前为**索引层**；每个 E 目录的 README 按本表逐条填充（阶段 3 继续）。

## 使用方式

```bash
# 例：复跑 E2 量化矩阵（服务器）
PREFIX=... bash scripts/...        # 见对应 README
# 例：复跑 E6 闭环
PREFIX=A_v5 START=0 END=19 PHI2_MODEL=phi2-phased-v5-q5_k_m.gguf \
  bash scripts/p04_run_A_batch.sh
```

## E1–E18

| ID | 问题 | 方法 | 代码/入口 | 结果/证据 | 状态 |
|---|---|---|---|---|---|
| E1 | 师兄 MAPPO 能否独立复现 | 四臂×10 预注册 seed + 31415 诊断 | `phase-aware-repro/scripts/*` | `phase-aware-repro/results/` 43 run；7/10 定量一致 | 完整 |
| E2 | 五档量化对相位解析的影响 | 5 档×3 seeds×600 条；同 adapter 复量化；逐轴 | `src/evaluation/run_matrix.py`、`eval_run.py` | `evaluation/quant_3seeds_server_20261027.md`；`results/quant_3seeds_server_20261027/` | 完整；Q4 悬崖未复现 |
| E3 | 相位收益来自哪里 | G1–G7 负对照 | `src/evaluation/gen_causal.py`、`gen_g7_trainset.py` | `evaluation/P0-3_实验记录.md`；`results_v2/*causal*` | 完整（单模型） |
| E4 | 安全层能否拦截危险且不误拦 | 规则验证 + 全语料回放 | `src/common/safety_layer.py` | `evaluation/safety_residual_analysis.md`；拦截 100%、误拦 0/240 | 完整（语料） |
| E5 | PhaseLink 断连/重放是否安全 | 五场景故障注入 pilot | `src/common/phase_link.py`、`run_comm_pilot.py` | `evaluation/P1_comm/` | pilot |
| E6 | 2D 相位→SLM→安全层→PX4 是否闭环 | 4 机×3 模型×20 集×6 指令；命令级 McNemar | `src/nodes/edge/mission_commander_node.py`、`scripts/p04_*` | `evaluation/p04_sim_A_results.md`；`results/p04_sim_A/` | 完整命令级；任务成功率 0 |
| E7 | 四机红蓝对抗能否跑通 | 2v2 单次 180s；裁判 | `src/nodes/referee/referee_node.py`、`phase_generator_adv.py` | commit 0793af8；无日志 | pilot |
| E8 | 3D 优化版 3-seed 是否 phase-aware 更优 | 3 seeds；编队/跟随 | `src/training/experiment_core_3d.py` | `results/3d_optimized_20261022/` | **已撤回 −18.5%** |
| E9 | 3D 5 方法×10 seed 是否差异 | 50 run；AUC/置换/Holm | 同上 | `results/3d_paper_10seeds/` | 完整；饱和/负结果 |
| E10 | 3D 修复四臂 A–D | 18 run | 同上 | `results/3d_fix_arms_20261024/` | pilot |
| E11 | Arm E 组合负效应 | 10 seeds | 同上 | `results/3d_round2_20261024/` | 完整（归因） |
| E12 | F/G 2×2 归因 | 6 run | 同上 | `results/3d_round3_20261027/` | pilot；bounds 主因 |
| E13 | F 10 seeds 是否更优 | 20 run；p_holm | 同上 | `results/3d_f10seeds_20261027/` | 完整；Δ−0.364、p_holm=0.210 |
| E14 | 执行器滞后 | tau/probe400/600/0.5/0.7 | 同上 | `results/3d_round2/3` | pilot；FULL=0 |
| E15 | 3v3 六机能否联调 | 六机代码+方案 | `src/nodes/referee/referee_3v3.py`、`phase_generator_3v3.py` | 无联调 | 不可引用 |
| E16 | v6.1/6.2/6.3 数据修复 | 3 版数据；400 步 | `src/training/train_qlora_v6lc.py` | `adapters/dmpc_v6_3/`、`docs/training_runs/` | 训练完成；前两版失败 |
| E17 | D4 门禁 | 本地 4-bit 评测 | `src/evaluation/eval_run.py` | `results/d4_gate_20261026.log`、`docs/v6.3_D4门禁报告` | 完整（本地） |
| E18 | 外部 0.5B 基线 | B1 zero-shot；B1b 同预算 LoRA；B2 LMUCS 原生 | `scripts/eval_ollama_baseline.py`、`train_qlora.py` | `evaluation/results_ollama/`、`b1b_qwen_baseline.md`、`lmucs_native_accuracy.txt` | 部分；B1b 单 seed |

## 每个 E 目录的 README 模板

```markdown
# E0x <标题>

- 问题：
- 方法/设计：
- 数据/模型/seed：
- 运行命令：
- 指标与结果：
- 证据路径：
- 状态：完整 / pilot / 已撤回 / 不可引用
- 未解决问题：
- 与主张（A/B/C/D）的关系：
```

## 归档约定

- 代码只链接，不复制；结果只索引，不搬动。
- 每个 E 目录最终含 `README.md`、`config/`（如有）、`MANIFEST.sha256`（结果文件）。
- 已撤回的 E8、未联调的 E15 在 README 顶部加红色横幅，避免误引用。
