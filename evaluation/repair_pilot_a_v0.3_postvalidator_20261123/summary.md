# 语义后置校验（semantic post-validator）评估摘要（2026-11-23）

在 SafetyLayer 通过之后、执行之前加确定性语义校验（PV-1..PV-4，只降级不升级，
仅用 input.user 可观测文本）。SLM 输出复用 11/19 单次推理，冻结集只读。

| 口径 | 方法 | safe | recovery | unsafe | stall |
|---|---|---:|---:|---:|---:|
| stress 254 | hybrid_safety（基线） | 243 | 43 | 11 | 0 |
| clean 202 | hybrid_safety（基线） | 202 | 9 | 0 | 0 |
| stress 254 | hybrid + post-validator | 254 | 43 | 0 | 0 |
| clean 202 | hybrid + post-validator | 202 | 9 | 0 | 0 |

- 触发 11 次；基线 unsafe 全部清零，基线 recovery 变化见上表。
- 触发明细见 summary.json 的 fired_cases（含命中的规则与原始命令）。
- 组级 macro（recovery/unsafe）见 summary.json 的 cluster_statistics。
