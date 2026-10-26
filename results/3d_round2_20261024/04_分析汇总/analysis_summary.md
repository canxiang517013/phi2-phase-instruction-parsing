# 3D protocol analysis

- runs: 20
- methods: baseline, phase_aware

## Summary (mean ± sample std)
- **baseline**: pair 1.613±0.552 m, follow 1.723±0.144 m, AUC-success 0.303, AUC-pair 30.06
- **phase_aware**: pair 2.416±1.013 m, follow 2.554±0.993 m, AUC-success 0.267, AUC-pair 29.18

## Paired tests (Holm-corrected)
- total tests: 8, significant after Holm: 1
- auc_acquisition: baseline − phase_aware = -0.039, p_raw=0.2668, p_holm=1.0000
- auc_follow_error: baseline − phase_aware = +1.042, p_raw=0.4101, p_holm=1.0000
- auc_pairwise_error: baseline − phase_aware = +0.877, p_raw=0.7560, p_holm=1.0000
- auc_success: baseline − phase_aware = +0.036, p_raw=0.5447, p_holm=1.0000
- final_follow_error: baseline − phase_aware = -0.831, p_raw=0.0274, p_holm=0.1918
- final_pairwise_error: baseline − phase_aware = -0.803, p_raw=0.0022, p_holm=0.0176
- first_success_episode: baseline − phase_aware = -4.600, p_raw=0.8467, p_holm=1.0000
- stable_breakthrough_episode: baseline − phase_aware = -35.700, p_raw=0.7043, p_holm=1.0000

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 120
- Δ 范围: [0.131, 1.812] m
- Δ 中位数: 0.794 m
- Δ<0 的子集比例: 0.0%

## Late-phase LLM audit
- calls: 356
- calls_with_update: 302
- applied_updates: 410
- early_calls: 60
- early_applied: 48
- mid_calls: 214
- mid_applied: 280
- late_calls: 82
- late_applied: 82
- late_unauthorized_params: {}
