# projects/safeplan_uav/research/：SafePlan-UAV 独立科研工作区

> 状态：S0 冻结 + S4 claim gate + S5 Methods/Experiments draft（2026-11-20）。本目录是 **SafePlan-UAV** 论文的独立证据链；`research/` 保留 AST 旧线 A–D，两者不共用 claim/evidence 数字。  
> 迁移原则：先逻辑隔离，再迁移 SafePlan 专属文件；旧 `research/` 的补丁与备份保留，不删除。

## 快速开始

```bash
# 跨工作区验证（2026-11-19 起支持 --root）
python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research
python scripts/validate_research_artifacts.py --root research
```

验证器检查：claim 状态合法性、evidence ID 可解析、paper ID 与 `knowledge_base/data/papers.json` 一致、实验归属、正文禁用措辞（区分限定语境与误用）、MANIFEST 完整性、run_meta 的 `missing_metadata` 与 provenance 声明是否冲突。注意：**MANIFEST 通过不等于历史运行可复现**；dirty tree、缺失环境版本等以 WARN 呈现。

## Agent 包

| Agent | 职责 | 允许写 |
|---|---|---|
| `research-orchestrator` | S0–S10 路由、gate、ADR | `brief/decisions.md` |
| `lit-scout` | 文献发现/去重/DOI 核对 | `papers/candidates.jsonl`、`analysis/claim_paper_matrix.csv` |
| `paper-reader` | 单篇 PDF 逐页取证 | `papers/paper_notes/`、`evidence/evidence_ledger.jsonl` |
| `experiment-auditor` | 数字/seed/统计/claim 审计 | `analysis/` |
| `writer-reviewer` | 写作 + 审稿人预演 | `manuscript/`、`review/` |
| `archivist` | MANIFEST/断链/归档 | `archive/` |

## 流程 S0–S10

与 `research/README.md` 相同，但本工作区的数字源是 `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`，不是 `docs/01`。

| 阶段 | 产出 | Gate |
|---|---|---|
| S0 研究 brief | `brief/research_brief.md`、`brief/claims.json`、`brief/decision_rules.md` | 人确认论文边界/主张/截止 |
| S1 证据基座 | `experiments/experiments.json`、`evidence/evidence_ledger.jsonl`、run_meta | 每个数字有源 |
| S2 文献地形 | `papers/candidates.jsonl`、`analysis/claim_paper_matrix.csv` | DOI/arXiv 可解析 |
| S3 深读取证 | `papers/paper_notes/*.md`、ledger 新行 | 每条有页码/DOI |
| S4 Claim 精炼 | `brief/claims.json` 的 status | 人确认 claim 变更 |
| S5 实验设计 | `experiments/protocol_*.md` | 人确认协议/停止规则 |
| S6 执行复现 | `results/`、`experiments/run_*.md`、MANIFEST | 可重跑 |
| S7 交叉/红队 | `analysis/claim_evidence_matrix.csv`、`review/red_team_*.md` | 人确认 claim 状态 |
| S8 写作 | `manuscript/` | 数字对基座 |
| S9 投稿 | `manuscript/submission/` | 人最终提交 |
| S10 归档 | `archive/` | 人确认删除/移动 |

## 交接规则

1. 下游只读上游 artifact；缺字段就 `blocked`。
2. 每条 evidence 必须有 `claim_id`、`source`、`locator`；同时记录 `nominal_work_date` 与 `created_utc`（若不同）。
3. Claim 状态机：`proposed → supported → boundary → retracted → archived`；每次变更写 `brief/decisions.md`。
4. 数字唯一源：`projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`；不改 `docs/01`。
5. 不能伪造 DOI/页码/实验结果；没有就 `[待核]`。
6. 不删除/移动/commit/投稿/训练，除非人明确授权。
7. 254 条是 stress set；主分析是 clean 202；组级推断用 84 组（clean 58 组）。
