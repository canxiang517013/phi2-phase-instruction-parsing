# E02：五档量化 ×3 训练 seed（服务器矩阵）

- **问题**：Q4 相对 Q8 是否真的出现“悬崖”；结论能否跨训练 seed、跨环境复现。
- **设计**：v5 数据 330 条、400 步 QLoRA；seeds 20261027/28/29；每 seed FP16（仅 phase）+ Q8/Q6/Q5/Q4 × basic/phase/robust；共 39 组。
- **代码**：`src/training/train_qlora.py`、`merge_and_quantize.py`；`src/evaluation/eval_run.py`；`src/evaluation/run_matrix.py`。
- **结果**：
  - Q4−Q8 phase 配对 Δ = −1.0 / −1.5 / +2.0pp；均值 **−0.17 ± 1.89pp**；McNemar 0/3 显著。
  - basic 全档最低 97.9%；FP16/Q8 phase 0.838±0.146 / 0.828±0.131。
  - Q8 phase 跨 seed 68.0–93.0%（25pp）；同 seed 本地 54.5% vs 服务器 93.0%。
  - 旧 16.5pp 悬崖来自单个 2026-09-06 GGUF；同 adapter 复量化 −6.0pp；本地新 seed −2.0/−3.5pp。
- **证据**：`evaluation/quant_3seeds_server_20261027.md`；`results/quant_3seeds_server_20261027/`；`evaluation/quant_replication_20261028.md`；`返还主机_20261022/14_quant3seeds_v2_20261027/`。
- **状态**：完整；Q4 悬崖未复现。
- **未解决**：0.5B 仅 1 seed；旧 GGUF 构建记录缺失；跨环境方差大；D4 本地 4-bit 不可横比。
- **与主张关系**：B（主证据）。
