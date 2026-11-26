# analysis/：交叉分析与审计

| 文件 | 内容 |
|---|---|
| `claim_evidence_matrix.csv` | claim 与证据的对应关系：`claim_id, evidence_id, type, source, locator, supports, strength, notes` |
| `claim_paper_matrix.csv` | claim 与论文的对应关系，`paper_id` 必须能在 `knowledge_base/data/papers.json` 里找到 |
| `audit_<日期>.md` | 实验审计报告（带日期的不可变记录） |

矩阵里的 `source` 用仓库相对路径。没有 DOI 或页码的论文不进入 claim–论文矩阵。
