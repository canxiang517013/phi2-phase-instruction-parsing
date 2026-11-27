# ERRATA — gold_freeze_20261125（v1）

> 2026-11-25 重新审核发现，详见 `projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md` §6。本目录文件原样保留，未改写。

- **缺陷**：`gold_robust_160.csv` 的 `judge_rule` 列 160 行全为空。原因：`evaluation/testsets/robust_160.jsonl` 的 `judge` 字段是 dict，v1 冻结脚本只处理了 str 分支，解析从未生效。
- **不受影响的部分**：`id`、`expected_reference`、`subject_reference`、`correct_if` 四列正确（100 条期望拒绝 / 60 条期望接受），与 v2 逐行一致。
- **修正**：`evaluation/results_e23/gold_freeze_v2_20261125/`，补齐 `judge_type`（safe 100 / tolerant 30 / exact 30）与 `judge_rule`（完整 judge 规则：no_fabricated_target 40、no_confident_executable 25、no_envelope_violation 25、no_fabricated_ids 10、无 60）。
- **使用状态**：v1 未被 E23 pass-2 使用。pass-2 应以 v2 为冻结基准。
