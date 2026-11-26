# <项目名> 科研工作区

> 状态：见项目 README。本目录是这条论文线的证据链，结构规定见 `docs/platform/05_证据链与科研工作区规范.md`。

## 验证

```bash
python scripts/validate_research_artifacts.py --root projects/<项目名>/research --manifest-mode repository
```

干净检出里没有 adapter 与 `.pth`，所以用 `--manifest-mode repository`。验证通过不等于历史运行可复现。

## 流程 S0–S10

| 阶段 | 产出 | 状态 |
|---|---|---|
| S0 研究 brief | `brief/` | 未开始 |
| S1 证据基座 | `experiments/experiments.json`、`evidence/evidence_ledger.jsonl` | 未开始 |
| S2 文献地形 | `papers/candidates.jsonl`、`analysis/claim_paper_matrix.csv` | 未开始 |
| S3 深读取证 | `papers/paper_notes/` | 未开始 |
| S4 Claim 精炼 | `brief/claims.json` 的状态 | 未开始 |
| S5 实验设计 | `experiments/protocol_*.md` | 未开始 |
| S6 执行复现 | `results/`、`experiments/run_*.md` | 未开始 |
| S7 交叉与红队 | `analysis/`、`review/` | 未开始 |
| S8 写作 | `manuscript/` | 未开始 |
| S9 投稿 | `manuscript/submission/` | 未开始 |
| S10 归档 | `archive/` | 未开始 |

## 交接规则

1. 下游只读上游产物；缺字段就标 `blocked`。
2. 每条证据必须有 `claim_id`、`source`、`locator`，同时记录 `nominal_work_date` 与 `created_utc`。
3. claim 的每次状态变更都写 `brief/decisions.md`。
4. 数字只有一个来源，写在 `workspace.json` 的 `numeric_source` 里。
5. 没有源就标 `[待核]`；不伪造 DOI、页码或结果。
6. 不删除、不移动、不提交、不推送、不启动训练，除非人明确授权。
