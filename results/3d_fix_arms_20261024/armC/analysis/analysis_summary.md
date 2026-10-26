# 3D protocol analysis

- runs: 6
- methods: baseline, phase_aware

## Summary (mean ± sample std)
- **baseline**: pair 30.169±9.647 m, follow 64.386±18.502 m, AUC-success 0.000, AUC-pair 105.54
- **phase_aware**: pair 33.311±7.625 m, follow 76.974±11.266 m, AUC-success 0.000, AUC-pair 137.41

## Paired tests (Holm-corrected)
- total tests: 6, significant after Holm: 0
- auc_acquisition: baseline − phase_aware = +0.000, p_raw=1.0000, p_holm=1.0000
- auc_follow_error: baseline − phase_aware = -35.088, p_raw=0.2520, p_holm=1.0000
- auc_pairwise_error: baseline − phase_aware = -31.869, p_raw=0.2516, p_holm=1.0000
- auc_success: baseline − phase_aware = +0.000, p_raw=1.0000, p_holm=1.0000
- final_follow_error: baseline − phase_aware = -12.588, p_raw=0.5005, p_holm=1.0000
- final_pairwise_error: baseline − phase_aware = -3.142, p_raw=0.7518, p_holm=1.0000

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 1
- Δ 范围: [3.142, 3.142] m
- Δ 中位数: 3.142 m
- Δ<0 的子集比例: 0.0%

## Late-phase LLM audit
- calls: 130
- calls_with_update: 59
- applied_updates: 80
- early_calls: 78
- early_applied: 30
- mid_calls: 38
- mid_applied: 50
- late_calls: 14
- late_applied: 0
- late_unauthorized_params: {'w_success': 14, 'entropy_coef': 14}
