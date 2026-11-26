# 服务器 3-seed 量化矩阵归档（2026-10-27 回传）

来源：`返还主机_20261022/14_quant3seeds_v2_20261027/02_结果/`（官方修订版协议）。
服务器：RTX 4090，conda `syc_phi2`，torch 2.5.1+cu121，llama.cpp 本地编译，llama-cpp-python 0.3.36 CUDA。
训练：v5 数据 330 条，400 步，QLoRA r=8；seeds 20261027 / 20261028 / 20261029。
评测：`eval_run_v2`（与本地同 SHA256），phase_200 / basic_240 / robust_160，采样 seed 20260906。

## 核心结果

| 指标 | 值 |
|---|---|
| 完整性 | 39/39（3 seeds × [FP16 phase + 4 档 × 3 测试集]） |
| Q4−Q8 phase（配对） | −1.0 / −1.5 / +2.0pp，均值 **−0.17 ± 1.89pp**，0/3 McNemar 显著 |
| basic | 12 个非 FP16 组合最低 **97.9%**，多数 99.9–100% |
| FP16 / Q8 phase | 0.838 ± 0.146 / 0.828 ± 0.131 |
| seed 方差 | Q8 phase 68.0 / 87.5 / 93.0%（25pp） |
| tz（Q8→Q4） | −1.0 / −4.1 / 0.0pp（均值 −1.7pp） |

结论：2.7B 上 Q4 没有可检测的 phase 代价；旧 16.5pp“Q4 悬崖”不可复现。详见
`evaluation/quant_3seeds_server_20261027.md`。

## 目录

- `results_v2/`：39 组逐条 JSONL + meta + summary；
- `quant_3seeds_summary.md`：服务器生成的 3-seed 均值±sd 与 McNemar；
- `00_quant3seeds_v2结果说明.md`：回传方说明（环境、修复、验收）；
- `MANIFEST.sha256`：119 个文件的 SHA256 与字节数。

日志与 GGUF 未归档：日志在 `返还主机_20261022/14_quant3seeds_v2_20261027/03_日志/`，
GGUF/adapter 可按 `docs/P0_执行手册_20261027.md` §3 从 adapter + 基座重建。
