# bundles_20261027：历史交付包

> 状态：归档（2026-11-26 从仓库根移入）。**只增不改。** 这些是 2026-10-24 至 10-28 发往实验室服务器的一次性运行包，内容是当时 `src/training/`、`scripts/` 等文件的副本加上运行说明。它们不是现行入口，以 `src/` 与 `scripts/` 下的版本为准。

## 内容

| 目录与同名 zip | 用途 | 原始日期 |
|---|---|---|
| `server_pkg_20261027/` | Arm F、G 与降速 probe 的运行包 | 2026-10-27 |
| `server_pkg_F10seeds_20261027/` | Arm F 扩到 10 seeds 的运行包。其中 `baseline_10seeds/` 的 30 个文件与 `results/3d_paper_10seeds/02_逐run文本/baseline_*/` 完全相同 | 2026-10-27 |
| `server_pkg_quant3seeds_20261028/`（只有目录，zip 在 `F:\phi2_artifacts\archives\`） | 五档量化 × 3 seeds 的训练包 | 2026-10-28 |
| `training_3d_bundle/` | 3D MAPPO 训练包，含十种子协议的训练指南 | 2026-10-26 |
| `training_3d_fix_bundle_20261024/` | 四臂修复包 | 2026-10-24 |
| `training_3d_round2_bundle_20261024/` | 第二轮包 | 2026-10-24 |
| `training_3d_round3_bundle_20261024/` | 第三轮包（目录名的日期是 1024，内容是 10-27 的事） | 2026-10-27 |

## 为什么要归档

- 它们是同一批代码在几个时间点的快照：`experiment_core_3d.py` 在这里有 6 份副本、5 个版本，容易与 `src/training/` 的现行版本混淆。
- 仓库 2026-11-12 的清理记录（`docs/P0_6_清理待确认_20261112.md`）已经把它们的磁盘原件移到了 `F:\phi2_artifacts\archives\`。
- 每个包自带 `SHA256SUMS.txt`，内容可自行校验。

## 是否从 Git 中移除

主工作区的磁盘上这些文件已经不存在。是否在 Git 里也记录删除（`git rm`，历史仍可找回），需要人确认；在此之前它们保留在这里。
