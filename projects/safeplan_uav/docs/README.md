# docs/：SafePlan-UAV 的实验报告与设计说明

> 状态：现行说明（2026-11-27）。本目录 30 份文档都是带日期的记录，写完即不再改动内容；路径引用在 2026-11-27 归位时做过机械替换（见 `research/brief/decisions.md` 的 SP-ADR-0010）。本 README 是唯一的活文档。

先读哪一份，取决于要回答什么问题：

| 想知道 | 读 |
|---|---|
| 这个课题的数字到底是多少 | `SafePlan_实验基座_20261120.md`（**数字唯一源**） |
| 为什么选这个方向 | `方向选择memo_20261113.md`、`最小实验汇总表_20261113.md`、`最小方向决策实验结果_20261105.md` |
| 数据集是怎么来的、有什么已知问题 | `RepairPilotA_v0.3数据生成_20261117.md`、`SafePlanUAV_v0.3_schema设计_20261116.md`、`v0.4提示去字段重训与新heldout_20261120.md` |
| 确定性修复管线是怎么设计的 | `RepairPilotA_v0.3确定性Pipeline_20261118.md`、`RepairPilotA_v0.3三方法heldout对照_20261120.md`、`SafePlanUAV_deterministic_L0L1恢复为零的设计依据_20261125.md` |
| 模型到底依赖什么、错在哪里 | `Qwen05B提示字段消融_20261120.md`、`Qwen05BRepairSFT_smoke_20261119.md`、`RepairPilotA_v0.3语义后置校验_20261123.md`、`RepairPilotA_v0.3错误归因与GRPO建议_20261124.md`、`RepairPilotA_v0.4独立heldout与seeds复跑_20261125.md` |
| `ASSIGNMENT_REPAIR` 与指标定义 | `SafePlanUAV_ASSIGNMENT_REPAIR接入与契约_20261126.md`、`SafePlanUAV_mission_recovery指标定义_20261126.md` |
| 与 MultiUAV-Plat 的 Hidden Check 怎么对应 | `HiddenCheck迁移对照表_20261116.md`、`HiddenCheck迁移对照表_定稿_20261125.md` |
| 早期三个方向各做了什么 | `A方向RepairBeforeAfter_20261110.md`、`A方向RepairPilot_v0.2_20261112.md`、`A方向v0.2.1_证据修复_20261112.md`、`B方向通信扰动实验_20261110.md`、`B方向通信因子分析_20261111.md`、`C方向增强场景Smoke_20261111.md`、`C方向增强分配40集_20261112.md` |
| 3v3 负对照 | `3v3随机化3seeds_20261120.md` |
| 某一周的工作是否可信 | `11月16-20日工作核验与偏差清单_20261120.md`、`问题成因与影响分析_20261120.md`、`本周工作重新审核报告_20261125.md` |

## 读的时候注意

- **命令写法。** 记录里的 `python projects/safeplan_uav/scripts/x.py …` 是归位时从 `python scripts/x.py …` 机械替换来的，路径对，但命令跑不通；现在重跑用 `python tools/run.py safeplan_uav scripts/x.py …`。
- **替换的规则和例外**记在 `research/brief/decisions.md` 的 SP-ADR-0010。本目录的 30 份记录只有路径被替换，没有手工改动过别的句子。
