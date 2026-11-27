# docs/：文档索引

> 状态：现行索引（2026-11-27）。`docs/` 顶层目前是平铺的，本文件是查找入口。**全量清单**（每份文档的类型、大小、行数、最后提交日期）由工具生成：[`overview/inventory/documents.md`](overview/inventory/documents.md)。
> 带日期的文档是不可变记录，写完不再改；状态以文件开头为准。
> SafePlan-UAV 线的 30 份文档已于 2026-11-27 迁到 [`../projects/safeplan_uav/docs/`](../projects/safeplan_uav/docs/README.md)，下表"SafePlan-UAV 线"一节的链接指向新位置。

## 从哪里开始

| 你想 | 读这个 |
|---|---|
| 从零了解这个项目 | [`overview/项目说明.md`](overview/项目说明.md) |
| 知道目录、命名、数据、文档、证据链的规矩 | [`platform/`](platform/README.md) |
| 跑测试、配环境 | [`platform/06_环境与依赖.md`](platform/06_环境与依赖.md) |
| 新建一个课题 | [`platform/07_新增项目流程.md`](platform/07_新增项目流程.md) |
| 把改动同步到主工作区或服务器 | [`platform/08_同步runbook.md`](platform/08_同步runbook.md) |
| 看某条线的数字 | 该线的数字唯一源（下表第一行），别处不另存 |
| 看某条线的 claim 与决策 | 该线工作区的 `brief/`：`research/brief/`、`projects/safeplan_uav/research/brief/` |

## 两条线的数字唯一源

| 线 | 文件 | 说明 |
|---|---|---|
| AST 线 | [`01_实验基座_20261027.md`](01_实验基座_20261027.md) | 指标字典、实验清单 E1–E20、方法清单、结果表、一致性核查、设计审计、证据分级；§10 是 E20，§11 是 E21 |
| SafePlan-UAV 线 | [`SafePlan_实验基座_20261120.md`](../projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md) | v0.3 数据集、确定性管线、SFT 冒烟、三方法对照、v0.4、字段消融、3v3 负对照 |

## AST 线

| 类别 | 文档 |
|---|---|
| 投稿流水线（2026-10-27） | [`00_投稿约束卡`](00_投稿约束卡_20261027.md)、[`02_期刊调研`](02_期刊调研_20261027.md)、[`03_差距与创新`](03_差距与创新_20261027.md)、[`04_交叉分析`](04_交叉分析_20261027.md)、[`05_补实验清单`](05_补实验清单_20261027.md) |
| 2026-11-19 转向之后 | [`AST修改完善方案_20261119.md`](AST修改完善方案_20261119.md)（E20–E23 的来源）、[`AST_GateA2e与冻结tag决策材料_20261126.md`](AST_GateA2e与冻结tag决策材料_20261126.md)（五项待负责人勾选） |
| 定位与规划（2026-10） | [`文献调研与投稿评估报告_2026-10.md`](文献调研与投稿评估报告_2026-10.md)、[`架构分析与推进方案_2026-10.md`](架构分析与推进方案_2026-10.md)、[`投稿策略与期刊评估_2026-10.md`](投稿策略与期刊评估_2026-10.md)、[`四任务执行方案_2026-10.md`](四任务执行方案_2026-10.md)、[`Novelty_Matrix_2026.md`](Novelty_Matrix_2026.md) |
| 写作方法（已固化为仓库外的 skill） | [`投稿分析提示词_AST_20261027.md`](投稿分析提示词_AST_20261027.md)、[`论文主体分析提示词_20261027.md`](论文主体分析提示词_20261027.md)、[`期刊论文写作流程_20261027.md`](期刊论文写作流程_20261027.md) |
| 3D 与对抗 | [`3D扩展技术方案.md`](3D扩展技术方案.md)、[`3D博弈环境实施记录_20261104.md`](3D博弈环境实施记录_20261104.md)、[`3D修复四臂实验结果_20261024.md`](3D修复四臂实验结果_20261024.md)、[`3D第二轮实验结果与归因_20261024.md`](3D第二轮实验结果与归因_20261024.md)、[`3D第三轮归因结果_20261027.md`](3D第三轮归因结果_20261027.md)、[`3D定位决策_20261030.md`](3D定位决策_20261030.md)（取代 `_20261027`）、[`ArmF执行记录_20261027.md`](ArmF执行记录_20261027.md)、[`F_G归因表_20261029.md`](F_G归因表_20261029.md)、[`3D前馈平滑实现记录_20261103.md`](3D前馈平滑实现记录_20261103.md)、[`3D桥接仿真差距记录_2026-10.md`](3D桥接仿真差距记录_2026-10.md)、[`实验记录_撤回_3seed_3D优势_20261024.md`](实验记录_撤回_3seed_3D优势_20261024.md)、[`3v3对抗系统技术方案.md`](3v3对抗系统技术方案.md) |
| 外部基线与契约修复 | [`LMUCS适配层设计_20261102.md`](LMUCS适配层设计_20261102.md)、[`LMUCS适配层实现记录_20261103.md`](LMUCS适配层实现记录_20261103.md)、[`LMUCS_440全量结果_20261104.md`](LMUCS_440全量结果_20261104.md)、[`LMUCS_六指标汇总_20261105.md`](LMUCS_六指标汇总_20261105.md)、[`LMUCS适配方案定稿_20261106.md`](LMUCS适配方案定稿_20261106.md)、[`RECONFIGURE修复验证_20261105.md`](RECONFIGURE修复验证_20261105.md)、[`RECONFIGURE重跑报告_20261106.md`](RECONFIGURE重跑报告_20261106.md)、[`v6.3_D4门禁报告_20261026.md`](v6.3_D4门禁报告_20261026.md) |
| 质量审计与整改 | [`科研质量审计_20260912-20261112.md`](科研质量审计_20260912-20261112.md)、[`ERRATA_20261112.md`](ERRATA_20261112.md)（勘误统一入口）、[`P0整改记录_20261112.md`](P0整改记录_20261112.md)、[`P0_执行手册_20261027.md`](P0_执行手册_20261027.md)、[`P0-4_接口定义与实施计划.md`](P0-4_接口定义与实施计划.md)、[`P0_6_清理待确认_20261112.md`](P0_6_清理待确认_20261112.md) |
| 早期 | [`八月成果总览.md`](八月成果总览.md)、[`训练迁移指南.md`](训练迁移指南.md) |

## SafePlan-UAV 线

文件在 `projects/safeplan_uav/docs/`，按问题查找的入口见 [`../projects/safeplan_uav/docs/README.md`](../projects/safeplan_uav/docs/README.md)。

| 类别 | 文档 |
|---|---|
| 方向决策（2026-11-10 至 13） | [`方向选择memo_20261113.md`](../projects/safeplan_uav/docs/方向选择memo_20261113.md)、[`最小实验汇总表_20261113.md`](../projects/safeplan_uav/docs/最小实验汇总表_20261113.md)、[`最小方向决策实验结果_20261105.md`](../projects/safeplan_uav/docs/最小方向决策实验结果_20261105.md) |
| A 方向的最小实验 | [`A方向RepairBeforeAfter_20261110.md`](../projects/safeplan_uav/docs/A方向RepairBeforeAfter_20261110.md)、[`A方向RepairPilot_v0.2_20261112.md`](../projects/safeplan_uav/docs/A方向RepairPilot_v0.2_20261112.md)（已被取代）、[`A方向v0.2.1_证据修复_20261112.md`](../projects/safeplan_uav/docs/A方向v0.2.1_证据修复_20261112.md) |
| B、C 方向（已并入 SafePlan） | [`B方向通信扰动实验_20261110.md`](../projects/safeplan_uav/docs/B方向通信扰动实验_20261110.md)、[`B方向通信因子分析_20261111.md`](../projects/safeplan_uav/docs/B方向通信因子分析_20261111.md)、[`C方向增强场景Smoke_20261111.md`](../projects/safeplan_uav/docs/C方向增强场景Smoke_20261111.md)、[`C方向增强分配40集_20261112.md`](../projects/safeplan_uav/docs/C方向增强分配40集_20261112.md) |
| 数据与管线 | [`SafePlanUAV_v0.3_schema设计_20261116.md`](../projects/safeplan_uav/docs/SafePlanUAV_v0.3_schema设计_20261116.md)、[`RepairPilotA_v0.3数据生成_20261117.md`](../projects/safeplan_uav/docs/RepairPilotA_v0.3数据生成_20261117.md)、[`RepairPilotA_v0.3确定性Pipeline_20261118.md`](../projects/safeplan_uav/docs/RepairPilotA_v0.3确定性Pipeline_20261118.md) |
| 模型 | [`Qwen05BRepairSFT_smoke_20261119.md`](../projects/safeplan_uav/docs/Qwen05BRepairSFT_smoke_20261119.md)、[`Qwen05B提示字段消融_20261120.md`](../projects/safeplan_uav/docs/Qwen05B提示字段消融_20261120.md)、[`v0.4提示去字段重训与新heldout_20261120.md`](../projects/safeplan_uav/docs/v0.4提示去字段重训与新heldout_20261120.md) |
| 对照与核验（冻结时） | [`RepairPilotA_v0.3三方法heldout对照_20261120.md`](../projects/safeplan_uav/docs/RepairPilotA_v0.3三方法heldout对照_20261120.md)、[`11月16-20日工作核验与偏差清单_20261120.md`](../projects/safeplan_uav/docs/11月16-20日工作核验与偏差清单_20261120.md)、[`问题成因与影响分析_20261120.md`](../projects/safeplan_uav/docs/问题成因与影响分析_20261120.md)、[`3v3随机化3seeds_20261120.md`](../projects/safeplan_uav/docs/3v3随机化3seeds_20261120.md) |
| 冻结之后（未入账） | [`RepairPilotA_v0.3语义后置校验_20261123.md`](../projects/safeplan_uav/docs/RepairPilotA_v0.3语义后置校验_20261123.md)、[`RepairPilotA_v0.3错误归因与GRPO建议_20261124.md`](../projects/safeplan_uav/docs/RepairPilotA_v0.3错误归因与GRPO建议_20261124.md)、[`RepairPilotA_v0.4独立heldout与seeds复跑_20261125.md`](../projects/safeplan_uav/docs/RepairPilotA_v0.4独立heldout与seeds复跑_20261125.md)、[`SafePlanUAV_deterministic_L0L1恢复为零的设计依据_20261125.md`](../projects/safeplan_uav/docs/SafePlanUAV_deterministic_L0L1恢复为零的设计依据_20261125.md)、[`SafePlanUAV_mission_recovery指标定义_20261126.md`](../projects/safeplan_uav/docs/SafePlanUAV_mission_recovery指标定义_20261126.md)、[`SafePlanUAV_ASSIGNMENT_REPAIR接入与契约_20261126.md`](../projects/safeplan_uav/docs/SafePlanUAV_ASSIGNMENT_REPAIR接入与契约_20261126.md)、[`本周工作重新审核报告_20261125.md`](../projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md)（**读冻结后的文档之前先读它**，它改写了其中四项结论）、[`HiddenCheck迁移对照表_定稿_20261125.md`](../projects/safeplan_uav/docs/HiddenCheck迁移对照表_定稿_20261125.md)（取代 `_20261116`） |

## 跨线与仓库级

| 文档 | 内容 |
|---|---|
| [`安全边界说明_20261112.md`](安全边界说明_20261112.md) | SLM 指令包络与 3D MAPPO 控制器包络的区别 |
| [`RUN_META.md`](RUN_META.md) | 实验目录的运行记录规范 |
| [`统计补充_20261102.md`](统计补充_20261102.md) | 统计口径补充 |
| [`结论反证与不确定性审计_20261103.md`](结论反证与不确定性审计_20261103.md) | 反证审计 |
| [`数据完整性修复记录_20261102.md`](数据完整性修复记录_20261102.md) | 数据完整性修复 |
| [`项目参数总表_20261103.md`](项目参数总表_20261103.md)、[`项目参数附录_20261103.md`](项目参数附录_20261103.md)、`项目参数清单_20261103.json` | 项目参数清单（由脚本生成） |
| [`原始仓库迁移参数对比_20261106.md`](原始仓库迁移参数对比_20261106.md)、[`参数级对比_多机3D开源项目_20261106.md`](参数级对比_多机3D开源项目_20261106.md)、[`GitHub多机3D博弈项目对照与数据方案_20261106.md`](GitHub多机3D博弈项目对照与数据方案_20261106.md) | 与外部项目的参数对比 |

## 周报、计划与工作记录

周报与工作记录是提交给导师或写给自己的不可变记录。文件名里的日期是**名义日期**，普遍比真实写入时间晚 0–3 天；实际时间以 git 历史和产物里的 `created_utc` 为准。

| 类别 | 文档 |
|---|---|
| 周报 | [`舒毓川_2026年10月第3周周报_涵盖三周.md`](舒毓川_2026年10月第3周周报_涵盖三周.md)、[`…第3-4周周报_多无人机对抗仿真.md`](舒毓川_2026年10月第3-4周周报_多无人机对抗仿真.md)、[`…第4周周报.md`](舒毓川_2026年10月第4周周报.md)、[`…第5周周报.md`](舒毓川_2026年10月第5周周报.md)、[`…2026年11月第1周周报.md`](舒毓川_2026年11月第1周周报.md)、[`舒毓川_硕士研究生周报_20261106.md`](舒毓川_硕士研究生周报_20261106.md)、[`…_20261120.md`](舒毓川_硕士研究生周报_20261120.md)、[`…_20261127.md`](舒毓川_硕士研究生周报_20261127.md)（含 11/30–12/4 的下周计划） |
| 下周计划 | [`舒毓川_下一周科研工作计划_20261026-1030.md`](舒毓川_下一周科研工作计划_20261026-1030.md)、[`…_20261102-1106.md`](舒毓川_下一周科研工作计划_20261102-1106.md)、[`…_20261109-1113.md`](舒毓川_下一周科研工作计划_20261109-1113.md)、[`…_20261116-1120.md`](舒毓川_下一周科研工作计划_20261116-1120.md)、[`下一周科研工作计划_20261024-1028_补全版.md`](下一周科研工作计划_20261024-1028_补全版.md) |
| 工作记录 | `10月28日工作记录_20261028.md` 与 `11月<日期>日工作记录_<日期>.md` 共约 18 份，另有 `11月2-3日任务核验_20261104.md`、`11月2-3日数值异常诊断_20261103.md`、`11月3日改动清单_20261103.md` |
| 组会 | [`组会报告_研究方向调整建议_20261104.md`](组会报告_研究方向调整建议_20261104.md)、`舒毓川_组会汇报_20261116.pptx` |

## 子目录

| 目录 | 内容 |
|---|---|
| [`overview/`](overview/) | 《项目说明》、生成的资产清单、基线记录、迁移记录 |
| [`platform/`](platform/README.md) | 平台规范 |
| [`engineering/`](engineering/README.md) | 2026-10-15 的工程治理四件：文件梳理、命名与目录规范、目标架构、重构执行计划。路径对照见其 README |
| [`文献精读2026/`](文献精读2026/) | 文献精读与重精读笔记、读书笔记、创新点拆解、三方法对照表，以及两篇论文的 PDF 与全文文本 |
| [`training_runs/`](training_runs/) | Phi-2 v5、v6.3 在服务器上的训练日志与峰值显存记录 |

## Word 与演示文稿

`docs/` 顶层有 17 份 `.docx` 和 1 份 `.pptx`：周报的 Word 版、2026 年 8 月工作汇报（两个版本）、MAPPO 原理学习文档（两个版本）、px4_ws 架构分析、后续操作指南、论文新草稿 v2、组会报告（含黑白版）、端侧指令解析 Demo 验收记录。

其中 `两机独立控制验收记录.docx` **不是 Word 文档**，扩展名是 `.docx` 的 Python 脚本。
