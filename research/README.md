# research/：科研 agent 工作区

这套目录把“科研流程”固化成 agent 可读写的 artifact。agent 不靠聊天记忆，靠这里的文件交接。

> 2026-11-20：SafePlan-UAV 已迁至独立工作区 `research_safeplan/`；本目录保留 AST 旧线 A–D，不再包含 E1/E2/F/G1/G2/H。SafePlan 专属的 audit、outline、paper note、candidates 与 EV-MUP 证据已迁出。
>
> 2026-11-27：SafePlan-UAV 工作区随平台重构再迁至 `projects/safeplan_uav/research/`，上条的 `research_safeplan/` 已不存在（记录见 `projects/safeplan_uav/research/brief/decisions.md` 的 SP-ADR-0010）。AST 线本目录暂不移动。

## 快速开始

```bash
# 1. 校验 artifact 是否完整（2026-11-19 起支持 --root 跨工作区）
python scripts/validate_research_artifacts.py --root research
python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research

# 2. 让总编排决定下一步
#    在 ZCode 中调用 research-orchestrator，并说：
#    “读 research/README.md，按 S0–S10 判断当前阶段，给出下一步和缺失 artifact。”
```

> agent 定义在 `.zcode/agents/`，ZCode 只在会话启动时加载；新建或修改后需重启会话。调用方式与边界见 `research/agent_package.md`。

## Agent 包

| Agent | 职责 | 文件 |
|---|---|---|
| `research-orchestrator` | 阶段路由、gate、决策日志 | `.zcode/agents/research-orchestrator.md` |
| `lit-scout` | 文献发现/去重/DOI 核对 | `.zcode/agents/lit-scout.md` |
| `paper-reader` | 单篇 PDF 逐页取证/双语 | `.zcode/agents/paper-reader.md` |
| `experiment-auditor` | 数字/seed/统计/claim 审计 | `.zcode/agents/experiment-auditor.md` |
| `writer-reviewer` | 写作 + 审稿人预演 | `.zcode/agents/writer-reviewer.md` |
| `archivist` | 归档/MANIFEST/断链 | `.zcode/agents/archivist.md` |

## 流程 S0–S10

| 阶段 | 产出 | 负责人 | Gate |
|---|---|---|---|
| S0 研究 brief | `brief/research_brief.md`、`brief/claims.json`、`brief/decision_rules.md` | orchestrator | 人确认目标/主张/截止 |
| S1 证据基座 | `experiments/experiments.json`、`evidence/evidence_ledger.jsonl` | experiment-auditor | 每个数字有源 |
| S2 文献地形 | `papers/candidates.jsonl`、`analysis/claim_paper_matrix.csv` | lit-scout | DOI 可解析 |
| S3 深读取证 | `papers/paper_notes/*.md`、ledger 新行 | paper-reader | 每条有页码/DOI |
| S4 Claim 精炼 | `brief/claims.json`（falsifier/status） | orchestrator | 人确认 claim 变更 |
| S5 实验设计 | `experiments/protocol_<id>.md` | experiment-auditor | 协议/停止规则确认 |
| S6 执行复现 | `results/`、`experiments/run_<id>.md`、MANIFEST | 人 + repro/auditor | 可重跑 |
| S7 交叉/红队 | `analysis/claim_evidence_matrix.csv`、`review/red_team_*.md` | experiment-auditor + writer-reviewer | 人确认 claim 状态 |
| S8 写作 | `manuscript/`、`review/` | writer-reviewer | 数字对 01 |
| S9 投稿 | `manuscript/submission/` | 人 | 人最终提交 |
| S10 归档 | `archive/`、`research/README` 更新 | archivist | 人确认删除/移动 |

## 交接规则

1. 下游只读上游 artifact；缺字段就 `blocked`。
2. 每条 evidence 必须有 `claim_id`、`source`、`locator`。
3. Claim 状态机：`proposed → supported → boundary → retracted → archived`；每次变更写 `brief/decisions.md`。
4. 数字唯一源：`docs/01_实验基座_20261027.md`；不改它，只引用。
5. 不能伪造 DOI/页码/实验结果；没有就 `[待核]`。
6. 不删除/移动/commit/投稿/训练，除非人明确授权。

## 目录

```text
research/
├─ brief/        research_brief.md, claims.json, decision_rules.md, decisions.md
├─ evidence/     evidence_ledger.jsonl, README.md
├─ papers/       candidates.jsonl, paper_notes/
├─ experiments/  experiments.json, protocol_*.md, run_*.md
├─ analysis/     claim_paper_matrix.csv, claim_evidence_matrix.csv, audit_*.md
├─ manuscript/   outline.md, sections/
├─ review/       red_team_*.md, simulated_reviews.md
└─ archive/      audit_*.md, snapshots/
```
