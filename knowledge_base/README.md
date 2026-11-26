# knowledge_base/：项目知识库

一个离线、零依赖的项目知识库：项目分析、时间线、实验索引、论文卡片、知识图谱、9 阶段学习材料包。

## 完成度（2026-10-29）

**已完成**
- 项目总览（A–E 五块、E1–E18、未解决问题）。
- 时间线（10 个事件 + 7 个转折）。
- 实验索引与 5 个重点实验 README；结果目录补齐。
- 论文库：5 RL + 11 AST + 5 竞品 + LMUCS 卡片；5 RL 中文精读+公式；11 AST 摘要卡。
- 5 个可运行复现：PPO/GAE、MAPPO、QMIX、MADDPG、P0-4 回放（全部 smoke 通过）。
- 9 个阶段材料包（W0–W8）：论文/项目文档/代码命令/概念/练习/验收/常见坑/交付物。
- 服务端 Markdown 阅读器：TOC、表格、代码复制、阅读进度；中文不再乱码。
- 静态知识库六视图 + 搜索 + 图谱 + 总览图表；离线可用。
- 冻结快照、清理候选、归档 staging（未删除/未移动）。

**待补（下一批）**
- 5 篇 RL 的段落级英中对照（arXiv 全文）。
- 11 篇 AST 的页码级双语摘录（Zotero PDF；付费内容不复制全文）。
- LMUCS prompt→JSON 适配层。
- 归档删除/移动执行（需确认）；commit/push（需确认）。

## 启动

```bash
# Windows（推荐；.venv 里有 markdown-it-py）
.venv/Scripts/python.exe knowledge_base/serve.py
# Linux / 已装 markdown-it-py 的环境
python knowledge_base/serve.py
# 打开 http://127.0.0.1:8000/knowledge_base/site/
```

> 不要直接双击 `site/index.html`：浏览器会阻止 `fetch` 读取 JSON。`serve.py` 只监听 127.0.0.1，无外部依赖。
> Markdown 链接由 `serve.py` 服务端渲染成阅读器（TOC/表格/代码复制），直接访问 `.md` 也带 UTF-8 charset，不再乱码。

## 目录

```
knowledge_base/
├─ serve.py                 # 静态服务 + 服务端 Markdown 阅读器（8000）
├─ site/
│  ├─ index.html            # 单页应用
│  ├─ viewer.html           # 阅读器壳（实际由 serve.py 渲染）
│  ├─ assets/app.js         # 六个视图 + 搜索 + 图谱
│  ├─ assets/viewer.js      # TOC/复制/进度
│  ├─ assets/style.css
│  └─ assets/viewer.css
├─ data/
│  ├─ project.json          # 主张/实验/问题/关键数字
│  ├─ timeline.json         # 10 个事件 + 7 个转折
│  ├─ papers.json           # 5 RL + 11 AST + 5 竞品 + LMUCS
│  ├─ learning.json         # 5 模块 + 8 周摘要
│  ├─ stages.json           # 9 个阶段材料包（论文/文档/代码/练习/验收/坑）
│  └─ graph.json            # 节点/边
├─ content/
│  ├─ 01_project_overview.md
│  ├─ 02_timeline.md
│  └─ learning/             # M0–M4 + M1 详细笔记
├─ notebooks/               # 5 个可运行复现脚本 + README
└─ papers_local/            # 本地 PDF（不入 git，仅个人学习）
```

## 六个视图

1. **总览**：hero + 关键数字 + P0-4 接受率柱状 + 四条主张 + 问题（severity 着色）。
2. **时间线**：按 现行/历史/已撤回/pilot 筛选；7 个转折。
3. **实验**：E1–E18，按板块/状态筛选，点击看代码/结果/README。
4. **论文**：5 RL + 11 AST + 5 竞品 + LMUCS，按类型/关键词筛选，详情含原文/复现入口。
5. **知识图谱**：主张–实验–论文–问题–模块，点击节点看详情。
6. **学习路径**：9 个阶段材料包（论文/文档/代码命令/概念/练习/验收/坑），勾选完成；5 个模块长文入口。

## 更新流程

1. 改 `data/*.json`（数字以 `docs/01_实验基座` 为准）。
2. 改 `content/*.md`（长文/笔记）。
3. 刷新页面即可；无需构建。
4. 新增论文：在 `papers.json` 加一条，`graph.json` 加节点/边；`M1_paper_notes.md` 加卡片。
5. 新增实验：在 `project.json` 的 `experiments` 加一条，`experiments/E*/README.md` 补详情。

## 数据口径

- 单一数字源：`docs/01_实验基座_20261027.md`。
- 旧数字（Q4 43%/41.5%、3D −26.1%/−18.5%）只作历史，已加横幅/只在时间线出现。
- 付费论文只做章节级摘录；原文 PDF 放 `papers_local/`，不提交。

## 验收

- 六个视图均可切换；搜索返回结果；图谱节点可点；学习进度可保存。
- 复现脚本：`ppo_gae.py`、`mappo_toy.py`、`qmix_toy.py`、`maddpg_toy.py`、`p04_replay.py` 均可直接运行。
- 离线：除本地 8000 端口外无网络请求。
