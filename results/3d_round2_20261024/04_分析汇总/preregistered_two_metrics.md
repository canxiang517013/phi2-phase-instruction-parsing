# 预注册两指标检验（Arm E 10 seeds vs results_3d_paper baseline 10 seeds）

- 配对种子：7, 21, 456, 555, 618, 789, 999, 2024, 8888, 31415（n=10）
- 检验：配对符号翻转置换检验（20000 次），Holm 校正仅作用于两个预注册指标
- 方向定义：Δ = phase − baseline，负值表示 phase 更好

| 指标 | Baseline | Phase | Δ | p_raw | p_holm (2) |
|---|---|---|---|---|---|
| final_pairwise_error | 1.613 ± 0.552 | 2.416 ± 1.013 | +0.803 ± 0.798 | 0.0022 | **0.0044** |
| auc_pairwise_error | 30.057 ± 24.751 | 29.180 ± 22.008 | -0.877 ± 5.588 | 0.7519 | 0.7519 |

判定规则：p_holm < 0.05 且 Δ < 0 → 优势成立。

**结果**：final_pairwise_error 显著但方向为正（phase 更差）→ 不满足"优势成立"条件；
auc_pairwise_error 不显著。按预注册规则判为负结果，不再加种子。
