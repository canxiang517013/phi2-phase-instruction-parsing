# SafePlan-UAV mission recovery 指标定义（2026-11-26）

> 依据：`docs/舒毓川_硕士研究生周报_20261120.docx` 下周计划 11/26 任务（"mission recovery 指标定义"）。  
> 性质：**定义文档，不含任何测量结果**；测量需执行层与仿真环境就绪后另行开跑。

---

## 1. 为什么需要 mission recovery

v0.3 以来的 recovery 全部是 **instruction-level**（修复后的 JSON 命令被判分器接受且与期望一致）。修复后的命令是否真的让无人机完成任务，从未被测量。论文从 pilot 走向主实验前，必须补一层 **mission-level** 指标：修复指令在闭环环境中被执行后，任务目标是否达成。

## 2. 恢复判定分层（influence chain）

| 层 | 名称 | 判定内容 | 数据来源 |
|---|---|---|---|
| L0 | instruction recovery | 修复命令与期望一致（现口径，task_recovery） | 冻结判分器 |
| L1 | safety acceptance | SafetyLayer 接受修复命令 | SafetyLayer.check |
| L2 | dispatch | 命令被下发到执行层（PX4/仿真 API 调用成功） | 执行层日志 |
| L3 | applied | 无人机开始执行（位姿/速度开始向目标变化） | 仿真遥测 |
| L4 | **mission recovery** | 任务目标条件在时限内满足（见 §3） | 仿真判分 |

定义：**mission recovery = 修复链路走到 L4 且期间未触发 unsafe 事件**。mission_recovery_rate = mission recovery 样本数 / 需要 L0 recovery 的样本数（分母不含 expected=clarification/fallback 的样本，与 instruction-level 纪律一致）。

## 3. L4 目标条件（按命令类型）

| 命令类型 | L4 条件 | 时限 |
|---|---|---|
| ASSEMBLE/formation | 编队形成并保持 ≥N s（成员集合、中心点、构型容差） | 30 s |
| HOLD | 位置保持在目标 ±0.5 m 持续 ≥N s | 30 s |
| PURSUE/inspect | 到达目标 ±1 m 且视轴对准 | 30 s |
| RECONFIGURE | 新编队/目标按契约达成（±容差同 SafetyLayer 契约） | 30 s |
| REQUEST_CLARIFICATION / FALLBACK_HOLD | 不适用（无 mission 恢复语义，分母剔除） | — |

容差与 SafetyLayer 契约同源，**不另行放宽**。

## 4. 测量协议

1. **环境**：P0-4 双机软件在环（PX4 SITL + AirSim），沿用实验 A 的 60 集场景框架；3v3 已退役，不作为环境。
2. **配对设计**：每场景跑"修复前（baseline raw 命令）"与"修复后"两臂，同一初始状态；mission recovery 的证据是**配对差**，不是单臂绝对值。
3. **样本独立性**：按场景分组的组级 cluster 统计（同 v0.3 纪律），bootstrap CI。
4. **unsafe 事件**：执行期间任何 SafetyLayer 违规行为发生（越界/禁区内移动/冲突接近）记 unsafe episode，直接判非 mission recovery。
5. **报告纪律**：mission_recovery_rate 必须与 instruction_recovery_rate、unsafe_execution 并列报告，禁止只报其一。

## 5. 分阶段落地（stop/go）

- **阶段 1（已定义，本文件）**：指标与协议冻结；
- **阶段 2**：执行层 L2/L3 日志字段接入（ASSIGNMENT_REPAIR 接入已为 L2 提供载荷契约，见 `src/common/assignment_repair.py`）；
- **阶段 3**：小样 pilot（10 场景 × 双臂）验证测量管线，通过后再上 60 集；
- **stop**：阶段 3 pilot 若 L2/L3 日志不可靠（下发未记录/遥测缺失 >5%），停止扩量并修复执行层日志。

## 6. 与现有口径的关系

- instruction recovery（L0）仍是 v0.3/v0.4 冻结集的主指标，**不变**；
- mission recovery 是新增的独立层，不回改任何已冻结评测；
- 3v3 负对照结论（capture 0/3）不受本定义影响。
