# 2026-10-29 收口变更记录

> 本文件记录“冻结快照之后”新增/修改的内容。冻结快照（TREE/MANIFEST/git_state/env_versions）保持原样，用于回退审计。
> **没有移动、删除任何现有文件**；只新增目录/文档/脚本，并修改了少量文档（README、01/03/04 等已在 git 中显示 modified）。

## 新增

- `knowledge_base/`：静态知识库（site/data/content/notebooks/serve.py）。
- `knowledge_base/content/01_project_overview.md`、`02_timeline.md`。
- `knowledge_base/content/learning/`：M0–M4、M1_paper_notes、00_learning_path。
- `knowledge_base/data/`：project/timeline/papers/learning/graph JSON + README。
- `knowledge_base/notebooks/`：ppo_gae、mappo_toy、qmix_toy、maddpg_toy、p04_replay + README。
- `knowledge_base/site/`：index.html、assets/app.js、assets/style.css。
- `knowledge_base/site/viewer.html` + `assets/viewer.js` + `assets/viewer.css`：服务端 Markdown 阅读器（TOC/复制/进度）。
- `knowledge_base/data/stages.json`：9 个阶段材料包（论文/文档/代码/练习/验收/坑）。
- `experiments/`：E01–E18 目录 + 索引 README + E02/E06/E09/E13/E18 详细 README。
- `results/sim_bridge_2d/README.md`、`results/sim_bridge_3d/README.md`、`results/3d_optimized_20261022/README.md`。
- `evaluation/results_ollama/README.md`、`evaluation/results_v2_run1_seednone/README.md`。
- `archive/README.md`、`archive/deprecation_list.md`、`archive/2026-07_08/README.md`、`archive/2026-09_10/README.md`、`archive/packages/README.md`。
- `artifacts/README.md`、`artifacts/INVENTORY.tsv`、`artifacts/REBUILD.md`。

## 修改

- `README.md`：顶部加“2026-10-29 收口入口”。
- 01/03/04/05/00/P0 手册：本轮之前已回填 3-seed/60 集/契约缺口（git modified）。
- `src/common/phase_rules.py`、`safety_layer.py`、`launch/launch_4uav_p04_closed.sh`：本轮之前已修改（契约/EPISODE_TICKS）。

## 未做（等确认）

- 未移动 39GB GGUF/merged/models 到 F:。
- 未删除任何临时目录/旧产物。
- 未 commit/push。
- 未复制付费论文全文；`papers_local/` 为空，等用户放 PDF。

## 下一步

1. 用户确认 `archive/deprecation_list.md` 的删除/移动清单。
2. 用户确认是否 commit 本轮代码/文档。
3. 11 篇 AST 逐篇精读、5 篇 RL 段落级双语、LMUCS 适配层。
