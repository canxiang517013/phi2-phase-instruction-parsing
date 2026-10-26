# 3D protocol analysis

- runs: 6
- methods: baseline, phase_aware

## Summary (mean ± sample std)
- **baseline**: pair 2.212±0.350 m, follow 1.726±0.127 m, AUC-success 0.347, AUC-pair 34.08
- **phase_aware**: pair 2.816±1.704 m, follow 3.056±1.224 m, AUC-success 0.235, AUC-pair 30.64

## Paired tests (Holm-corrected)
- total tests: 8, significant after Holm: 0
- auc_acquisition: baseline − phase_aware = +0.003, p_raw=1.0000, p_holm=1.0000
- auc_follow_error: baseline − phase_aware = +2.003, p_raw=0.7519, p_holm=1.0000
- auc_pairwise_error: baseline − phase_aware = +3.445, p_raw=0.7519, p_holm=1.0000
- auc_success: baseline − phase_aware = +0.113, p_raw=0.7494, p_holm=1.0000
- final_follow_error: baseline − phase_aware = -1.330, p_raw=0.5017, p_holm=1.0000
- final_pairwise_error: baseline − phase_aware = -0.604, p_raw=1.0000, p_holm=1.0000
- first_success_episode: baseline − phase_aware = -23.000, p_raw=0.7526, p_holm=1.0000
- stable_breakthrough_episode: baseline − phase_aware = -108.000, p_raw=1.0000, p_holm=1.0000

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 1
- Δ 范围: [0.604, 0.604] m
- Δ 中位数: 0.604 m
- Δ<0 的子集比例: 0.0%

## Late-phase LLM audit
- calls: 110
- calls_with_update: 73
- applied_updates: 110
- early_calls: 18
- early_applied: 15
- mid_calls: 67
- mid_applied: 91
- late_calls: 25
- late_applied: 4
- late_unauthorized_params: {}
