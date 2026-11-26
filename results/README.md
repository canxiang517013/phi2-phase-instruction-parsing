# results/：训练与仿真运行的原始产物

> 状态：现行说明（2026-11-26）。每个实验目录应有 `run_meta.json`、`MANIFEST.sha256`、汇总与逐条原始数据，规范见 `docs/platform/03_数据与结果存储规范.md`。哪些目录缺 `run_meta` 或 MANIFEST 见 `docs/overview/inventory/data_results.md`。

## AST 线

| 目录 | 内容 |
|---|---|
| `quant_3seeds_server_20261027/` | **五档量化 × 3 seeds × 600 条**的服务器官方结果。AST 线 claim B 的原始证据 |
| `p04_sim_A/` | P0-4 实验 A：3 个模型 × 20 集，360 条命令级样本 |
| `p04_sim_20261029/`、`p04_reconfigure_20261106/` | P0-4 的 pilot 与 RECONFIGURE 契约重跑 |
| `3d_paper_10seeds/` | **3D 五方法 × 10 seeds** 的协议结果，含 50 个 run 的文本产物 |
| `3d_f10seeds_20261027/`、`3d_fix_arms_20261024/`、`3d_round2_20261024/`、`3d_round3_20261027/` | 3D 的修复四臂与归因实验 |
| `3d_optimized_20261022/` | 3D 优化版 3-seed 预实验。−18.5% 的结论已撤回 |
| `3d_feedforward_20261103/`、`…_server_20261103/`、`3d_feedforward_fix_server_20261103/` | 执行器前馈平滑实验 |
| `sim_bridge_2d/`、`sim_bridge_3d/` | 策略接入 PX4 仿真的桥接日志 |
| `formation_safe60_smoke/` | `safe60` 编队几何的冒烟 |
| `wsl_deploy_backup_20261105/` | WSL 部署前的备份 |
| `d4_gate_20261026.log` | v6.3 的 D4 门禁日志 |

## SafePlan 线

| 目录 | 内容 |
|---|---|
| `qwen_sft_v03_20261119/` | Qwen0.5B v0.3 SFT 冒烟：训练日志、heldout 逐条推理 |
| `qwen_ablation_prompt_fields_20261120/` | 提示字段消融与依赖测试（G1） |
| `qwen_v04_20261120/` | v0.4 去字段重训（G2） |
| `qwen_v04_seeds_20261125/` | **冻结之后**：v0.4 模板不相交 heldout 上的多 seed 复训 |
| `audit_week_20261125/` | 冻结之后：11-25 重新审核的逐条推理 |
| `game_3v3_randomized_3seeds_20261120/` | 3v3 随机化 + 3 seeds，已退役为负对照 |
| `comm_factorial_20261111/`、`comm_pilot_extended_ttl20_20261110/` | 方向 B（通信扰动）的最小实验，已并入 SafePlan |
| `alloc_enhanced_40_20261112/`、`alloc_enhanced_smoke_20261111/` | 方向 C（任务分配）的最小实验，已并入 SafePlan |
| `direction_pilot_20261105/`、`llm_safety_*_20261105/` | 方向选择的 pilot |
| `game_3v3_*`（smoke、train20、train100、rule_baseline） | 3v3 的冒烟与小规模训练，均为预实验 |

## 不入库的内容

`results/*/adapter*/` 下的 LoRA 权重、`*.pth` 策略检查点、`tensorboard/`、`*.tar.gz` 不入库。它们的哈希记录在所属 MANIFEST 中，并在 `configs/manifest_external_assets.json` 里声明。`3d_*/` 下的 `**/runs/` 子目录是实验结果，**已入库**——此前它们被一条未加锚点的忽略规则挡在外面。

## 一条历史

`results/**/runs/` 下的 259 个结果文件曾经被 `.gitignore` 里未加锚点的 `runs/` 规则静默忽略，`git status` 完全看不见它们。2026-11-26 把规则改成 `/runs/` 后恢复入库。
