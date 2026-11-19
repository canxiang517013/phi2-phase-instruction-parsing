# research/papers/

- 元数据主表：`knowledge_base/data/papers.json`（5 RL + 11 AST + 5 竞品 + LMUCS）。
- 新候选：`candidates.jsonl`（由 `lit-scout` 写入；未核对 DOI 的标 `unverified`）。
- 精读笔记：`paper_notes/<paper_id>.md`（由 `paper-reader` 写入，模板见 `research/templates/paper_note.md`）。
- 原文 PDF：`knowledge_base/papers_local/`（不入 git）；Zotero key 在 `papers.json`。

**规则**：没有 DOI/页码的条目不能进 claim–paper 矩阵；付费论文只做章节级摘录。
