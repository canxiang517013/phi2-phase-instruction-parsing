# adapters/：入库的 LoRA 权重

> 状态：现行说明（2026-11-26）。这些是 Phi-2 与 Qwen 指令解析任务的 adapter。SafePlan 的 Qwen adapter 不入库，在各 `results/*/adapter*/` 下。

| 目录 | 基座 | 来源 | 权重 | 说明 |
|---|---|---|---|---|
| `dmpc_v5` | Phi-2 2.7B | `dataset_phased_v5.jsonl` | 有 | **主力 adapter**。2026-10-15 在 RTX 4090 上的复训件 |
| `dmpc_v5_original` | Phi-2 2.7B | 同上 | 有 | 原机器的权威件，只读 |
| `dmpc_v5ctrl` | Phi-2 2.7B | — | 有 | `dmpc_v5` 的逐字节副本，**不是新的训练**。用来从同一 adapter 重新量化而不覆盖原件 |
| `dmpc_v6_3` | Phi-2 2.7B | `dataset_v6_3.jsonl` | 有 | 修复机号 bug 后的重训版 |
| `dmpc_v6lc` | Phi-2 2.7B | `dataset_v6lc.jsonl` | 有 | 长上下文版 |
| `dmpc_qwen05b_v5` | Qwen2.5-0.5B-Instruct | v5 | 有 | 同预算 0.5B 基线（B1b），不是主模型 |

`dmpc_v5ctrl` 与 `dmpc_qwen05b_v5` 的 `README.md` 是手写的来源说明；其余四个目录的 `README.md` 是 PEFT 自动生成的模型卡模板，没有项目信息。

## 注意

- `dmpc_v5ctrl` 与 `dmpc_qwen05b_v5` 的权重在 2026-10-27 的提交说明里写了"新增训练产物"，但文件直到 2026-11-26 的快照才入库。
- 每个目录各带一份约 4–11 MB 的分词器，内容与基座相同。
- **六个目录的 `adapter_config.json` 里，`base_model_name_or_path` 都是训练时的绝对路径**（服务器的 `phi2-training/` 或 `syc/`，或本机的 `D:\2026-2027\`）。换机器加载时需要覆盖这个路径。
- `adapters/*_smoke/` 与 `adapters/dmpc_v5_s*/` 是冒烟与多种子实验的产物，按 `.gitignore` 不入库。
- 重建命令见 `artifacts/REBUILD.md`。
