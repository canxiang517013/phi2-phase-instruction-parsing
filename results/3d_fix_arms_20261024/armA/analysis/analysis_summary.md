# 3D protocol analysis

- runs: 6
- methods: baseline, phase_aware

## Summary (mean ± sample std)
- **baseline**: pair 2.212±0.350 m, follow 1.726±0.127 m, AUC-success 0.347, AUC-pair 34.08
- **phase_aware**: pair 1.388±0.252 m, follow 1.715±0.095 m, AUC-success 0.384, AUC-pair 29.06

## Paired tests (Holm-corrected)
- total tests: 8, significant after Holm: 0
- auc_acquisition: baseline − phase_aware = -0.010, p_raw=0.2458, p_holm=1.0000
- auc_follow_error: baseline − phase_aware = +3.930, p_raw=1.0000, p_holm=1.0000
- auc_pairwise_error: baseline − phase_aware = +5.017, p_raw=1.0000, p_holm=1.0000
- auc_success: baseline − phase_aware = -0.037, p_raw=0.7476, p_holm=1.0000
- final_follow_error: baseline − phase_aware = +0.011, p_raw=0.7481, p_holm=1.0000
- final_pairwise_error: baseline − phase_aware = +0.824, p_raw=0.2493, p_holm=1.0000
- first_success_episode: baseline − phase_aware = +39.667, p_raw=0.7526, p_holm=1.0000
- stable_breakthrough_episode: baseline − phase_aware = -47.000, p_raw=0.7427, p_holm=1.0000

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 1
- Δ 范围: [-0.824, -0.824] m
- Δ 中位数: -0.824 m
- Δ<0 的子集比例: 100.0%

## Late-phase LLM audit
- calls: 87
- calls_with_update: 26
- applied_updates: 39
- early_calls: 18
- early_applied: 14
- mid_calls: 18
- mid_applied: 23
- late_calls: 51
- late_applied: 2
- late_unauthorized_params: {}
