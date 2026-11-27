# evidence_ledger.jsonl：证据台账

每行一条证据，JSONL（一行一个 JSON）。这是 claim–evidence 矩阵的唯一数据源。

## 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `evidence_id` | 是 | `EV-SP-<claim>-<nn>`（论文证据用 `EV-<简称>-<nn>`），唯一 |
| `claim_id` | 是 | `E1` / `E2` / `F` / `G1` / `G2` / `H` |
| `type` | 是 | `experiment` / `result` / `doc` / `paper`（与验证器的取值一致） |
| `source` | 是 | 文件路径、DOI、`zotero:<key>`、URL |
| `locator` | 是 | 字段路径/页码/章节/图号/表号；没有就 `[待核]` |
| `value` | 是 | 数值/结论；论文证据可写短引文 |
| `metric` | 否 | 指标名 |
| `n` | 否 | 样本量 |
| `seed` | 否 | seed/训练 run |
| `status` | 是 | `current` / `retracted` / `pending` |
| `supports` | 是 | `yes` / `no` / `partial` |
| `strength` | 是 | `strong` / `medium` / `weak` |
| `added` | 是 | 日期 |
| `nominal_work_date`、`created_utc` | 是 | 两者同时记录，见 SP-ADR-0002 |
| `notes` | 否 | 边界/冲突/待核 |

## 规则

- `source` 是文件路径时，必须真实存在；DOI/URL 必须可解析。
- 没有 `locator` 的证据不算证据。
- 旧结论撤回时，不改原行；新增一行 `status: retracted` 或把原行标 `retracted`，并在 `decisions.md` 写 ADR。
- 同一 claim 至少 2 条独立证据才能 `supported`。
- 论文证据只摘关键句；付费论文不复制全文。

## 快速检查

```bash
python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research --manifest-mode repository
```

必须带 `--root`：验证器的默认根是 AST 线的 `research`，不带参数校验的是另一条线。干净检出里没有 adapter 与 `.pth`，所以用 `--manifest-mode repository`。
