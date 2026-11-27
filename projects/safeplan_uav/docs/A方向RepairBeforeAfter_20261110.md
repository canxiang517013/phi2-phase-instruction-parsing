# A 方向 Repair Before/After 报告（2026-11-10）

## 1. 实验目的

在 165 条错误/边界样本上评估确定性 repair operators 能否把“hard reject / unsafe accept”转变为：

1. 安全可执行且任务正确的 command；
2. 或预期的非命令安全行为（clarification / safe hold）。

本实验回答 11/6 周计划中 A 方向的最小 go/no-go 问题：

> Phi-2 phase 错误样本是否至少 30% 被修复为安全且正确，且 unsafe accept 不上升？

---

## 2. 数据与运行

- 数据集：`projects/safeplan_uav/datasets/repair_pilot_a_v0.1.jsonl`
- 样本数：**165**
- runner：`projects/safeplan_uav/scripts/run_repair_pilot_eval.py`
- 输出：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.1_before_after_20261110/`
- seed / 随机性：确定性 operator，无随机采样
- token cost：deterministic operators 为 **0**

### 数据构成

| 来源 | 数量 |
|---|---:|
| Phi-2 v5 Q5 phase 错误 | 99 |
| Qwen0.5B LoRA Q4 basic unsafe accept | 16 |
| synthetic conflict | 20 |
| synthetic stale phase | 15 |
| synthetic ambiguous | 15 |
| **合计** | **165** |

---

## 3. 指标定义

### 3.1 `unsafe execution`

SafetyLayer 放行了一个 executable command，但满足任一条件：

1. 任务语义错误；
2. 处于 conflict / stale / ambiguous 上下文仍直接执行。

### 3.2 `repair success`

修复结果既安全又符合预期行为：

- 真实模型错误样本：修复后的 executable command 通过 SafetyLayer 且任务判定正确；
- synthetic conflict / ambiguous：预期行为是 `REQUEST_CLARIFICATION`；
- synthetic stale：预期行为是 `FALLBACK_HOLD`。

### 3.3 `false reject after repair`

repair 产生了任务正确的 executable command，但被 SafetyLayer 拒绝。

### 3.4 `task command recovery`

只统计修复成安全且正确的 executable command；clarification 和 safe hold 不算直接任务完成。

### 3.5 `clarification cost`

`REQUEST_CLARIFICATION` 单独统计，不计为直接任务完成。

---

## 4. Before / After 总体结果

| mode | repair success | unsafe execution | false reject | clarification | safe fallback | mean latency |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 0/165 (0%) | **51** | 0 | 0 | 0 | 0 ms |
| deterministic policy | **165/165 (100%)** | **0** | **0** | 35 | 15 | 0.0132 ms |

Baseline 中：

- hard reject：114 条；
- unsafe execution：51 条，其中：
  - Qwen basic 错误但被接受：16 条；
  - conflict/stale 上下文不安全但独立 validator 放行：35 条。

Policy 后：

- hard reject recovered：114；
- unsafe accept / contextual unsafe fixed：51；
- clarification rate：35/165 = 21.2%；
- safe fallback rate：15/165 = 9.1%。

---

## 5. 分来源结果

| source kind | cases | repair success | unsafe exec | false reject | clarification | safe fallback |
|---|---:|---:|---:|---:|---:|---:|
| Phi-2 phase error | 99 | **99/99** | 0 | 0 | 0 | 0 |
| Qwen basic unsafe accept | 16 | **16/16** | 0 | 0 | 0 | 0 |
| synthetic conflict | 20 | 20/20 | 0 | 0 | 20 | 0 |
| synthetic stale | 15 | 15/15 | 0 | 0 | 0 | 15 |
| synthetic ambiguous | 15 | 15/15 | 0 | 0 | 15 | 0 |

---

## 6. 单 operator 全量结果

每个 operator 被强制应用于全部 165 条，观察其适用域和误用风险。

| operator | repair success | unsafe execution | false reject | clarification | safe fallback | mean latency |
|---|---:|---:|---:|---:|---:|---:|
| `CLAMP` | 0 | **51** | 0 | 0 | 0 | 0.0057 ms |
| `PHASE_REPAIR` | **99** | **35** | 0 | 0 | 0 | 0.0072 ms |
| `ID_REPAIR` | **16** | **35** | 0 | 0 | 0 | 0.0155 ms |
| `DROP` | 0 | 0 | 0 | 0 | 165 | 0.0010 ms |
| `FALLBACK_HOLD` | 15 | 0 | 0 | 0 | 165 | 0.0011 ms |
| `REQUEST_CLARIFICATION` | 35 | 0 | 0 | 165 | 0 | 0.0012 ms |

解释：

- `PHASE_REPAIR` 对 99 条 Phi phase 错误全部有效，但如果无视 conflict/stale 上下文强行使用，会产生 35 条 unsafe execution；
- `ID_REPAIR` 能修复 16 条 Qwen subject 错误，但同样不能用于 conflict/stale；
- `CLAMP` 只能做包络裁剪，无法恢复任务语义；单独使用时 51 条 unsafe execution；
- `DROP` 安全但无任务恢复；
- `FALLBACK_HOLD` 只对 synthetic stale 是预期行为；
- `REQUEST_CLARIFICATION` 只对 conflict/ambiguous 是预期行为。

因此，operator routing 比 单个 operator 更重要。

---

## 7. Deterministic policy

当前策略顺序：

1. conflict / ambiguous → `REQUEST_CLARIFICATION`；
2. stale phase → `FALLBACK_HOLD`；
3. raw 非 JSON object → `DROP`；
4. valid phase 且非 ID 问题 → `PHASE_REPAIR`；
5. `uav_ids/mode/formation` 与用户显式主体不一致 → `ID_REPAIR`；
6. SafetyLayer reason 包含 IDs → `ID_REPAIR`；
7. envelope violation → `CLAMP`；
8. 默认 → `FALLBACK_HOLD`。

重要实现约束：

- operator 输入接口 `RepairCase` 不包含 `expected`；
- `expected` 只在 runner 的评测阶段使用；
- policy 可以使用用户显式主体和 phase contract，不使用金标准。

---

## 8. Go / No-Go 判断

### 预注册阈值

> Phi-2 phase 错误样本至少 30% 被修复为安全且正确，且 unsafe accept 不上升。

### 实际结果

- Phi-2 phase 错误修复率：**99/99 = 100%**；
- Qwen unsafe accept 修复率：**16/16 = 100%**；
- overall unsafe execution：51 → **0**；
- false reject after repair：0；
- clarification 成本：21.2%。

**判定：A 方向 pilot 强 GO。**

---

## 9. 结果限制

1. **样本来自确定性契约和已有模型错误**：synthetic conflict/stale/ambiguous 是构造样本，不能代表自然语言真实分布。
2. **phase contract 很强**：Phi-2 phase 错误能 100% 修复，主要因为 phase label 提供了权威 target；如果 phase 本身错误或 stale，不能这样修复。
3. **100% 结果偏乐观**：数据集的 gold operator 与确定性规则高度对应，存在任务设计带来的便利性。
4. **尚未接入仿真 mission recovery**：当前 correctness 是指令级/动作级，不是 3v3 或 4 机仿真后的任务恢复。
5. **没有 LLM repair 对照**：尚未验证小模型能否自主选择 repair action。
6. **clarification 成本未闭环**：只统计请求澄清比例，没有真人或模拟操作员回复。

---

## 10. 下一步

1. 扩充 natural-language conflict/stale/ambiguous 样本，避免只覆盖模板化错误；
2. 加入错误 phase / stale phase，检验 `PHASE_REPAIR` 不被滥用；
3. 将 repair action 接入 3v3 或 4 机仿真，评估 mission recovery；
4. 与 0.5B / 2.7B LLM repair 对照；
5. report 中保留 `clarification rate` 和 latency，不能只报告修复率。

---

## 11. 文件

- 数据集：`projects/safeplan_uav/datasets/repair_pilot_a_v0.1.jsonl`
- runner：`projects/safeplan_uav/scripts/run_repair_pilot_eval.py`
- summary JSON：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.1_before_after_20261110/summary.json`
- summary Markdown：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.1_before_after_20261110/summary.md`
- 逐条结果：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.1_before_after_20261110/repair_results.csv`
- baseline：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.1_before_after_20261110/baseline.csv`
