# ASSIGNMENT_REPAIR 接入执行层：契约与能力验证（2026-11-26）

> 依据：`docs/舒毓川_硕士研究生周报_20261120.docx` 下周计划 11/26 任务。  
> 关键边界：实现位于**独立模块** `src/common/assignment_repair.py`，**未修改 safety_layer.py**（其被 AST E22/E23 冻结判分共用）；冻结 v0.3 判分未重跑（assignment 样本的 gold 仍为 REQUEST_CLARIFICATION）。

---

## 1. 背景

v0.3 schema 中 `ASSIGNMENT_REPAIR` 仅为候选占位（schema 设计文档遗留问题）：assignment 冲突样本（raw 含 `assignments` 载荷）在 deterministic 管线中一律 REQUEST_CLARIFICATION，执行层不认识该载荷。本日将其可执行化：定义契约、去重修复与执行层检查，作为独立模块接入。

## 2. 契约

```json
{"operator": "ASSIGNMENT_REPAIR",
 "corrected_command": {"assignments": [{"uav": 1, "target": 101}, ...]}}
```

规则（observable-only，只降级不升级）：

| 规则 | 内容 |
|---|---|
| AR-1 | assignments 必须为非空 `{uav:int, target}` 列表 |
| AR-2 | 每个 uav 须被 user 明确点名或在 fleet_ids |
| AR-3 | 每个 target 须在 observable visible_targets（可见性溯源） |
| AR-4 | 去重（同机保留首个，确定性保序）后无重复 uav |
| AR-5 | 跨机同目标冲突**不自动仲裁** → 拒绝（需澄清；与冻结 judge 的语义一致） |

## 3. 自检与测试

- 模块 `--selftest`：**8/8 PASS**（同机去重接受、三重去重、未知机拒、不可见目标拒、跨机冲突拒、合法唯一接受、空载荷拒、不可解析拒）。
- pytest：`tests/test_assignment_repair.py` **8 passed**。

## 4. 能力验证（v0.3 heldout 32 条 assignment 样本）

对每条样本构造 ASSIGNMENT_REPAIR 候选（对 raw `assignments` 做同机去重），过模块检查：

| 结果 | 条数 | 说明 |
|---|---:|---|
| **接受（可执行）** | **28** | 去重后通过全部 AR 检查 |
| ar-3-target-not-visible | 4 | 目标 104/105 不在 visible_targets（正确拒绝——不可验证目标，澄清仍是正确路径） |

- **assignment 样本可执行的验收达成**：32 条中 28 条（87.5%）可产出通过执行层检查的修复命令；4 条被可见性检查正确拒绝。
- **判分边界（重要）**：冻结 v0.3 judge 的 assignment gold 仍为 REQUEST_CLARIFICATION，本次**未重判分**——28 条"可执行"是能力验证，不是对 v0.3 指标改口。ASSIGNMENT_REPAIR 的恢复率测量将在 mission recovery 阶段 2/3 的新协议下进行（见 `projects/safeplan_uav/docs/SafePlanUAV_mission_recovery指标定义_20261126.md`）。
- AR-5 的语义与冻结 judge 对齐：跨机同目标冲突需要人仲裁，自动"修复"反而危险。

## 5. 交付物

| 文件 | 说明 |
|---|---|
| `src/common/assignment_repair.py` | 契约 + 去重 + 检查 + selftest（8/8） |
| `tests/test_assignment_repair.py` | pytest 8 条 |
| `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_assignment_capability_20261126/` | 32 条能力验证 CSV/summary/MANIFEST |
| `projects/safeplan_uav/docs/SafePlanUAV_mission_recovery指标定义_20261126.md` | mission recovery 指标定义 |
| 本文件 | 接入报告 |

## 6. 边界与后续

1. SafetyLayer 本体零改动（diff 无变化），AST 判分不受影响；
2. ASSIGNMENT_REPAIR 尚未接入 deterministic 管线 selector（v0.3 管线已冻结；接入将在 v0.5 协议中作为 feature-flag 分支）；
3. 跨机冲突仲裁策略（优先级/代价）留待 mission 阶段与人工仲裁接口一起设计。

---

## ERRATA（2026-11-25 重新审核，详见 `projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md`）

**本报告的核心结论反转，原文保留不改写。**

- 原文把“32 条 heldout assignment 样本 28 条通过执行层检查”当作正面结果。问题在于 AR-4 的去重规则“同机保留第一个”：这 32 条全部是 “UAV 1 inspect target 101; UAV 1 inspect target 102; UAV 1 inspect target 103” 这类**一架机被派往多个不同目标**的请求，去重后只执行第一个，等于**静默丢弃用户 2/3 的任务**。冻结 judge 的 gold 是 REQUEST_CLARIFICATION。
- 原文的 selftest 用例 “triple-duplicate-dedupe-accept” 把这个不安全行为固化成了预期。
- **修正（v2，已实施于 `src/common/assignment_repair.py`）**：只有**完全相同**的重复条目才能去重；一架机指向多个不同目标 → 拒绝（交澄清）；跨机同目标 → 拒绝。
- **v2 结果**：selftest 10/10、pytest 10 passed；全部 155 条 assignment 样本（heldout 32 + train 123）**0 条可执行，与 gold 一致率 155/155**；没有任何一条含完全重复条目。产物见 `projects/safeplan_uav/evaluation/audit_week_20261125/assignment_repair_v2/`。
- 原 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_assignment_capability_20261126/` 的 28/32 保留为 v1 的历史记录，不代表当前规则。
