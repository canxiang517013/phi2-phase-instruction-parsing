# RUN_META 规范（P0-1）

> 目的：任何进入报告/论文/复现包的数字，必须能回答四个问题：  
> **哪份代码、哪份配置、哪个 seed、哪条命令。**

## 1. 每个实验目录必须有的文件

```text
results/<experiment>/
  run_meta.json          # 本规范
  config_snapshot.json   # 实际生效配置，不是默认配置
  results.json/csv       # 原始逐 episode/逐 seed 结果
  summary.md             # 汇总，不得替代原始数据
```

`run_meta.json` 最小字段：

```json
{
  "created_utc": "2026-11-12T08:00:00+00:00",
  "command": ["python", "tools/run.py", "safeplan_uav", "scripts/run_direction_pilot.py", "..."],
  "seed": 20261112,
  "config": {"path": "configs/game_3v3.json", "sha256": "...", "bytes": "..."},
  "datasets": [{"path": "projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl", "sha256": "...", "bytes": "..."}],
  "python": "3.11.9",
  "platform": "Linux-...",
  "git": {"commit": "70703f8...", "dirty": true},
  "note": "what this run is testing"
}
```

`dirty=true` 不是错误，但必须配合 `git diff --stat` 或 patch 归档；否则该 run 只能标为“可追溯但不可重建”。

## 2. 生成方式

通用入口（项目里的脚本经 `tools/run.py` 启动：脚本从自己所在的目录推导数据路径，同时要从仓库根导入 `src`，直接按路径运行会找不到 `src`）：

```bash
python scripts/write_run_meta.py \
  --out projects/safeplan_uav/results/comm_factorial_20261111/run_meta.json \
  --config projects/safeplan_uav/results/comm_factorial_20261111/comm_config.json \
  --dataset projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl \
  --seed 20261111 \
  --note "B factorial: 6 arms x 3 speeds x 10 episodes" \
  -- python tools/run.py safeplan_uav scripts/run_direction_pilot.py --comm-profile factorial
```

A repair 评估器已经自动写 `run_meta.json`：

```bash
python tools/run.py safeplan_uav scripts/run_repair_pilot_eval.py \
  --dataset projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl \
  --out-dir projects/safeplan_uav/evaluation/repair_pilot_a_v0.2.1_policy_check_20261112/heldout \
  --split heldout
```

## 3. 归档规则

- `run_meta.json`、`config_snapshot.json`、`MANIFEST.sha256` 必须一起提交。
- 如果 `git.dirty=true`，在同一目录放 `git_diff.patch`；patch 必须能应用到 `git.commit`。
- 事后补写的元数据必须加 `"reconstructed": true`，并在 `reconstructed_note` 说明“原运行代码未提交、当前 HEAD 不足以代表当时代码”。
- 不存在“事后补一个大概的 config”这种做法；无法还原就写 `unverifiable`，不要编造。
- 日期使用实际 UTC 写入时间；文件名可以写计划日期，但正文必须区分“计划日期”和“运行时间”。

## 4. 当前状态

- 3D 10-seed：已有 50 个 `config_snapshot.json` 与 200 项 `MANIFEST.sha256`，缺 commit；补 `run_meta.json` 时 commit 写 `70703f8`、`dirty=true`，并注明“11 月代码未提交”。
- A v0.2.1：全量与 heldout 两个目录已生成 `run_meta.json`。
- B/C/3v3：P1 阶段补齐，未补前只能标为“有配置、无 commit”。
