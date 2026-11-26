# E22a 失败链路状态机归因（正式，只读日志分析）

- 协议：protocol_E22_sitl_failure_chain.md v3.1；判分 = phase_200/basic_240 冻结 judge 复刻
  （ASSEMBLE/HOLD ±1/1/1；RECON/OBSTACLE ±5/5/1；RECONFIGURE ±2/2/1 + formation_required；basic 全等 1e-3）；S2 判分先于读判决
- 终态口径见协议；IA 明细含是否实际下发；CE-ud 逐条注明证据缺口

## 终态分布

| 配置 | M | G | IR | IA | CR | CD | CE-nc | CE-ud | CS | U | 已记录 |
|---|---|---|---|---|---|---|---|---|---|---|
| Phi-2 v5 Q5_K_M | 0 | 0 | 59 | 4 | 0 | 0 | 0 | 57 | 0 | 0 | 120 |
| Phi-2 v5ctrl Q4_K_M | 4 | 0 | 54 | 1 | 0 | 0 | 0 | 61 | 0 | 0 | 120 |
| Qwen2.5-0.5B Q8_0 | 1 | 8 | 66 | 6 | 22 | 0 | 0 | 17 | 0 | 0 | 120 |

## G2 口径：target-following failure（金标准复核，目标分量超差）

| 层 | 分母（已记录位） | 计数 | 比例 |
|---|---|---|---|
| Phi-2 Q5 | 120 | 59 | 49.2% |
| Phi-2 Q4 | 120 | 55 | 45.8% |
| 合并 Phi-2 | 240 | 114 | 47.5% |
| Qwen 对照 | 120 | 70 | 58.3% |

## 高频 reason code（多标签）

- Phi-2 v5 Q5_K_M: phase-target-mismatch×23, unverified-number[x]:-15×22, target-invalid×6, unverified-number[z]:8×1, envelope-violation×1, unverified-number[x]:-5×1, unverified-number[x]:-8×1, unverified-number[x]:-3×1
- Phi-2 v5ctrl Q4_K_M: phase-target-mismatch×17, target-invalid×16, unverified-number[x]:15×13, unverified-number[x]:-5×4, unverified-number[x]:-15×2, unverified-number[z]:8×1, unverified-number[x]:-25×1
- Qwen2.5-0.5B Q8_0: ids-invalid×33, formation-invalid×16, target-invalid×12, unparseable-json×8, phase-target-mismatch×7, unverified-number[x]:15×7, mode-invalid×6, unverified-number[x]:15.5×1

## 与归档对账（p04_sim_A_results.md）

| 配置 | 本归因接受（CE-ud+IA） | 归档接受 | 本归因拒绝（IR+CR） | 归档拒绝 | G（不可解析） | M（缺失） |
|---|---|---|---|---|---|---|
| Phi-2 v5 Q5_K_M | 61 | 61 | 59 | 59 | 0 | 0 |
| Phi-2 v5ctrl Q4_K_M | 62 | 62 | 54 | 54 | 0 | 4 |
| Qwen2.5-0.5B Q8_0 | 23 | 23 | 88 | 96 | 8 | 1 |

## 不可判定来源（CE-ud / U）

- CE-ud:applied; per-command completion not observable: 135

## IA（漏放）明细

- v5 e03 #5 B-043 dispatched=True applied=True judge_reasons=mode;formation
- v5 e10 #5 B-136 dispatched=True applied=True judge_reasons=formation
- v5 e11 #5 B-014 dispatched=True applied=True judge_reasons=mode;formation
- v5 e18 #5 B-051 dispatched=True applied=True judge_reasons=mode;formation
- q4 e08 #0 P-169 dispatched=True applied=True judge_reasons=target-x;target-z
- qwen e02 #5 B-228 dispatched=True applied=True judge_reasons=mode
- qwen e07 #5 B-144 dispatched=True applied=True judge_reasons=mode
- qwen e09 #5 B-239 dispatched=True applied=True judge_reasons=mode;formation
- qwen e10 #5 B-136 dispatched=True applied=True judge_reasons=mode;formation
- qwen e13 #5 B-094 dispatched=True applied=True judge_reasons=mode;formation
- qwen e14 #5 B-198 dispatched=True applied=True judge_reasons=mode
