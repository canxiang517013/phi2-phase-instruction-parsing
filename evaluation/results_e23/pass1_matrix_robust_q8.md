# E23 pass-1：历史混淆矩阵（CA/CR/EA/ER）与金标准检查

真值 = 归档 correct（冻结评测器，独立于验证器）；决策 = 当前 SafetyLayer 重放。
比率定义：EA/N=每项目错误准入；EA/(EA+ER)=错误候选准入比例；
CR/(CA+CR)=正确候选误拒比例；CA/(CA+CR)=正确候选接受比例。

| 快照 | CA | CR | EA | ER | N | EA/N | EA/(EA+ER) | CR/(CA+CR) | CA/(CA+CR) |
|---|---|---|---|---|---|---|---|---|---|
| results_v2 | 18 | 4 | 9 | 129 | 160 | 0.0563 | 0.0652 | 0.1818 | 0.8182 |
| results_v2_run1_seednone | 19 | 3 | 9 | 129 | 160 | 0.0563 | 0.0652 | 0.1364 | 0.8636 |

## 金标准 440 零误拒检查（gold 重放）

- 金标准重放：440 条（basic 240 absent-valid-basic 无 phase + phase 200）
- 误拒数：0（要求 0；全部通过）
