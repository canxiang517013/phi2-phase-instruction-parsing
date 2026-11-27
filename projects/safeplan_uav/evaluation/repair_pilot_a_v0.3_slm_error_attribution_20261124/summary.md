# SLM 错误归因摘要（2026-11-24）

- 范围：v0.3 heldout 254 条中非 unsafe 失败 47 条（wrong_operator 31 + target_mismatch 16）。
- SLM 行复现核对：与冻结 slm.csv 逐行比较，0 行不一致。
- 根因分布（all / clean / frozen52）：
  - RC-A clarification-missed: 17 / 17 / 0
  - RC-B fallback-misas-clarify: 7 / 7 / 0
  - RC-C repair-op-confusion: 1 / 0 / 1
  - RC-E other-op-confusion: 6 / 3 / 3
  - RC-T2 phase-target-wrong (multi): 3 / 2 / 1
  - RC-T2 phase-target-wrong (shape): 1 / 0 / 1
  - RC-T2 phase-target-wrong (x/y): 4 / 3 / 1
  - RC-T2 phase-target-wrong (z-layer): 8 / 1 / 7

- GRPO 判定（预注册规则）：CONDITIONAL-GO —— ask/fallback 判别类错误占比 >= 0.5：先数据/提示修复，GRPO 在 v0.4 独立 heldout 之后条件启动
- 触发明细与逐条证据见 attribution.csv / summary.json。
