# experiments/：实验台账与协议

| 文件 | 内容 |
|---|---|
| `experiments.json` | 实验台账：id、标题、状态、关联 claim、代码、证据路径、`run_meta`、seed、样本量、结果、日期 |
| `protocol_<id>.md` | 实验协议（S5），模板见 `research/templates/experiment_protocol.md` |
| `run_<id>.md` | 运行记录（S6） |

台账里的 `evidence_path` 与 `run_meta` 是仓库相对路径，验证器会检查它们是否存在，并校验证据目录的 MANIFEST。实验做完了要记得登记：SafePlan 的台账停在 E24、AST 的台账停在 E18，之后做的实验都没入账。
