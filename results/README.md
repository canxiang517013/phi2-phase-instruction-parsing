# results/：AST 线的训练与仿真运行产物

> 状态：现行说明（2026-11-27）。每个实验目录应有 `run_meta.json`、`MANIFEST.sha256`、汇总与逐条原始数据，规范见 `docs/platform/03_数据与结果存储规范.md`。哪些目录缺 `run_meta` 或 MANIFEST 见 `docs/overview/inventory/data_results.md`。
> SafePlan-UAV 的运行产物已于 2026-11-27 迁到 `projects/safeplan_uav/results/`，说明见 [`../projects/safeplan_uav/results/README.md`](../projects/safeplan_uav/results/README.md)。

## 实验目录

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

## 不入库的内容

`results/*/adapter*/` 下的 LoRA 权重、`*.pth` 策略检查点、`tensorboard/`、`*.tar.gz` 不入库。它们的哈希记录在所属 MANIFEST 中，并在 `configs/manifest_external_assets.json` 里声明。`3d_*/` 下的 `**/runs/` 子目录是实验结果，**已入库**——此前它们被一条未加锚点的忽略规则挡在外面。

## 一条历史

`results/**/runs/` 下的 259 个结果文件曾经被 `.gitignore` 里未加锚点的 `runs/` 规则静默忽略，`git status` 完全看不见它们。2026-11-26 把规则改成 `/runs/` 后恢复入库。
