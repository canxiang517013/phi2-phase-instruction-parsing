# 主工作区相对 HEAD 的差异，及其被快照 `688f63c` 吸收的情况（2026-11-26）

- 主工作区：`master` @ `8ca2a71`，本次未做任何改动；`git status --short -uall` 计数 `{' M': 47, ' D': 133, '??': 1484}`
- 快照分支：`restructure/platform-v1` @ `688f63c`，跟踪文件 3118 个

## 已修改的被跟踪文件（47 个）：全部已被快照吸收

- 字节完全一致：34 个
- 仅换行符归一化后一致（这些路径不在 `-text` 规则下）：13 个
    - `README.md`
    - `adapters/dmpc_v5ctrl/README.md`
    - `docs/00_投稿约束卡_20261027.md`
    - `docs/01_实验基座_20261027.md`
    - `docs/03_差距与创新_20261027.md`
    - `docs/04_交叉分析_20261027.md`
    - `docs/05_补实验清单_20261027.md`
    - `docs/P0_执行手册_20261027.md`
    - `results/3d_f10seeds_20261027/analysis_armF_10seeds/analysis_summary.md`
    - `results/3d_f10seeds_20261027/analysis_armF_10seeds/per_seed_extended.csv`
    - `results/3d_round2_20261024/04_分析汇总/analysis_summary.md`
    - `results/3d_round2_20261024/04_分析汇总/per_seed_extended.csv`
    - `src/training/experiment_core_3d.py`
- 内容不同：0 个

## 已删除的被跟踪文件（133 个，快照未记录删除，分支中仍保留）
- `server_pkg_20261027`：21
- `server_pkg_20261027.zip`：1
- `server_pkg_F10seeds_20261027`：54
- `server_pkg_F10seeds_20261027.zip`：1
- `server_pkg_quant3seeds_20261028`：12
- `training_3d_bundle`：11
- `training_3d_bundle.zip`：1
- `training_3d_fix_bundle_20261024`：10
- `training_3d_fix_bundle_20261024.zip`：1
- `training_3d_round2_bundle_20261024`：9
- `training_3d_round2_bundle_20261024.zip`：1
- `training_3d_round3_bundle_20261024`：10
- `training_3d_round3_bundle_20261024.zip`：1

## 未跟踪文件（1484 个）
- 已入快照：1435 个
- 未入快照、按策略忽略：49 个
    - `cr_m.json`：1
    - `cr_one.json`：1
    - `cr_w.json`：1
    - `crossref_batch.json`：1
    - `docs/.weekly_20261106_extracted.md`：1
    - `results/qwen_v04_seeds_20261125/adapter_fields_s20261125`：11
    - `results/qwen_v04_seeds_20261125/adapter_fields_s20261126`：11
    - `results/qwen_v04_seeds_20261125/adapter_nofields_s20261125`：11
    - `results/qwen_v04_seeds_20261125/adapter_nofields_s20261126`：11

## 快照新增、但主工作区 `git status` 不显示为未跟踪的文件（259 个）
原先被未锚定的 `runs/` 规则静默忽略的实验结果（`results/**/runs/` 下）。主工作区磁盘上文件存在，只是 Git 看不见。
- `results/3d_f10seeds_20261027`：80
- `results/3d_fix_arms_20261024`：78
- `results/3d_round2_20261024`：56
- `results/3d_round3_20261027`：45
