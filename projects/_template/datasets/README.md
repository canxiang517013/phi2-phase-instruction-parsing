# datasets/：本项目的数据

规范见 `docs/platform/03_数据与结果存储规范.md`。

| 内容 | 要求 |
|---|---|
| 数据文件 | `<任务>_<类型>_v<版本>.jsonl` |
| 字段定义 | 同名 `_schema.json` |
| 汇总 | 同名 `_summary.json`：条数、划分、泄漏检查结论 |
| 清单 | `MANIFEST.sha256`，两列、LF、路径相对本目录 |

提交前跑 `python tools/manifest_eol_audit.py --root . --write-attributes` 给新目录补换行规则。

## 数据集清单

| 文件 | 条数 | 说明 |
|---|---|---|
| — | — | — |
