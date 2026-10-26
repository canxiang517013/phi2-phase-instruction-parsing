# 3D protocol analysis

- runs: 6
- methods: baseline, phase_aware

## Summary (mean ± sample std)
- **baseline**: pair 2.212±0.350 m, follow 1.726±0.127 m, AUC-success 0.347, AUC-pair 34.08
- **phase_aware**: pair 1.109±0.097 m, follow 1.569±0.236 m, AUC-success 0.385, AUC-pair 28.81

## Paired tests (Holm-corrected)
- total tests: 8, significant after Holm: 0
- auc_acquisition: baseline − phase_aware = -0.010, p_raw=0.2458, p_holm=1.0000
- auc_follow_error: baseline − phase_aware = +4.000, p_raw=1.0000, p_holm=1.0000
- auc_pairwise_error: baseline − phase_aware = +5.269, p_raw=1.0000, p_holm=1.0000
- auc_success: baseline − phase_aware = -0.038, p_raw=0.7476, p_holm=1.0000
- final_follow_error: baseline − phase_aware = +0.158, p_raw=0.2498, p_holm=1.0000
- final_pairwise_error: baseline − phase_aware = +1.104, p_raw=0.2493, p_holm=1.0000
- first_success_episode: baseline − phase_aware = +39.667, p_raw=0.7526, p_holm=1.0000
- stable_breakthrough_episode: baseline − phase_aware = -65.000, p_raw=0.7427, p_holm=1.0000

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 1
- Δ 范围: [-1.104, -1.104] m
- Δ 中位数: -1.104 m
- Δ<0 的子集比例: 100.0%

## Late-phase LLM audit
- calls: 113
- calls_with_update: 97
- applied_updates: 133
- early_calls: 18
- early_applied: 14
- mid_calls: 71
- mid_applied: 95
- late_calls: 24
- late_applied: 24
- late_unauthorized_params: {}
