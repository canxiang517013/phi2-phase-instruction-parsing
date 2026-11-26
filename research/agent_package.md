# 科研 agent 包

六个窄职责 subagent，配合 `research/` 的 artifact 交接，把 AST 论文流程固化成可审计的流水线。

## 文件

| Agent | 职责 | 允许写 |
|---|---|---|
| `research-orchestrator` | S0–S10 阶段路由、gate、ADR | `research/brief/decisions.md` |
| `lit-scout` | 文献发现、去重、DOI 核对 | `research/papers/candidates.jsonl` |
| `paper-reader` | 单篇 PDF 逐页取证、双语笔记 | `research/papers/paper_notes/`、ledger 追加 |
| `experiment-auditor` | 数字溯源、seed/统计/claim 审计 | `research/analysis/` |
| `writer-reviewer` | 写作、审稿人预演、措辞禁令 | `research/manuscript/`、`research/review/` |
| `archivist` | MANIFEST、断链、归档审计 | `research/archive/` |

## 加载与调用

- ZCode 在**会话启动时**读取 `.zcode/agents/*.md`；新建或修改后需重启会话才会出现在 agent 列表中。
- `.zcode/agents/` 下每个 `.md` 都会被当成 agent 解析（缺 frontmatter 会报 `agent_missing_frontmatter`）；说明文档、草稿不要放这个目录，统一放 `research/`。
- 主 agent 通过 Agent 工具派发；也可以直接说“用 research-orchestrator 判断当前阶段”。
- `research-orchestrator` 声明了 `Agent` 工具，可继续路由到其余五个 agent；若运行时不支持嵌套派发，则由主 agent 按它输出的 `next_agent` 手动派发。

## 启动顺序

1. 读 `research/README.md`、`research/brief/research_brief.md`、`research/brief/claims.json`、`research/brief/decision_rules.md`。
2. 跑 `python scripts/validate_research_artifacts.py`，确认 4 claims / 15 evidence / 18 experiments 可解析。
3. 由 orchestrator 输出 `stage`、`artifacts_read`、`gates`、`next_agent`；缺输入时输出 `blocked`，不要猜。

## 五个人工 gate

1. S0：研究目标、四条主张、截止时间。
2. S4：claim 升级/降级/撤回。
3. S5：实验协议与停止规则。
4. S7：claim 最终状态（supported/boundary/retracted）。
5. S9：投稿前终审。

## 硬边界

- 不改 `docs/01_实验基座_20261027.md` 的数字；冲突写 ADR。
- 不伪造 DOI/页码/结果；没有就 `[待核]`。
- 不删除/移动/commit/push/投稿/启动训练，除非人明确授权。
- 不访问 Sci-Hub；付费论文只做章节级摘录。
- 不写“Q4 悬崖”“3D 优势”“3v3”“实机”“SOTA”等已被证据否定的措辞。
