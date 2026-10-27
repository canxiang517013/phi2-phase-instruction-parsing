# 服务器训练包：量化 3-seed 矩阵（2026-10-28）

## 需要在服务器上训练的内容

| 任务 | 内容 | 预计（4090） |
|---|---|---|
| **A. v5 QLoRA ×3 seeds** | seeds 20261027 / 20261028 / 20261029，400 步，v5 数据（330 条） | 3 × 8–12 min |
| B. 合并 + 五档量化 | 每 seed：FP16 → Q8_0 / Q6_K / Q5_K_M / Q4_K_M | 3 × 5–8 min |
| C. 评测 | 每 seed：**FP16 只跑 phase**（慢），Q8/Q6/Q5/Q4 跑 basic+phase+robust | 3 × 50–60 min |
| D. 汇总 | 3-seed 均值±sd + Q4 vs Q8 McNemar | 秒级 |

**总计约 3.5–5 h**（不含环境准备）。FP16 推理约 4 s/条（2.7B FP16 受内存带宽限制），是主要耗时；因此脚本只对 FP16 跑 phase_200。本包**不包含** LMUCS 推理（P0-1 已完成）和 Qwen 0.5B 公平基线 B1b（脚本未就绪，另行准备）。

## 本包是什么

覆盖到服务器仓库根目录的补丁包，包含：

```
src/training/train_qlora.py          # 支持 PHI2_SEED；默认行为不变
src/training/merge_and_quantize.py   # 支持 PHI2_VER/PHI2_SEED
src/evaluation/eval_run.py           # v2 六指标评测（自导入循环已修复）
evaluation/eval_run.py               # 原版判分函数（v2 依赖）
evaluation/testsets/basic_240.jsonl
evaluation/testsets/phase_200.jsonl
evaluation/testsets/robust_160.jsonl
datasets/dataset_phased_v5.jsonl     # 330 条 v5 训练集
scripts/summarize_quant_seeds.py     # 3-seed 汇总（打印 Markdown 到 stdout）
run_quant_3seeds.sh                  # 一键执行
```

**不包含**（服务器应已有）：

- `models/phi-2/`（基座模型，约 5.4GB）
- `llama.cpp/`（`convert_hf_to_gguf.py` + `build/bin/llama-quantize.exe`）
- conda 环境（`syc_phi2`，按实验室 AGENTS.md；或你之前训练 QLoRA 用的环境）

## 运行步骤

```bash
# 1) XFTP 上传 server_pkg_quant3seeds_20261028.zip 到自己的目录
cd /home/abc/桌面/syc/<你的仓库根目录>
unzip -o server_pkg_quant3seeds_20261028.zip

# 2) 检查覆盖文件；如果仓库有 git，先 git status 确认可回退
git status --short

# 3) 环境
conda activate syc_phi2        # 或你训练 QLoRA 用的环境

# 4) 一键执行（约 3.5–5 h）
bash run_quant_3seeds.sh
```

脚本会逐 seed 执行：训练 → 合并 → FP16 转换 → 4 档量化 → 5 档 ×3 测试集评测 → 汇总。任一步失败会停止，看最后一行 `=====` 判断。

## 产物与验收

- `evaluation/results_v2/v5_s<seed>-<tier>_<testset>_results.jsonl`（逐条）；
- `evaluation/quant_3seeds_summary.md`（3-seed 均值±sd + Q4 vs Q8 McNemar）；
- `logs/`（训练/量化/评测日志）。

验收标准（2026-10-28 修订，按“复现性/边界估计”而非“确认悬崖”）：

1. 3 seeds ×5 档（FP16 只 phase）×3 测试集全部有结果；
2. 报告每 seed 的 Q4−Q8 配对 Δ、3 seed 的均值±sd、McNemar exact p；
3. basic 在 3/3 seed ×5 档 ≥97%（部署底线）；
4. 3 seed 的 FP16/Q8 phase 主指标均值±sd（训练 seed 方差，必须报告）。

**重要背景**：本地已用同一 pipeline 做过两个 seed 的预检，Q4−Q8 仅 −2.0pp（p=0.585）与 −3.5pp（p=0.210）；把**同一个 v5 adapter** 用当前工具链重新量化，也只得 −6.0pp（p=0.043）。旧的 41.5% vs 58.0%（−16.5pp）“Q4 悬崖”来自 2026-09-06 的单个 GGUF 产物，重跑旧文件仍是 41.5%，但从同一 adapter 复量化无法复现。因此本包的目的**不是**“3/3 seed 都低于 Q8 ≥10pp”，而是给出 3 seed 的配对区间，判断 Q4 的 z 轴代价到底有多大。原“第二个 seed <5pp 就停”的停止规则作废，请把 3 个 seed 跑完（样本量比中途停止更有价值）。

## 回传

```
evaluation/results_v2/v5_s*-*_results.jsonl
evaluation/quant_3seeds_summary.md
logs/
```

`.gguf` 与 adapter 不用回传（太大）；如果方便，回传 `evaluation/results_v2/` 整个目录即可。

## 注意

- 如果 `adapters/dmpc_v5_s20261027` 等目录已存在，脚本会覆盖训练产物；先备份或改名。
- `models/phi-2` 必须存在；否则先运行仓库的 `src/training/download_model.py` 或从主机拷贝。
- 脚本会自动选择 `./llama.cpp/build/bin/llama-quantize`（Linux）或 `.exe`（Windows）；两者都不存在时先编译 llama.cpp。
- 本包训练的是 v5 数据（330 条），不是 v6.3（485 条）；目的是估计 Q4−Q8 的跨 seed 配对代价与训练 seed 方差，不是“复现悬崖”。
- 训练种子是 20261027/28/29；如需把原 v5 作为第三个点，可把 `SEEDS` 改成两个新 seed，并在论文中注明原 v5 的构建记录不完整。
