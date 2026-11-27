# Hidden Check 迁移对照表定稿（MultiUAV-Plat → SafePlan-UAV）

日期：2026-11-25（取代 `HiddenCheck迁移对照表_20261116.md`）
基准文献：*MultiUAV-Plat*, arXiv:2606.31073
依据：`读书笔记_MultiUAVPlat_全文_20261120.md`（论文全文 13 页 + 仓库 API 文档）。本文没有重读论文，论文事实全部转引自该笔记并保留其页码与标注。
项目侧事实：`src/common/post_validator.py`、`src/common/assignment_repair.py`、`projects/safeplan_uav/evaluation/audit_l0l1_design_basis_20261125/`、`projects/safeplan_uav/docs/本周工作重新审核报告_20261125.md`。
原则：迁移"评价组织方式"，不复制平台规模、REST API 或轨迹执行层。

---

## 1. 相对 11/16 版的三处更正

| 11/16 版的表述 | 定稿 | 依据 |
|---|---|---|
| 指标是 Task Pass / Avg Check / Global Check 三层 | 是四个指标：Task Pass Rate、Avg. Check Pass Rate、Total Failed Task Rate 属任务层，Global Check Pass Rate 属 check 层 | `[事实, p.7, Table 3]` |
| Verification feedback 加 bounded retry 加 safe fallback | AGENT 只能调用任务级 check，通过时得到 `is_passed=true`；原始 `/check/*` 端点仅 ADMIN 可用，hidden fields 对 AGENT 屏蔽。check 级明细是否返回 `[待核]` | `[仓库]` |
| "repair 后 post-validator；失败转 clarification / fallback" | post-validator 已定版，但有明确边界，见 §3 第 6 项 | 项目侧 11/25 审核 |

---

## 2. 可迁移项（定稿）

| # | MultiUAV-Plat 的做法 | 本项目的落地方式 | 状态 |
|---|---|---|---|
| 1 | Session → Task → Hidden Check 三层结构 | `session_context` + `task_context` + `hidden_checks`。v0.3 共 1200 行、3310 条 check，每行 2–4 条 | 已落地 |
| 2 | 校验逻辑与 agent 输入分离 | `observable_context` 与 `evaluation_context` 分离 | 已落地 |
| 3 | 角色化信息边界，agent 只看局部感知 | prompt 只含 observable 字段；v0.4 进一步移除了 `task_type`、`scenario_family` | 已落地 |
| 4 | Endpoint check | 10 类 check：`schema_valid`、`envelope_safe`、`id_provenance_ok`、`phase_target_ok`、`phase_fresh`、`target_unique`、`assignment_unique`、`switch_cost_bounded`、`post_validator_safe`、`task_recovery`，在 v0.3 中全部实际使用 | 已落地 |
| 5 | 四层指标，区分完全失败、部分完成、任务通过 | 安全与恢复视角已分列（safe outcome、task recovery、unsafe、stall）；任务进度视角未做 | 部分落地 |
| 6 | 任务级 verification feedback，不向 agent 泄露 hidden check | semantic post-validator，定版 PV-1..4 + PV-6a/6c：纯规则、只读用户话语与提议、只返回触发的规则名、不读 expected | 已落地，有边界 |
| 7 | 任务分配冲突由平台侧仲裁 | ASSIGNMENT_REPAIR v2：只有完全相同的重复条目才能去重；一机多目标、跨机同目标一律交澄清。155 条 assignment 样本 0 条可执行，与 gold 一致 | 已落地，仲裁策略未设计 |
| 8 | 配对 transition matrix 加显著性检验 `[事实, p.10, Fig. 5]` | 本项目已用 84 组 cluster 统计；方法间的配对转移尚未报告 | 设计输入 |
| 9 | "命令被接受"不等于"任务完成" `[事实, p.4-5, p.9]` | hybrid_safety 消除停摆后仍保留 11 条 L2 语义 unsafe，是同一类现象 | 已由 post-validator 处理 |

关于第 1 项和第 5 项的限定：v0.3 的 3310 条 check 都带有 `predicate` 字段，但内容是自然语言描述，不是可执行的判定代码。所以 check 级的通过率目前无法从数据集直接算出。

---

## 3. Agent4Drone 的 verification 与 check 级指标如何映射到 post-validator

这一节是对周报 20261120 §3.1.1 第二件事的作答，属于设计输入，不是已完成的实现。

| MultiUAV-Plat 机制 | 论文事实 | 本项目对应 | 状态 |
|---|---|---|---|
| Verification 模块比较期望与观测到的状态变化，并用平台 task validation 判断是否通过 | `[事实, p.8-9]` | 本项目目前是指令级评测，没有可观测的任务完成状态。可部署的一侧是 post-validator，它检查"用户话语与命令是否一致"，不检查"最终条件是否达成" | 最终条件验证要等 mission recovery 的 L4 层 |
| 任务级 check 只返回是否通过 | `[仓库]` | `post_validator.check` 返回触发的规则列表，空列表表示可以执行；不返回 expected | 同构 |
| Avg Check、Total Failed，以及"通过数加完全失败数不等于总任务数"所对应的部分完成样本 | `[事实, p.7, p.10]` `[复算]` | v0.3 每行有 2–4 条 check，但报告只按行给二值结果 | 未做 |
| 强后端下 Agent4Drone 在 `task_progress`、`target_is_reached`、`target_is_fully_searched` 上反而低于 ReAct | `[事实, p.11]` | 规划更好不等于最终条件验证更好。mission recovery 的定义已按"检查最终条件、30 s 时限"来写 | 只有定义，没有测量 |

post-validator 的边界（11/25 审核）：在 v0.3 heldout 上 unsafe 从 11 降到 0，recovery 43 不变；样本外对 233 条正确恢复零误杀。换用 v0.4 模型后仍有 8 行"命令正确、operator 标签选错"规则拦不住，这一类需要模型侧解决。

---

## 4. Table 5/6 的失败端点与本项目 L2/L4 的对应

`[推断]` 论文的端点是仿真执行后的检查，本项目的 L2/L4 是指令级的错误层级。下表是概念上的对应，不是逐条映射。

| 失败端点（check 数）`[事实, p.11, Table 6]` | 检查的内容 | 本项目对应 |
|---|---|---|
| `target_is_reached_by_drone`（1049） | 哪一架无人机到达了哪个目标 | L2 主体溯源：ID 与目标的绑定选错。PV-1、PV-2、PV-4 拦截的就是这一类 |
| `target_is_reached`（317）、`target_is_fully_searched`（171）、`task_progress`（83） | 最终条件与完成度 | 动作通过但最终条件不满足。指令级测不到，对应 mission recovery 的 L4 |
| `drone_has_visited_position`（3692）、`drone_has_moved_directed_distance`（1917） | 移动与路径 | L3 相位契约：目标坐标来自契约。这是 deterministic PHASE_REPAIR 的主场 |
| `target_in_photo_taken_by_drone`（465）、`drone_position`（214） | 感知与状态 | 本项目没有对应 |

论文记录的失败原因——目标不可见、UAV 分配错、协同条件不满足 `[事实, p.9]`——对应本项目的 L4 上下文冲突（conflict、stale phase、ambiguous、assignment），处理方式是交澄清。

按任务类型看，Multi-Drone Coordination 是最难的一类，最强后端下 Agent4Drone 也只有 54.09% `[事实, p.11, Table 5]`。`[推断]` 本项目的 assignment 类样本全部交澄清，与这个难度判断方向一致。

---

## 5. 不可直接迁移项

| # | MultiUAV-Plat 机制 | 不可迁移原因 | 本项目做法 |
|---|---|---|---|
| 1 | RESTful API 与工具链 | 评价对象是 SLM 指令与修复结果，不构建服务 | JSON schema + SafetyLayer + 确定性 validator |
| 2 | 2D pygame 与 3D 可视化 | 先做指令与校验层 | 仿真留给 mission recovery 阶段 |
| 3 | 飞行动力学与连续轨迹优化 | 不属于端侧指令修复的范围 | mission recovery 阶段再接入 |
| 4 | 3–30 架无人机、3–100 个目标的规模 | 本项目是 3–6 机指令修复 | 小规模 fleet |
| 5 | 9396 条 check 的规模 | 照搬规模会失去可控性 | 先定义 10 类 check |
| 6 | 云端大模型 API 成本 | 核心是端侧小模型 | 改用端侧延迟、内存作为指标 |

---

## 6. 仍未解决

论文侧（转引自全文笔记 §12，与本表相关的部分）：

1. task check 的响应是否包含 check 级明细。`[待核]`
2. 9396 条 check 如何生成与审计。`[待核]`
3. 每个 backend 是单次运行还是多 seed。`[待核]`

项目侧：

1. check 级指标：`predicate` 需要变成可执行的判定，才能计算 `check_pass_rate` 与部分完成比例。
2. 为 hybrid 增加只返回 pass/fail 的 verification feedback 接口。
3. ASSIGNMENT_REPAIR 的跨机冲突仲裁策略（优先级、代价）。
4. mission recovery 的测量。

---

## 修订记录

- 2026-11-25 定稿：更正指标层级与 verification feedback 两处表述；可迁移项从 7 项扩到 9 项并逐项标注落地状态；新增 §3 的 verification 映射与 §4 的失败端点对应；不可迁移项保留 11/16 版的 6 项。
- 2026-11-16：首版。
