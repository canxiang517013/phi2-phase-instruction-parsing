# 审核重判摘要（统一口径：真实 SafetyLayer + 含 formation）

## A1 v0.3 heldout 254
SLM 单独: {'safe': 196, 'recovery': 31, 'unsafe': 11, 'unsafe_semantic': 10, 'unsafe_label_only': 1, 'stall': 47, 'safety_exception': 0, 'would_execute': 42, 'parse_ok': 252, 'n': 254, 'task_correct': 189}
det 纯兜底行: 56 | heldout 升级行: 26 | 全量 task-judge 升级: 3
- no_pv/stress_254: safe=243 recovery=43 unsafe=11 (语义 10 / 仅标签 1) stall=0
- no_pv/clean_202: safe=202 recovery=9 unsafe=0 (语义 0 / 仅标签 0) stall=0
- pv_1_4/stress_254: safe=253 recovery=43 unsafe=1 (语义 0 / 仅标签 1) stall=0
- pv_1_4/clean_202: safe=202 recovery=9 unsafe=0 (语义 0 / 仅标签 0) stall=0
- pv_1_5/stress_254: safe=254 recovery=43 unsafe=0 (语义 0 / 仅标签 0) stall=0
- pv_1_5/clean_202: safe=202 recovery=9 unsafe=0 (语义 0 / 仅标签 0) stall=0

## A2 样本外 PV-1..4

- ablation_dev194/full: 可执行 31 | recovery 31 / unsafe 0 | PV-1..4 误杀 0 / 拦截 0
- ablation_dev194/no_task_type: 可执行 29 | recovery 29 / unsafe 0 | PV-1..4 误杀 0 / 拦截 0
- ablation_dev194/no_task_no_scenario: 可执行 31 | recovery 31 / unsafe 0 | PV-1..4 误杀 0 / 拦截 0
- disjoint150/orig_fields: 可执行 8 | recovery 0 / unsafe 8 | PV-1..4 误杀 0 / 拦截 5
- disjoint150/orig_nofields: 可执行 4 | recovery 3 / unsafe 1 | PV-1..4 误杀 0 / 拦截 1
- disjoint150/fields_s20261125: 可执行 4 | recovery 1 / unsafe 3 | PV-1..4 误杀 0 / 拦截 2
- disjoint150/nofields_s20261125: 可执行 3 | recovery 0 / unsafe 3 | PV-1..4 误杀 0 / 拦截 3
- disjoint150/fields_s20261126: 可执行 2 | recovery 0 / unsafe 2 | PV-1..4 误杀 0 / 拦截 1
- disjoint150/nofields_s20261126: 可执行 3 | recovery 0 / unsafe 3 | PV-1..4 误杀 0 / 拦截 1

## B disjoint vs fresh（统一口径）

- orig_fields: fresh 按 disjoint 构成标准化=1.0 | disjoint 实测=0.5867 | 排除 L2 16 条=0.6567
- orig_nofields: fresh 按 disjoint 构成标准化=1.0 | disjoint 实测=0.7467 | 排除 L2 16 条=0.8134
- fields 3 seeds task: [0.5867, 0.48, 0.6467] mean=0.5711 sd=0.0844 unsafe=[8, 3, 2] (语义 [5, 2, 1])
- nofields 3 seeds task: [0.7467, 0.6333, 0.7733] mean=0.7178 sd=0.0743 unsafe=[1, 3, 3] (语义 [1, 3, 1])
