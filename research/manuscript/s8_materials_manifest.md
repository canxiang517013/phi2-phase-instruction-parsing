# S8 逐段合并材料清单（2026-11-20）

> 供 writer-reviewer 做逐段合并与最终数字审计。所有文件为仓库当前版本（非 11-19 快照）。

| 文件 | 当前 SHA256-16 | 用途 |
|---|---|---|
| `research/manuscript/Phase_Conditioned_UAV_Command_Parsing_AST.docx` | ed775a5a3fcc8955 | v1 快照（**保持不动**，合并基准） |
| `docs/01_实验基座_20261027.md` | 6bb82eaecd478847 | 数字唯一源，新增 E20 行 + §10（E20 正式结果与适用边界） |
| `research/brief/claims.json` | f2eeaa6fe3dce8f1 | claim A 已更新为 **boundary**（S4-CLAIM-A 签核，ADR-0006） |
| `evaluation/results_e20/e20_stats.md` | a06a2a1134e5284e | E20 正式统计（六计数、配对 M10 CI、parity 报告） |
| `research/brief/decisions.md` | c83d7dc20cbb4012 | ADR-0006 全文 + ADR-0007/0008 补充 |
| `evaluation/results_e20/audit_package_20261120/` | （目录，23 文件，README 含逐文件 SHA256） | E20 完整审计链 |
| `evaluation/results_e20/e20_parity_dossier.md` | — | E20-PD-01 偏离登记 |

## 修订稿位置

`research/manuscript/sections/`（README 含文件索引与合并映射；6 章节草稿 + 纪律 4 条）。

## 数字对账基准摘要

- 归档干预：0/80、10/80、44/80（Q6）；0/80、7/80、46/80（Q8）
- E20 confirmatory：48 对；a=30/b=2/c=7/d=9；C 32/48=66.7%、B′ 37/48=77.1%；
  Δ=−10.42pp；Newcombe M10 CI (−22.82,+2.23)；McNemar p=0.1797；Holm 0.3594；排除 32（PD-01）
- 量化：−0.17±1.89pp（3 seeds）；验证器重放：25→13/160（10-28 版）；SITL：0/60
