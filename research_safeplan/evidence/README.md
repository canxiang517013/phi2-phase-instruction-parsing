# evidence_ledger.jsonl：证据台账

每行一条证据，JSONL（一行一个 JSON）。这是 claim–evidence 矩阵的唯一数据源。

## 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `evidence_id` | 是 | `EV-<claim>-<nn>`，唯一 |
| `claim_id` | 是 | A/B/C/D 或子 claim |
| `type` | 是 | `experiment` / `paper` / `negative` / `artifact` |
| `source` | 是 | 文件路径、DOI、Zotero key、URL |
| `locator` | 是 | 页码/章节/图号/表号/行号；没有就 `[待核]` |
| `value` | 是 | 数值/结论；论文证据可写短引文 |
| `metric` | 否 | 指标名 |
| `n` | 否 | 样本量 |
| `seed` | 否 | seed/训练 run |
| `status` | 是 | `current` / `retracted` / `pending` |
| `supports` | 是 | `yes` / `no` / `partial` |
| `strength` | 是 | `strong` / `medium` / `weak` |
| `added` | 是 | 日期 |
| `notes` | 否 | 边界/冲突/待核 |

## 规则

- `source` 是文件路径时，必须真实存在；DOI/URL 必须可解析。
- 没有 `locator` 的证据不算证据。
- 旧结论撤回时，不改原行；新增一行 `status: retracted` 或把原行标 `retracted`，并在 `decisions.md` 写 ADR。
- 同一 claim 至少 2 条独立证据才能 `supported`。
- 论文证据只摘关键句；付费论文不复制全文。

## 快速检查

```bash
python scripts/validate_research_artifacts.py
```
