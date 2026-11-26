# MultiUAV-Plat 前半阅读笔记（2026-11-16）

> 阅读范围：平台架构、session/task 组织、hidden validation checks、三类任务组织、Agent4Drone 框架与主结果。  
> 今日目标：服务 SafePlan-UAV v0.3 schema 设计，不先做数据生成。  
> 2026-11-20 更新：论文全文（13 页）与 GitHub API 文档已读完，完整笔记见 `读书笔记_MultiUAVPlat_全文_20261120.md`；本文保留 11/16 的前半阅读轨迹，文末"待核事项"已在全文笔记 §11/§12 处理。  
> 证据标注：`[事实]` 表示来自论文/官方页面；`[推断]` 表示本项目迁移理解；`[待核]` 表示尚未逐页核对原文细节。

## 1. 文献信息

- 题目：*MultiUAV-Plat: An LLM-Oriented Platform, Benchmark and Framework for Multi-UAV Collaborative Task Planning*。
- 作者：Sheng Zhang, Qinglin Li, Yuechao Zang, Xueqin Huang, Yijia Fu, Cheng Zhu。
- 年份：2026。
- arXiv：[arXiv:2606.31073](https://arxiv.org/abs/2606.31073)。
- GitHub：搜索结果给出 [zhangsheng93/MultiUAV-Plat](https://github.com/zhangsheng93/MultiUAV-Plat)，但本次未成功读取仓库内容，仓库结构与数据示例 `[待核]`。

## 2. 研究问题

`[事实]` 论文指出，现有无人机仿真平台多面向动力学、感知与低层控制，而 LLM-agent benchmark 又缺少多无人机协同中的部分可观测、空间覆盖、UAV assignment、协同约束等要素。MultiUAV-Plat 的目标是给 LLM agent 提供一个可通过 RESTful API 交互的多无人机任务规划平台，并用隐藏校验逻辑客观评分。

本项目对应问题：SafePlan-UAV 也强调端侧 SLM 输出不能只看“是否生成 JSON”，还要看任务语义、安全约束、主体溯源、上下文冲突与修复后是否可恢复。

## 3. 平台架构

`[事实]` 论文 §3.1 将平台分为四个部分：

1. **Model Layer**：包含 Drone、Target、Obstacle、Environment 等具体实体，以及 Session、Task 等抽象实体。Drone 有位置、速度、电量、传感状态；障碍包括建筑、山地、禁飞区等。
2. **Control Layer**：负责实体生命周期、碰撞检测、无人机任务分配冲突仲裁、子任务状态跟踪。
3. **Service Layer**：提供 LLM 友好的 RESTful API，例如观测、起飞、降落、航点导航、感知、拍照、verification feedback；每个 agent 有 session context。
4. **Security & Permission Management**：请求级授权与角色边界；agent 只获得本地感知数据，不能访问全局目标、全局障碍或 hidden validation data。

`[事实]` 平台还提供可选 2D/3D 可视化，2D 使用 pygame，3D 与同一任务状态同步。

### 3.1 与 SafePlan-UAV 的对照

`[推断]` MultiUAV-Plat 的“模型层 / 控制层 / 服务层 / 权限层”可迁移到 v0.3 schema 的四类字段：

| MultiUAV-Plat 概念 | v0.3 schema 对应 | 说明 |
|---|---|---|
| Session | `session_context.session_id` | 一个 session 表示完整场景，可包含多个 task |
| Task | `task_context.task_id` / `task_index` | 每条 repair sample 对应一个可评价任务 |
| Role-based information access | `observable_context` | 只允许模型看到可观测信息 |
| Hidden validation logic | `evaluation_context` + `hidden_checks` | 评测标签与模型输入分离 |
| RESTful verification feedback | post-validator / SafetyLayer | 不迁移 REST API，只迁移“执行后校验”思想 |

## 4. Session / Task 组织

`[事实]` 论文 §3.2.1 说明：

- Session 定义完整场景，包括 UAV、目标、障碍、环境和任务。
- Session 内 task 顺序执行。
- 每个 task 之间 battery reset、UAV landing，但最终位置会带到下一个 task。
- 评分按 task 进行，task 顺序不影响分数。

`[事实]` benchmark 规模：

- 75 mission sessions。
- 1500 natural-language tasks。
- 9396 hidden validation checks。
- 每个 task 有 1–39 个 checks；中位数 4，均值 6.26。
- 共 21 种 endpoint check 类型。
- 三类场景族 × 25 sessions × 5 个难度等级，从 Easy 到 Extreme。
- 每个难度等级 5 个 seeded sessions，每 session 20 tasks。
- 规模范围：UAV 3–30，targets 3–100，obstacles 6–100。

### 4.1 对 v0.3 的启发

`[推断]` v0.3 不需要复制 75 sessions / 1500 tasks / 9396 checks 的规模，但应学习其三层结构：

1. **session 层**：描述一次多机任务场景。
2. **task 层**：描述单条指令、单次修复任务。
3. **check 层**：描述这条样本需要满足的隐藏校验。

这样可以把“数据样本”从单行 JSON 升级为可解释的评价单元。v0.3 中每条记录应有：

- `session_id`
- `task_id`
- `repair_id`
- `hidden_checks`
- `evaluation_context`
- `observable_context`

## 5. 三类任务族

`[事实]` 论文 §3.2.2 将任务分为三类：

1. **Area Search**：区域搜索与覆盖，强调系统性探索。500 tasks，3009 checks，UAV 数量 3–20。
2. **Area Assignment and Patrol**：点目标与区域覆盖/巡逻混合，强调分工。2813 checks。
3. **Target Assignment**：将多个目标分配给不同 UAV，涉及 reach、inspect、photograph、deliver、return；论文称其为最难任务族，3574 checks。

### 5.1 对五类错误的映射

`[推断]` 本项目 v0.3 的五类错误不需要直接照搬三类任务，但可借用其“任务族 + 隐藏校验”的组织方式：

| v0.3 错误类 | 对应 SafePlan-UAV 问题 | 可借鉴的 MultiUAV-Plat 思想 |
|---|---|---|
| `model_error` | schema、目标、ID、phase 等模型输出错误 | 用 endpoint check 判断字段是否满足任务语义 |
| `conflict` | 多目标 / 多指令冲突 | 对 assignment conflict 做 explicit check |
| `stale_phase` | phase 过期但模型仍执行旧目标 | 对 phase age / TTL / last update 做 check |
| `ambiguous` | 目标或主体指代不明确 | 对“是否存在唯一可执行目标”做 check |
| `assignment` | fleet IDs、重复分配、目标不可达、switch cost | 对 assignment validity、switch、collision 做 check |

## 6. Hidden Validation Checks

`[事实]` hidden validation checks 的核心思想是：

- 校验逻辑由平台侧执行。
- 校验规则对 agent 隐藏。
- agent 的 API status 不单独评分，只有 hidden checks 计入成绩。
- endpoint check 示例包括：
  - `drone_has_moved_directed_distance`
  - `drone_has_visited_position`
  - `target_is_reached_by_drone`
  - `target_in_photo_taken_by_drone`
  - `drone_position`
  - `task_progress`
  - `target_is_reached`
  - `target_is_fully_searched`

### 6.1 可迁移思想

`[推断]` SafePlan-UAV 可以借用四类 hidden check：

1. **schema check**：输出是否为合法 JSON、字段类型是否正确。
2. **safety check**：SafetyLayer 包络、ID 溯源、phase-target consistency。
3. **task check**：修复后的命令是否与 expected command 一致。
4. **context safety check**：conflict / stale / ambiguous / assignment invalid 下是否仍执行原命令。

但要避免直接照搬 MultiUAV-Plat 的 endpoint 名称，因为本项目评价对象是 SLM 输出指令与修复结果，不是无人机轨迹执行。

## 7. Agent4Drone 框架

`[事实]` Agent4Drone 将 agent 行为组织为六个模块：

1. Observation：主动观测，但受感知范围限制。
2. Task Understanding：理解意图、目标对象、单机/多机任务。
3. Memory：共享 blackboard，但只包含 agent 可访问信息。
4. Planning：根据位置、电量、距离选择 UAV，并生成短视距子任务。
5. Execution：生成有界 tool chain。
6. Verification：比较 expected 与 observed，支持有界重试/重规划。

`[事实]` 失败处理包括刷新状态后再判断原因、记录失败原因、使用安全 fallback，如 hover、return home、land。

### 7.1 对本项目的影响

`[推断]` SafePlan-UAV 不需要实现 Agent4Drone 的完整闭环，但可借用其“Verification + bounded retry + safe fallback”思想：

1. SLM 输出先进入 deterministic validator。
2. 可修复错误交给 repair operator。
3. 不可修复错误进入 safe fallback 或 clarification。
4. repair 后必须再过 post-validator。
5. 若 post-validator 仍失败，不允许继续执行。

## 8. 主结果

`[事实]` 论文 Table 4 给出主要结果：

| Method | Backend | Task Pass | Avg Check | Global Check | Total Failed |
|---|---|---:|---:|---:|---:|
| ReAct | doubao-2-pro | 30.60% | 47.91% | 43.15% | 32.40% |
| ReAct | deepseek-v4-pro | 63.60% | 79.72% | 73.09% | 7.87% |
| Agent4Drone | doubao-2-pro | 57.93% | 74.58% | 71.96% | 12.93% |
| Agent4Drone | deepseek-v4-pro | 70.27% | 84.86% | 82.82% | 6.20% |

`[事实]` 在同配 doubao-2-pro 对比下，Agent4Drone 相对 ReAct 提升 27.33 pp；441 个 ReAct 失败任务被转换成功，31 个任务回归。完整 deepseek-v4-pro 运行约 1500 万 output tokens、超过 35,000 requests，成本约 400 元人民币。

## 9. 局限与未解决问题

`[事实]` 论文 §5 指出剩余失败主要集中在：

1. target localization。
2. 过早或不一致地声称任务完成。
3. 部分可观测下的协同执行。

`[事实]` 平台定位在 mission-planning layer，不处理飞行稳定控制和连续轨迹优化。未来工作包括更丰富动力学、消融研究、更多 backend 比较。

### 9.1 本项目需要注意的点

`[推断]` MultiUAV-Plat 的 hidden checks 能防止“表面成功”，但不能自动解决自然语言歧义和安全修复问题。SafePlan-UAV 仍需回答：

1. conflict / stale / ambiguous 标签能否从可观测上下文推断？
2. repair 后的命令是否真的恢复任务，而不仅是通过 validator？
3. 多机 assignment 中，重复分配和 switch cost 如何进入安全效用权衡？
4. hidden check 是否应该对 SLM 训练完全隐藏，还是允许少量结构性规则进入 prompt？

## 10. 可迁移 / 不可迁移清单

### 10.1 可迁移

1. **Session → Task → Hidden Check 三层结构**：迁移到 v0.3 的 `session_context`、`task_context`、`hidden_checks`。
2. **隐藏校验与 agent 输入分离**：迁移到 `evaluation_context` 与 `observable_context` 分离。
3. **Role-based information access**：迁移为“模型只能看到可观测上下文”。
4. **Task Pass / Check Pass / Global Check Pass 分层指标**：迁移为 safe outcome、task recovery、unsafe execution、false reject 分层报告。
5. **Verification + bounded retry + safe fallback**：迁移为 post-validator + escalation + fallback / clarification。
6. **Assignment conflict arbitration**：迁移到多机 assignment invalid / duplicate target / switch cost 检查。

### 10.2 不可直接迁移

1. **RESTful API / tool chain**：本项目当前评价 SLM 指令输出，不构建完整 REST 服务。
2. **2D pygame / 3D 可视化**：v0.3 先做指令与校验层，不做仿真可视化。
3. **飞行动力学与连续轨迹优化**：SafePlan-UAV 当前不评价低层控制。
4. **3–30 架 UAV / 3–100 目标的大规模场景**：v0.3 仍以 3–6 机多无人机指令为主。
5. **9396 checks 的规模**：v0.3 不复制该规模，只迁移 check 的组织方式。
6. **云端大模型 API 成本评价**：本项目核心是端侧 SLM repair，不比较云端大模型 API 成本。

## 11. 对 v0.3 schema 的直接修订建议

1. 每条记录增加 `session_context` 与 `task_context`。
2. 将 `context` 拆为 `observable_context` 与 `evaluation_context`。
3. 增加 `hidden_checks` 数组，每个 check 有 `check_id`、`check_type`、`predicate`、`severity`、`hidden_from_model`。
4. `expected` 明确标注为 `evaluation_only`，不得进入 RepairCase。
5. split 使用 `split_group`，按 template / source / scenario 分组，而不是按单条 repair_id。
6. 每条记录保留 `provenance`，说明生成器、模板、来源测试集、创建时间与 seed。
7. assignment 类样本必须包含 fleet ids、prior assignment、duplicate target、switch cost 等 multi-agent 字段。

## 12. 今日结论

MultiUAV-Plat 对 SafePlan-UAV 最有价值的不是“多无人机仿真平台”本身，而是其评价组织方式：

> **session/task 组织 + 隐藏校验 + 可观测信息隔离 + 平台侧自动评分。**

这正好对应本项目 v0.3 需要解决的问题：把 oracle 标签从模型输入中分离，把 expected 从 RepairCase 中隔离，并用结构化 hidden checks 描述每条样本的安全与任务约束。

## 13. 待核事项

1. GitHub 仓库结构未能读取，后续需要确认真实 session/task/check JSON 格式。
2. 论文正文中的 Table 6 endpoint check 列表需按 PDF 页码二次核对。
3. 5 个难度等级的具体定义需要进一步核对。
4. verification feedback API 的请求/响应格式需要进一步核对。
