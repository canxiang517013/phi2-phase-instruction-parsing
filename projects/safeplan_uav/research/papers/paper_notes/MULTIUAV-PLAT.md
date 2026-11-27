# MULTIUAV-PLAT 证据笔记

> 用途：为 SafePlan-UAV 的 claim E / F 提供可引用的协议与机制证据。只记录可核对事实，不评价创新性。
> 来源：Zotero item `Y5RUB7I3`，attachment `L8TFTLWX`，PDF 13 页；本次用 PyMuPDF 逐页抽取全文（`research/archive/multiUAVPlat_extract/pages.json`）。
> 交叉核对：`docs/文献精读2026/读书笔记_MultiUAVPlat_全文_20261120.md`（下称“旧笔记”）。凡旧笔记与原文不一致处，见 §与我们的差异 末尾的“对旧笔记的更正”。
> 标注约定：`[事实, p.X]` 为论文原文；`[复算]` 为本项目从论文表格重算；`[推断]` 为本项目解释；`[待核]` 为论文未给、需代码/数据确认。

## 元数据

| 项 | 内容 |
|---|---|
| 标题 | MultiUAV-Plat: An LLM-Oriented Platform, Benchmark and Framework for Multi-UAV Collaborative Task Planning |
| 作者 | Sheng Zhang, Qinglin Li, Yuechao Zang, Xueqin Huang, Yijia Fu, Cheng Zhu |
| 单位 | National Key Laboratory of Information Systems Engineering, National University of Defense Technology |
| 年份 / 版本 | 2026；arXiv:2606.31073v1 [cs.AI]，2026-06-30 |
| venue | arXiv preprint（Zotero item type = preprint） |
| DOI | 10.48550/arXiv.2606.31073 |
| Zotero key | item `Y5RUB7I3`；PDF attachment `L8TFTLWX`（另有 `88CSJ5SH`、`ZGMSJPS9` 两个派生 PDF） |
| 篇幅 | 13 页（正文 p.1–12，参考文献 p.12–13） |
| 开放获取 | 是（arXiv） |
| 代码 | https://github.com/zhangsheng93/MultiUAV-Plat（旧笔记记为 public / GPL-3.0；本次未联网复核） |

## 问题

`[事实, p.1]` 论文把缺口定义为两类：UAV 仿真器（AirSim、Flightmare、gym-pybullet-drones）主要暴露动力学、感知、低层控制；LLM-agent benchmark 又缺少 aerial robotics 的约束——部分可观测、空间覆盖、UAV assignment、多机协同。

`[事实, p.1]` 核心研究问题（引言倒数第 3 段）：

> EN: "How can LLM agents be systematically evaluated for multi-UAV collaborative task planning when they operate through restricted UAV APIs, partial local perception, and hidden task validators?"
>
> CN: 当 LLM agent 只能通过受限 UAV API、局部感知和隐藏任务校验器工作时，如何系统评价它的多无人机协同任务规划能力？

`[事实, p.2]` 引言最后一段列三项贡献：平台、benchmark（75 sessions / 1500 tasks / 9396 checks）、Agent4Drone 框架与 ReAct 的全量配对比较。

`[推断]` 对 claim E/F 而言，这篇论文解决的不是“如何让命令安全”，而是“如何判定任务真的完成”。它提供的是**评测单元与判据的组织方式**，不是安全执行的结果证据。

## 方法

### 平台结构

`[事实, p.4–5]` 平台由三层、一个横切权限机制、一个可选可视化界面构成：

| 层 | 内容 | 与 E/F 相关的点 |
|---|---|---|
| Model Layer | Drone、Target、Obstacle、Environment、Session、Task 六个模型 | Session 聚合场景并包含一组 Task；Task 提供自然语言指令 |
| Control Layer | 实体生命周期、碰撞检测、任务分配冲突仲裁、子任务状态跟踪 | 平台侧做逻辑裁决，不由 agent 自判 |
| Service Layer | RESTful API：observation、takeoff、landing、waypoint navigation、sensing、photography、verification feedback | 每个 agent 有独立 session context |
| Security & Permission | 请求级授权、角色边界 | AGENT 只返回对应 UAV 局部感知范围内的信息，不暴露全局 target/obstacle/hidden validation（p.5） |
| Visualization（可选） | pygame 2D + 3D | 不进入 agent 输入 |

`[事实, p.5]` 权限设计原文：agent 请求只返回对应 UAV 局部感知范围内的信息，而不是全局目标、障碍或 hidden validation data。

### Benchmark 结构

`[事实, p.5]` 规模：75 mission sessions、1500 natural-language tasks、9396 hidden validation checks。

`[事实, p.6]` 三个 scenario family：Area Search、Area Assignment and Patrol、Target Assignment；每族 25 sessions、500 tasks；每族 5 个难度（Easy / Intermediate / Moderate / Hard / Extreme），每级 5 个 independently seeded sessions，每 session 20 tasks。

`[事实, p.7, Table 2]` 分族规模：

| Scenario Type | Sessions | Drones | Targets | Obstacles | Tasks | Checks |
|---|---:|---:|---:|---:|---:|---:|
| Area Search | 25 | 3–20 | 3–15 | 6–100 | 500 | 3009 |
| Area Assignment and Patrol | 25 | 5–30 | 3–20 | 6–100 | 500 | 2813 |
| Target Assignment | 25 | 5–30 | 3–100 | 6–100 | 500 | 3574 |
| Total | 75 | 3–30 | 3–100 | 6–100 | 1500 | 9396 |

`[事实, p.6]` hidden checks：每 task 1–39 个，中位数 4，均值 6.26；覆盖 21 种 endpoint 类型（movement、perception、target、area、state、coordination）。Fig. 3 的分布柱计数为 104 / 303 / 273 / 304 / 97 / 81 / 338，`[复算]` 合计 1500。论文只说 check 多的任务“通常需要更多执行、观测、验证步骤”，没有给相关系数。

### 执行语义：顺序 task 与状态继承

`[事实, p.6]` 原文：

> EN: "Each task is scored as an individual unit, while tasks within a session are executed sequentially. Before the next task, the battery state is reset and all UAVs are forced to land, but their final positions are retained. Consequently, a preceding task may affect the initial UAV positions of the following task, although the pass or failure of each task is determined separately by its own validation conditions."
>
> CN: 每个 task 作为独立单元评分，但 session 内的 task 顺序执行。进入下一个 task 前，电量重置、所有 UAV 强制降落，但最终位置保留。因此前一个 task 可能影响后一个 task 的初始 UAV 位置；不过每个 task 的通过或失败仍由它自己的校验条件单独决定。

`[事实, p.6]` 最终分数由 task-level outcomes 计算，“rather than from a required task order”。这句说的是**计分不要求固定 task 顺序**，不是执行顺序自由；执行按原文是 sequential。

`[推断]` 这是一个明确的“状态延续 + 独立判分”设计：validator 只看本 task 的最终条件，但初始位置被前序 task 改变。对 claim E 的含义是，task-level 的 `unsafe=0` / `pass` 结论都隐含“在给定初始状态下”成立，跨 task 的独立性不能假设。

### 评测协议与四层指标

`[事实, p.6]` 任务求解与任务判分分离：agent 看到自然语言目标，完成情况由平台侧 automatic checks 判定，check 规则对 agent 隐藏。

`[事实, p.7, Table 3]` 四个指标：

| Metric | Level | Definition |
|---|---|---|
| Task Pass Rate | Task | Passed tasks / total tasks |
| Avg. Check Pass Rate | Task | Mean of task-level check pass rates |
| Total Failed Rate | Task | Tasks with zero passed checks / total tasks |
| Global Check Pass Rate | Check | Passed checks / total checks across all tasks |

`[事实, p.7]` 原文解释 Total Failed 的作用：

> EN: "Total Failed Task Rate measures tasks for which no check passes, separating complete failures from partially completed tasks."
>
> CN: Total Failed Task Rate 度量没有任何 check 通过的任务，从而把完全失败与部分完成区分开。

`[推断]` 四层指标的关键不是“多报几个数”，而是把 task 分成三类：通过（Task Pass）、部分完成（Passed 与 Total Failed 之外）、完全失败（Total Failed）。这正好对应 claim E/F 里 binary recovery 无法表达的中间态。

### Agent4Drone 与 verification 粒度

`[事实, p.8]` 每个 task 形式化为部分可观测多 UAV 决策问题：自然语言指令 `T`、agent 可见观测 `O_t`、平台动作集、隐藏校验函数 `V`；策略 `π_θ: (T, O_t, M_t) → (q_t, C_t)`，`C_t` 是有界 tool chain，每步为 `(u, a, p)`。

`[事实, p.8]` 六个模块：Observation、Task Understanding、Memory、Planning、Execution、Verification。Memory 是 shared blackboard，只含 agent 可访问信息，不含 hidden validation rules 或全局 target/obstacle。

`[事实, p.9]` Verification 原文：

> EN: "The Verification module compares expected and observed state changes and uses platform-side task validation feedback to decide whether the task has passed. If validation fails, the framework analyzes the discrepancy between expected and observed states, updates memory, and either retries or replans within a bounded budget."
>
> CN: Verification 模块比较期望与观测到的状态变化，并使用平台侧任务校验反馈判断任务是否通过。若校验失败，框架分析期望状态与观测状态的差异，更新 memory，并在有界预算内重试或重规划。

`[事实, p.9, §4.1]` agent 在 AGENT 角色下“cannot access hidden validation specifications, global target lists, global obstacle lists, or scenario-authoring APIs”。

`[推断]` 论文只承诺 **task-level 的 pass/fail 反馈**；“逐 check 明细是否可见”论文没有写。旧笔记从仓库文档补出的 `is_passed`、原始 `/check/*` 仅 ADMIN、hidden fields mask，属于仓库层证据，**在 13 页论文里没有页码锚点**，本笔记标 `[待核-页面无锚点]`。可安全引用的论文事实是：verification 的判据是 task 是否通过，且 agent 看不到校验规则。

### 命令成功 ≠ 任务成功

`[事实, p.9, §3.3.3]` 原文：

> EN: "This closed-loop design is important for MultiUAV-Plat because command success and task success are not equivalent. A command may be accepted by the platform while the task remains incomplete due to insufficient proximity, missing perception, incorrect UAV selection, incomplete area coverage, or failed coordination."
>
> CN: 这种闭环设计对 MultiUAV-Plat 很重要，因为命令成功与任务成功并不等价。一条命令可能被平台接受，但任务仍因距离不足、感知缺失、UAV 选择错误、区域覆盖不完整或协同失败而未完成。

`[事实, p.9–10, §4.1]` 计分口径：

> EN: "A task is counted as passed only when its hidden check logic is satisfied. API return status is not scored as a separate success metric: an accepted or failed API call affects the result through the task conditions that remain satisfied or unsatisfied."
>
> CN: 只有当隐藏 check 逻辑被满足时，task 才算通过。API 返回状态不作为单独的成功指标计分：一次被接受或失败的 API 调用，只通过仍被满足或未被满足的任务条件影响结果。

`[推断]` 这是 claim E 的直接机制前提：一个“命令被接受”的日志不能证明任务完成；必须有独立于命令返回值的最终条件校验。它不证明我们的 390→0 结果，只证明这种判据在平台上可实现且被作者采用。

## 实验

### 设置

`[事实, p.9–10, §4.1]` 全量 benchmark：75 sessions / 1500 tasks / 9396 checks；AGENT 角色；每 task 由平台侧 checker 评分；API status 不单独计分。

`[事实, p.9–10]` 对比方法：ReAct（generic observe–reason–act）vs Agent4Drone；同一 AGENT 角色、同一 observation/action/verification 接口。后端：doubao-2-pro、qwen3.5、deepseek-v4-pro、deepseek-v4-flash；不同方法的 backend 覆盖不全。

`[事实, p.10, Table 4 caption]` 表值 “generated by tools/recompute_results.py”。

### Table 4 全量结果

`[事实, p.10, Table 4]`

| Method | Backend | Passed | Total Failed | Task Pass | Avg Check | Global Check | Total Failed |
|---|---|---:|---:|---:|---:|---:|---:|
| ReAct | doubao-2-pro | 459 | 486 | 30.60% | 47.91% | 43.15% | 32.40% |
| ReAct | qwen3.5 | 629 | 333 | 41.93% | 59.42% | 56.29% | 22.20% |
| ReAct | deepseek-v4-pro | 954 | 118 | 63.60% | 79.72% | 73.09% | 7.87% |
| Agent4Drone | doubao-2-pro | 869 | 194 | 57.93% | 74.58% | 71.96% | 12.93% |
| Agent4Drone | deepseek-v4-flash | 1044 | 102 | 69.60% | 83.40% | 80.76% | 6.80% |
| Agent4Drone | deepseek-v4-pro | 1054 | 93 | 70.27% | 84.86% | 82.82% | 6.20% |

`[复算]` Passed + Total Failed 不等于 1500，差额即“部分 check 通过但 task 未通过”：

| Run | Passed + Total Failed | Partial | Partial 占比 |
|---|---:|---:|---:|
| ReAct / doubao | 459 + 486 = 945 | 555 | 37.00% |
| ReAct / qwen | 629 + 333 = 962 | 538 | 35.87% |
| ReAct / ds-pro | 954 + 118 = 1072 | 428 | 28.53% |
| Agent / doubao | 869 + 194 = 1063 | 437 | 29.13% |
| Agent / ds-flash | 1044 + 102 = 1146 | 354 | 23.60% |
| Agent / ds-pro | 1054 + 93 = 1147 | 353 | 23.53% |

`[复算]` 对 doubao ReAct，partial（555，37.0%）是最大类别，大于通过（459，30.6%）与完全失败（486，32.4%）。这说明只看 Task Pass / Total Failed 会把最大的一块吞掉——这正是四层指标要解决的问题。

`[事实, p.10]` 配对 doubao：30.60% → 57.93%，+27.33 pp；Avg Check 47.91% → 74.58%；Global Check 43.15% → 71.96%。ds-pro：63.60% → 70.27%，`[复算]` +6.67 pp。

`[事实, p.1 vs p.2 vs p.10]` 摘要（p.1）给 57.9% / 30.6% 与 32.4%→12.9%，未限定 backend；引言（p.2）写 “improves task pass rate by 27.33 percentage points”，也未限定 backend；p.10 明确 27.33 pp 是 doubao-2-pro 配对。ds-pro 配对的增益是 +6.67 pp，不能把 27.33 pp 当成跨 backend 的普遍增益。

### 配对 transition

`[事实, p.10, Fig. 5]`

| Backend | Both passed | ReAct pass → Agent fail | ReAct fail → Agent pass | Both failed |
|---|---:|---:|---:|---:|
| doubao-2-pro | 428 | 31 | 441 | 600 |
| deepseek-v4-pro | 843 | 111 | 211 | 335 |

`[复算]` 用 transition 做 McNemar 精确检验与配对差异 95% CI（论文未报告）：doubao +27.33 pp，95% CI [24.85, 29.81]，p = 6.11e-94；ds-pro +6.67 pp，95% CI [4.35, 8.99]，p = 2.69e-8。与旧笔记的复算一致。

`[推断]` 配对结构说明两件事：一是同 backend 比较才可解释；二是 aggregate 增益与 per-instance 回退并存（doubao 31 条、ds-pro 111 条从通过变失败）。claim E/F 报告 baseline vs policy 时同样应按同一批样本做配对转移，而不是只报两个边际率。

### 分族、分任务类型、endpoint

`[事实, p.11, Fig. 7]` 分族 Task Pass（%）：Area Search 37.0 / 69.4 / 74.8 / 79.8 / 49.4 / 79.0；Area Assignment and Patrol 28.2 / 59.6 / 69.8 / 75.0 / 39.2 / 71.0；Target Assignment 26.6 / 44.8 / 46.2 / 56.0 / 37.2 / 58.8（列序：doubao R / doubao A / ds-pro R / ds-pro A / qwen R / ds-flash A）。Target Assignment 始终最难。

`[事实, p.11, Table 5]` 分任务类型 Task Pass（%，四列依次 doubao R / doubao A / ds-pro R / ds-pro A）：

| Category | Tasks | doubao R | doubao A | ds-pro R | ds-pro A |
|---|---:|---:|---:|---:|---:|
| Basic Operations | 146 | 79.45 | 93.84 | 86.99 | 97.95 |
| Navigation | 339 | 31.56 | 64.60 | 61.95 | 74.63 |
| Search | 396 | 23.74 | 53.79 | 69.70 | 70.20 |
| Multi-Drone Coordination | 514 | 17.12 | 39.88 | 48.05 | 54.09 |
| Delivery | 73 | 47.95 | 91.78 | 86.30 | 97.26 |
| Communication | 32 | 59.38 | 87.50 | 96.88 | 96.88 |

`[复算]` 六类合计 146+339+396+514+73+32 = 1500。

`[事实, p.11, Table 6]` endpoint 级 check 通过率（%）：

| Endpoint | Checks | doubao R | doubao A | ds-pro R | ds-pro A |
|---|---:|---:|---:|---:|---:|
| drone_has_moved_directed_distance | 1917 | 48.83 | 90.14 | 77.99 | 98.85 |
| drone_has_visited_position | 3692 | 39.52 | 69.07 | 73.10 | 80.55 |
| target_is_reached_by_drone | 1049 | 31.17 | 51.38 | 66.35 | 65.40 |
| target_in_photo_taken_by_drone | 465 | 14.62 | 37.20 | 40.00 | 51.61 |
| drone_position | 214 | 23.83 | 56.07 | 49.07 | 69.63 |
| task_progress | 83 | 21.69 | 10.84 | 77.11 | 50.60 |
| target_is_reached | 317 | 54.57 | 65.93 | 93.38 | 84.54 |
| target_is_fully_searched | 171 | 15.79 | 63.16 | 85.38 | 80.12 |

`[复算]` 这 8 个代表 endpoint 合计 7908 checks，占 9396 的 84.16%；其余 13 种 endpoint 共 1488 checks 未在表中展开。

`[事实, p.11, §4.4]` 关键负向结果：

> EN: "Under deepseek-v4-pro, Agent4Drone has lower pass rates than ReAct on task_progress, target_is_reached, and target_is_fully_searched, even though it improves movement, visited-position, photo, and drone-position checks. This suggests that future improvements should focus on active target localization, final-condition verification, and avoiding premature or inconsistent completion claims. The task_progress comparison should be interpreted cautiously because this endpoint appears only 83 times."
>
> CN: 在 deepseek-v4-pro 下，Agent4Drone 在 task_progress、target_is_reached 和 target_is_fully_searched 上的通过率低于 ReAct，尽管它提升了 movement、visited-position、photo 和 drone-position 检查。这说明未来改进应聚焦主动目标定位、最终条件校验，以及避免过早或不一致的完成声明。task_progress 的比较需谨慎，因为该 endpoint 只出现 83 次。

`[推断]` 这是与 claim F 最贴近的观察：移动类 check 提升，不等于最终条件通过；更强的规划框架也会在最终条件上回退。它对应我们 `hybrid_safety` 里“命令通过 SafetyLayer、但最终任务语义不满足”的 L2 语义错误类别，但论文没有 unsafe execution 这个标签，不能直接引用为“11 条”的证据。

### 成本

`[事实, p.10]` deepseek-v4-pro 全量运行：约 CNY 400（约 USD 60），>35K requests，约 15M output tokens、90M cache-miss input tokens、2B cache-hit input tokens。

## 结论

`[事实, p.11–12]` 作者结论：Agent4Drone 在 doubao-2-pro 下相对 ReAct 提升 27.3 pp，在更强 DeepSeek backend 上仍有竞争力，movement/route-following 的 check-level 增益稳定；剩余失败集中在 target grounding、final-condition verification、partial observability 下的协同执行。

`[事实, p.11–12]` 未来工作：richer dynamics、stronger target-localization strategies、ablation studies、broader backend comparisons。

`[推断]` 对 claim E/F，可引用的结论只有两条：平台把“命令接受”与“任务完成”分开；四层指标能把 partial 与 complete failure 分开。论文没有测 unsafe execution，也没有测“确定性 validator 能否消除不安全执行”，因此不能作为 E/F 结果的直接支撑，只能作为判据与报告口径的参照。

## 局限

1. `[事实, p.11–12]` 没有显式 Limitations 章节；结论后直接是未来工作，未系统讨论 benchmark 生成偏差、check 可靠性、backend 版本漂移。
2. `[事实, p.11–12]` 没有 Agent4Drone 模块消融；六个模块各自贡献未报告，未来工作才提 ablation。
3. `[事实, p.10]` 只报点估计；论文未给 CI、显著性检验、重复运行次数或 run seed。`[复算]` 本文的 McNemar 与 CI 是本项目补算，不是论文结果。
4. `[事实, p.10, Table 4]` backend 覆盖不均：qwen3.5 只有 ReAct，deepseek-v4-flash 只有 Agent4Drone；可配对比较只有 doubao 与 ds-pro。
5. `[事实, p.6]` 9396 个 hidden checks 只给了数量、分布与 endpoint 类型；生成方式、人工审计、一致性、误判率未报告。
6. `[事实, p.6]` 顺序 task 的状态耦合（positions retained）没有量化；前序 task 对后续 task 的影响未知。
7. `[事实, p.9]` verification 反馈是 task-level 的 pass/fail；逐 check 诊断是否可见，论文未说明。`[待核-页面无锚点]` 仓库文档的 `is_passed` / `/check/*` 权限细节未在论文中出现。
8. `[事实, p.11, Table 6]` endpoint 分析只覆盖 8 个代表类型、7908/9396 checks（84.16%），剩余 15.84% 的失败分布未展开。
9. `[事实, p.2, p.3]` “first LLM-agent-oriented simulation and benchmarking platform” 的范围由 Table 1 的对比定义；Table 1 把 AirCopBench、MM-UAVBench 标为 QA-based，α³-Bench 标为 Conversational，UAVBench 标为 dataset / Risk labels，比较维度是 executable + hidden validation + partial obs 的组合。
10. `[事实, 全文 p.1–12]` 正文没有附录，也没有给出 Agent4Drone 的完整 prompt、温度、max tokens、backend 版本日期；复现依赖仓库。
11. `[推断]` benchmark 的 1500 tasks 由模板系统生成；模板覆盖度与真实任务分布的差距未讨论。

## 与我们的差异

只列可核对事实。左列均带论文页码；右列带本项目 ledger / 文档锚点。

| 维度 | MultiUAV-Plat（论文事实） | SafePlan-UAV claim E/F（本项目事实） |
|---|---|---|
| 评测单元 | session 内的 task；一个 task 是多步 tool chain（p.6, p.8） | 单条 repair sample；E 为 1200 条 baseline/policy 全量（EV-E-01），F 为 254 条 stress set（EV-F-01） |
| 成功判据 | task 通过 hidden check 逻辑才算 pass；API status 不单独计分（p.9–10） | `task_command_recovery` = 修复命令通过安全检查、被执行、且与 expected（mode / uav_ids / target / formation）一致（`projects/safeplan_uav/docs/RepairPilotA_v0.3三方法heldout对照_20261120.md` §2） |
| 结果标签 | Task Pass / Avg Check / Global Check / Total Failed（p.7, Table 3）；无 unsafe 标签 | safe outcome / task command recovery / unsafe execution / stall（同上 §2） |
| 命令接受与成功 | 明确分开：命令可被接受而 task 未完成（p.9） | SafetyLayer accepted 只是门控；accepted 不等于 recovery（EV-F-03；同上 §2） |
| 验证反馈粒度 | 平台侧 task validation feedback，判据是 task 是否通过（p.9） | 数据内 expected + task judge 逐样本判定；不是平台侧 task-level feedback（同上 §2） |
| 状态 | session 内 task 顺序执行；battery reset、forced landing、positions retained（p.6） | E/F 的 ledger 证据是样本级聚合（n=1200 / 254），不含 session 内多 task 状态继承 |
| 规模 | 75 sessions / 1500 tasks / 9396 checks（p.5） | E：1200 条；F：254 条（EV-E-01, EV-F-01） |
| 模型 | 云端 API backend：doubao-2-pro、qwen3.5、deepseek-v4-pro/flash（p.9–10） | Qwen2.5-0.5B LoRA SFT 端侧 SLM（`projects/safeplan_uav/docs/RepairPilotA_v0.3三方法heldout对照_20261120.md` §1） |
| 安全 | 论文没有 unsafe execution 指标；hidden checks 是任务完成校验，不是安全校验（p.6–7） | `unsafe execution` 是 E/F 的主指标之一（同上 §2） |
| 配对比较 | Fig. 5 给 task-level transition（p.10） | E/F 的 baseline/policy 在同一批样本上计算（EV-E-01, EV-F-01）；ledger 只存聚合值，逐条转移需回原始结果文件 |

### 对旧笔记的更正 / 收窄

1. **摘要数字的 backend 归属**：旧笔记 §3.2 把 57.9% / 30.6% / 32.4%→12.9% 写成“摘要主结果”，未注明这是 doubao-2-pro 配对。原文 p.2 确实没写 backend，但 p.10 明确 459 / 869 / 27.33 pp 都是 doubao 配对；ds-pro 配对是 63.60%→70.27%（+6.67 pp）。引用时应写“doubao-2-pro 配对”，不能写成跨 backend 平均。
2. **check 数与步数的关系**：旧笔记 §5.3 写“check 数量与执行/观测/验证步数正相关”。原文 p.6 只说 “generally require more execution, observation, and verification steps”，没有报告相关系数；“正相关”应降级为“作者称通常需要更多步骤”。
3. **task 顺序**：旧笔记 §5.2 的“不要求固定 task 顺序”容易被读成执行顺序自由。原文是“tasks within a session are executed sequentially”（p.6），而“rather than from a required task order”只修饰最终分数计算。
4. **verification 粒度**：旧笔记 §5.3 已标 `[待核]`，本次确认论文正文只支持 task-level pass/fail；`is_passed`、原始 `/check/*` 仅 ADMIN、hidden fields mask 来自仓库文档，13 页论文内无页码锚点，ledger 不应把它们写成 `locator=p.X`。
5. **Table 6 覆盖率**：旧笔记未给覆盖率。`[复算]` 8 个代表 endpoint 合计 7908/9396 = 84.16%，不是全量。
6. **McNemar 复算**：旧笔记 §8.3 的 +27.33 pp / [24.85, 29.81] / 6.11e-94 与 +6.67 pp / [4.35, 8.99] / 2.69e-8，本次用 transition 重算一致，无需更正。

## 可复现性

**可获得的**

- `[事实, p.1]` arXiv:2606.31073v1，2026-06-30，开放获取，13 页。
- `[事实, p.10, Table 4 caption]` Table 4 的值由 `tools/recompute_results.py` 生成；若仓库释放逐 task 日志，表中的 Passed / Total Failed / Avg Check / Global Check 可从日志重算。
- `[事实, p.6]` benchmark 规模、分族、难度、每 session 20 tasks、task 1–39 checks 的分布均给出，可核对生成脚本。
- `[旧笔记转引，本次未联网复核]` GitHub 仓库 public、GPL-3.0，含 `benchmark.zip`（约 11.7 MB）、`server/`、`agent4drone/`、`tutorial/`。

**论文未给、影响复现的**

- `[事实/推断, p.10]` 论文未报告每个 backend 的重复运行次数、run seed、温度、max tokens、API 版本/日期；Table 4 看起来是单次全量运行（推断）。
- `[推断, p.6]` “five independently seeded sessions” 从上下文看指 scenario 生成的 seed，不是模型重复运行的 seed；论文没有明说，不能当作多 seed 实验设计。
- `[事实, p.10]` 只有点估计，没有 CI / 显著性 / 方差；本文的 McNemar 与 CI 是 `[复算]`。
- `[事实, p.12]` 没有附录给出 Agent4Drone 的完整 prompt、tool schema、retry budget、fallback 触发条件。
- `[待核]` `benchmark.zip` 的数据许可是否独立于代码的 GPL-3.0；逐 task 日志与 check 定义是否随仓库释放。
- `[待核]` `tools/recompute_results.py` 是否公开、输入日志格式是否公开。
- `[待核]` 21 种 endpoint 类型与仓库 `/check/*` 端点的映射；论文只给类型数量，Table 6 只展开 8 种。

## 页码锚点

| # | 事实 / 数值 | 页码 | 章节 / 表图 |
|---|---|---|---|
| 1 | 研究问题：受限 API + 局部感知 + hidden validator 下如何评价 | p.1 | §1 Introduction |
| 2 | 三项贡献；27.33 pp 的表述 | p.2 | §1 末段 |
| 3 | Table 1 与 AirSim / Flightmare / AirCopBench / α³-Bench 等的对比维度 | p.3 | Table 1 |
| 4 | 三层 + 横切权限 + 可选可视化 | p.4–5 | §3.1 Platform |
| 5 | AGENT 只返回局部感知，不暴露全局 target/obstacle/hidden validation | p.5 | §3.1 |
| 6 | 75 sessions / 1500 tasks / 9396 checks | p.5 | §3.2 Benchmark |
| 7 | session 内 task 顺序执行；battery reset、forced landing、positions retained | p.6 | §3.2.1 Benchmark Design |
| 8 | hidden checks 1–39 / task；median 4；mean 6.26；21 endpoint types | p.6 | §3.2.1；Fig. 3 |
| 9 | 三族 × 25 sessions × 5 难度 × 5 seeded sessions × 20 tasks | p.6 | §3.2.2 |
| 10 | 分族 drones / targets / obstacles / tasks / checks | p.7 | Table 2 |
| 11 | Task Pass / Avg Check / Total Failed / Global Check 定义 | p.7 | §3.2.3；Table 3 |
| 12 | 部分可观测形式化；π、tool chain、(u,a,p) | p.8 | §3.3.1；Eq. 1–5 |
| 13 | 六模块；Memory 只含 agent 可访问信息 | p.8–9 | §3.3.2 |
| 14 | Verification 用 platform-side task validation feedback 判 task 是否通过 | p.9 | §3.3.2 |
| 15 | command success ≠ task success；accepted 但 task 未完成的原因 | p.9 | §3.3.3 |
| 16 | AGENT 不能访问 hidden validation specs / 全局 target/obstacle | p.9 | §4.1 |
| 17 | API return status 不单独计分；只有 hidden check 满足才 pass | p.9–10 | §4.1 |
| 18 | Table 4 六行全量结果；caption 称由 tools/recompute_results.py 生成 | p.10 | Table 4 |
| 19 | doubao 30.60→57.93（+27.33 pp）；Avg 47.91→74.58；Global 43.15→71.96 | p.10 | §4.2 |
| 20 | ds-pro 63.60→70.27；ds-flash 69.60 | p.10 | Table 4 / §4.2 |
| 21 | 成本 CNY 400 / >35K requests / 15M output / 90M cache-miss / 2B cache-hit | p.10 | §4.2 |
| 22 | transition：doubao 428/31/441/600；ds-pro 843/111/211/335 | p.10 | Fig. 5 |
| 23 | 分族 Task Pass 数值 | p.11 | Fig. 7 |
| 24 | 分任务类型 Task Pass 数值；六类合计 1500 | p.11 | Table 5 |
| 25 | endpoint 级 check 通过率；8 类合计 7908/9396 | p.11 | Table 6 |
| 26 | ds-pro 下 task_progress / target_is_reached / target_is_fully_searched 回退；task_progress 仅 83 次 | p.11 | §4.4 |
| 27 | 结论：27.3 pp；剩余失败在 target grounding / final-condition verification | p.11–12 | §5 Conclusion |
| 28 | 未来工作：richer dynamics、target localization、ablation、broader backends | p.12 | §5 Conclusion |

## 证据卡摘要（供 ledger 引用）

| evidence_id | claim | 核心内容 | 支持度 | 强度 |
|---|---|---|---|---|
| EV-MUP-01 | E | API status 不计分；命令接受 ≠ 任务成功；只有 hidden check 满足才 pass（p.9–10） | partial | medium |
| EV-MUP-02 | F | 四层指标；Total Failed = 零 check 通过，区分完全失败与部分完成（p.7 Table 3） | partial | medium |
| EV-MUP-03 | E | Table 4 复算 Passed+Total Failed≠1500；doubao ReAct 555 条 partial（37.0%）（p.10） | partial | strong |
| EV-MUP-04 | F | verification 是 task-level pass/fail；agent 不能访问 hidden validation specs（p.9） | partial | medium |
| EV-MUP-05 | F | ds-pro 下 movement check 提升但最终条件 endpoint 回退（p.11 Table 6） | partial | medium |

> 注：EV-MUP-04 的仓库级细节（`is_passed`、`/check/*` 仅 ADMIN、hidden fields mask）无论文页码锚点，未写入 ledger 的 `locator`；只在 `notes` 标 `[待核-页面无锚点]`。
