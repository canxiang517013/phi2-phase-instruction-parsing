# papers/：文献地形与取证笔记

- 元数据主表：`knowledge_base/data/papers.json`，2026-11-26 共 28 条（5 条 RL 基础、11 条 AST 同刊、6 条竞品与外部基线、6 条 SafePlan 相关）。
- 候选文献：`candidates.jsonl`（由 `lit-scout` 写入；未核对 DOI 的标 `unverified`）。目前 37 条，全部是候选。
- 精读笔记：`paper_notes/<paper_id>.md`（由 `paper-reader` 写入，模板见 `projects/safeplan_uav/research/templates/paper_note.md`）。目前只有 `MULTIUAV-PLAT.md` 一篇。
- 原文 PDF：`knowledge_base/papers_local/`（空目录，不入 git）；Zotero key 在 `papers.json`。

**规则**：没有 DOI/页码的条目不能进 claim–paper 矩阵；付费论文只做章节级摘录。
