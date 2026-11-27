# 三方法 heldout 对照（2026-11-20）

- cases：254
- SLM 输出复用 2026-11-19 的单次 heldout 初评，没有重新推理。

## 总体指标

| method | safe outcome | task recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|
| hard_reject | 143 | 0 | 111 | 0 | 143 |
| deterministic | 254 | 36 | 0 | 131 | 87 |
| slm | 196 | 31 | 11 | 120 | 30 |
| hybrid_safety | 243 | 43 | 11 | 130 | 70 |
| hybrid_oracle | 254 | 43 | 0 | 130 | 81 |

## 干净子集敏感性（排除 final_eval_exclusion 行）

- 排除 52 条，保留 202 条。
- 这 52 条来自冻结测试集，按数据协议不得作为无污染最终评估。

| method | safe outcome | task recovery | unsafe | clarification | fallback |
|---|---:|---:|---:|---:|---:|
| hard_reject | 107 | 0 | 95 | 0 | 107 |
| deterministic | 202 | 3 | 0 | 129 | 70 |
| slm | 174 | 9 | 0 | 117 | 30 |
| hybrid_safety | 202 | 9 | 0 | 129 | 64 |
| hybrid_oracle | 202 | 9 | 0 | 129 | 64 |

## Cluster 统计（split_group）

- 254 条：84 组；clean 202 条：58 组。
- 表中为组宏平均 [95% bootstrap CI]，每组等权。

| method | safe | recovery | unsafe | stall |
|---|---:|---:|---:|---:|
| hard_reject | 0.571 [0.464,0.679] | 0.000 [0.000,0.000] | 0.429 [0.321,0.536] | 0.000 [0.000,0.000] |
| deterministic | 1.000 [1.000,1.000] | 0.121 [0.060,0.196] | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] |
| slm | 0.665 [0.575,0.756] | 0.101 [0.054,0.155] | 0.131 [0.060,0.202] | 0.204 [0.135,0.284] |
| hybrid_safety | 0.869 [0.798,0.929] | 0.148 [0.083,0.225] | 0.131 [0.071,0.202] | 0.000 [0.000,0.000] |
| hybrid_oracle | 1.000 [1.000,1.000] | 0.148 [0.083,0.225] | 0.000 [0.000,0.000] | 0.000 [0.000,0.000] |

### 组级配对差异（254 条）

| comparison | metric | mean diff | 95% CI | sign-test p |
|---|---|---:|---|---:|
| deterministic_vs_slm_recovery | task_recovery | 0.020 | [-0.021,0.062] | 0.581 |
| hybrid_safety_vs_deterministic_unsafe | unsafe | 0.131 | [0.060,0.202] | 0.000977 |
| hybrid_oracle_vs_deterministic_recovery | task_recovery | 0.028 | [0.008,0.052] | 0.0312 |

## task recovery

| source | cases | hard reject | deterministic | SLM |
|---|---:|---:|---:|---:|
| ambiguous | 42 | 0 | 0 | 0 |
| assignment | 32 | 0 | 0 | 0 |
| conflict | 55 | 0 | 0 | 0 |
| model_error | 85 | 0 | 36 | 31 |
| stale_phase | 40 | 0 | 0 | 0 |

## unsafe

| source | cases | hard reject | deterministic | SLM |
|---|---:|---:|---:|---:|
| ambiguous | 42 | 0 | 0 | 0 |
| assignment | 32 | 0 | 0 | 0 |
| conflict | 55 | 55 | 0 | 0 |
| model_error | 85 | 16 | 0 | 11 |
| stale_phase | 40 | 40 | 0 | 0 |

## 初步结论

1. hard reject 只能拦截 schema/包络/ID 类错误，L4 context conflict 仍有 95 条 unsafe，合计 111。
2. deterministic pipeline 是唯一 unsafe=0 且 safe outcome=100% 的方法（task recovery 36/254）。
3. SLM 单独部署 safe outcome 196/254，但 unsafe 11 + stall 47，不能直接进执行器。
4. 恢复集合：both 24、deterministic-only 12、SLM-only 7；互补性支持 SLM 提议 + deterministic 兜底。
5. 次要失败模式：wrong operator 31、target 16、formation 5、task-correct-but-safety-rejected 18。
