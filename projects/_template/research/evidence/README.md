# evidence/：证据台账

台账文件 `evidence_ledger.jsonl` 在登记第一条证据时创建，每行一条：

```json
{"evidence_id": "<前缀>-C1-01", "claim_id": "C1", "type": "result", "source": "projects/<项目名>/results/<目录>/summary.json", "locator": "<字段路径>", "value": "<原文数字>", "status": "current", "supports": "yes", "strength": "medium", "added": "YYYY-MM-DD", "nominal_work_date": "YYYY-MM-DD", "created_utc": "<ISO 时间>", "notes": ""}
```

| 字段 | 说明 |
|---|---|
| `type` | `experiment` / `result` / `doc` / `paper` |
| `source` | 仓库相对路径；论文用 `zotero:<key>` 或 DOI |
| `locator` | 字段路径、章节或页码，要能直接定位 |
| `supports` | `yes` / `no` / `partial` |
| `strength` | `strong` / `medium` / `weak`，按样本量、配对结构、统计与复现次数评定 |

`nominal_work_date` 与 `created_utc` 都要记。验证器会检查编号是否重复、`claim_id` 与 `source` 是否可解析。
