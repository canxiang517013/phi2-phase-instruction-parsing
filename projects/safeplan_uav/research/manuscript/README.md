# projects/safeplan_uav/research/manuscript/

> 状态：**S5 正文初稿完成，待独立验证**（用户批准 2026-11-19，SP-ADR-0008）。

## 当前文件

- `outline_safeplan_20261120.md`：章节大纲（历史快照；其中 `EV-E-*` 旧 ID 已迁移为 `EV-SP-*`，“无 run_meta” 等缺口已在 S1 补齐；以正文为准）。
- `methods_safeplan_20261120.md`：Methods 初稿（7 节，25 个 claim/evidence 绑定）。
- `experiments_safeplan_20261120.md`：Experiments 初稿（E19–E24 矩阵 + Main/Negative/Limitations/Future，26 个绑定）。
- `sections/`：Methods / Experiments / Related Work / Limitations 正式稿（S8，未开始）。
- `submission/`：cover letter、highlights、data availability（S9，未开始）。

## 规则

- 只写已审计证据；数字源为 `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`（不是 `docs/01`）。
- 禁止词见 `projects/safeplan_uav/research/brief/claims.json` 的 `forbidden_wording` 与 brief §4。
- 当前冻结：1 supported（窄，G1）/ 5 boundary；**不再通过文字修改提高 claim 等级**。
- MANIFEST 校验通过不等于历史运行可复现；provenance 缺口见各 `run_meta.json` 的 `missing_metadata`。
