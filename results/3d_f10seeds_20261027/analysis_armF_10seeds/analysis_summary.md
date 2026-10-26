# 3D protocol analysis

- runs: 20
- methods: baseline, phase_aware

## Summary (mean ± sample std)
- **baseline**: pair 1.613±0.552 m, follow 1.723±0.144 m, AUC-success 0.303, AUC-pair 30.06
- **phase_aware**: pair 1.249±0.281 m, follow 1.562±0.131 m, AUC-success 0.291, AUC-pair 28.75

## Paired tests (Holm-corrected)
- total tests: 2, significant after Holm: 0
- auc_pairwise_error: baseline − phase_aware = +1.307, p_raw=0.8340, p_holm=0.8340
- final_pairwise_error: baseline − phase_aware = +0.364, p_raw=0.1052, p_holm=0.2104

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 120
- Δ 范围: [-1.104, 0.233] m
- Δ 中位数: -0.347 m
- Δ<0 的子集比例: 88.3%

## Late-phase LLM audit
- calls: 370
- calls_with_update: 319
- applied_updates: 426
- early_calls: 60
- early_applied: 48
- mid_calls: 229
- mid_applied: 297
- late_calls: 81
- late_applied: 81
- late_unauthorized_params: {}
