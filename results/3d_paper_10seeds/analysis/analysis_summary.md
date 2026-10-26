# 3D protocol analysis

- runs: 50
- methods: baseline, phase_aware, random_matched, rule_based, uniform_matched

## Summary (mean ± sample std)
- **baseline**: pair 1.613±0.552 m, follow 1.723±0.144 m, AUC-success 0.303, AUC-pair 30.06
- **phase_aware**: pair 1.366±0.466 m, follow 1.664±0.113 m, AUC-success 0.333, AUC-pair 26.53
- **random_matched**: pair 1.467±0.328 m, follow 1.674±0.162 m, AUC-success 0.282, AUC-pair 28.82
- **rule_based**: pair 1.280±0.350 m, follow 1.642±0.088 m, AUC-success 0.373, AUC-pair 27.47
- **uniform_matched**: pair 1.354±0.234 m, follow 1.636±0.100 m, AUC-success 0.294, AUC-pair 28.71

## Paired tests (Holm-corrected)
- total tests: 80, significant after Holm: 0
- auc_acquisition: baseline − random_matched = -0.025, p_raw=0.5486, p_holm=1.0000
- auc_acquisition: baseline − uniform_matched = -0.046, p_raw=0.0628, p_holm=1.0000
- auc_acquisition: baseline − rule_based = -0.043, p_raw=0.0309, p_holm=1.0000
- auc_acquisition: baseline − phase_aware = -0.048, p_raw=0.0411, p_holm=1.0000
- auc_acquisition: random_matched − uniform_matched = -0.022, p_raw=0.4509, p_holm=1.0000
- auc_acquisition: random_matched − rule_based = -0.018, p_raw=0.6419, p_holm=1.0000
- auc_acquisition: random_matched − phase_aware = -0.023, p_raw=0.2874, p_holm=1.0000
- auc_acquisition: uniform_matched − rule_based = +0.003, p_raw=0.1905, p_holm=1.0000
- auc_acquisition: uniform_matched − phase_aware = -0.002, p_raw=0.4356, p_holm=1.0000
- auc_acquisition: rule_based − phase_aware = -0.005, p_raw=0.2966, p_holm=1.0000
- auc_follow_error: baseline − random_matched = +1.849, p_raw=0.3893, p_holm=1.0000
- auc_follow_error: baseline − uniform_matched = +1.344, p_raw=0.5937, p_holm=1.0000

## 3-seed subset stability (phase − baseline, pairwise error)
- 3-seed 子集数: 120
- Δ 范围: [-0.698, 0.126] m
- Δ 中位数: -0.244 m
- Δ<0 的子集比例: 91.7%

## Late-phase LLM audit
- calls: 292
- calls_with_update: 76
- applied_updates: 107
- early_calls: 60
- early_applied: 27
- mid_calls: 60
- mid_applied: 80
- late_calls: 172
- late_applied: 0
- late_unauthorized_params: {'w_success': 172, 'entropy_coef': 166}
