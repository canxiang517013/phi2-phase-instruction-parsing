# MultiUAV-Plat 全文阅读笔记（2026-11-20）

> 阅读范围：论文全文 13 页（Zotero PDF，item `Y5RUB7I3` / attachment `L8TFTLWX`）+ GitHub 仓库 README、`API_AGENT_GUIDE.md`、`API_REFERENCE.md`、`API_DOCUMENTATION.md`、`TASK_TEMPLATE_EDIT_GUIDE.md`。  
> 与前文关系：`读书笔记_MultiUAVPlat_前半_20261116.md` 保留了 11/16 的前半阅读轨迹；本文补齐后半、修正若干表述，并给出全文判断。  
> 证据标注：`[事实, p.X]` 来自论文页码；`[仓库]` 来自 GitHub 文档；`[推断]`/`[复算]` 是本项目分析；`[待核]` 仍需代码或数据核对。

---

## 1. 一句话结论

MultiUAV-Plat 的价值不在“又一个无人机仿真器”，而在把 **LLM agent 的任务规划评价**组织成可执行的三层结构：**Session → Task → Hidden Validation Check**，并用 **AGENT 角色隔离 + 局部感知 + 平台侧自动校验** 把“命令被接受”与“任务真正完成”分开。对 SafePlan-UAV 最直接的可迁移点是：

1. hidden check 与 agent 输入物理分离；
2. Task Pass / Avg Check / Global Check / Total Failed 四层指标（区分“完全失败”“部分完成”“任务通过”）；
3. verification feedback + bounded retry + safe fallback 的闭环；
4. assignment / coverage / patrol 的显式多机校验思路。

---

## 2. 文献信息

| 项 | 内容 |
|---|---|
| 题目 | MultiUAV-Plat: An LLM-Oriented Platform, Benchmark and Framework for Multi-UAV Collaborative Task Planning |
| 作者 | Sheng Zhang, Qinglin Li, Yuechao Zang, Xueqin Huang, Yijia Fu, Cheng Zhu |
| 单位 | National Key Laboratory of Information Systems Engineering, National University of Defense Technology（国防科大） |
| 年份 / 版本 | 2026；arXiv:2606.31073v1 [cs.AI]，2026-06-30 |
| 篇幅 | 13 页（正文 11 页 + 参考文献 2 页） |
| 仓库 | https://github.com/zhangsheng93/MultiUAV-Plat（public，GPL-3.0，默认分支 `main`） |
| 关键词 | multi-UAV collaboration; LLM agents; UAV task planning; benchmark |

`[仓库]` 仓库结构：`server/`（仿真服务器与 REST API）、`controller/`（GUI/session controller）、`view3d/`（Three.js 3D viewer）、`agent4drone/`（Agent4Drone 框架与 agent API service）、`benchmark/`（`benchmark.zip`，约 11.7 MB）、`tutorial/`、`assets/`。默认端口：server `127.0.0.1:8000`，agent API `localhost:18000`，viewer `localhost:5173`。

---

## 3. 研究问题与贡献

### 3.1 研究问题

`[事实, p.1]` 现有 UAV 仿真器（AirSim、Flightmare、gym-pybullet-drones）主要暴露动力学、感知、低层控制；现有 LLM-agent benchmark 又缺少 aerial robotics 的部分可观测、空间覆盖、UAV assignment、多机协同约束。核心问题是：

> 当 LLM agent 只能通过受限 UAV API、局部感知和隐藏任务校验器工作时，如何系统评价它的多无人机协同任务规划能力？

### 3.2 三项贡献

`[事实, p.2]`

1. **MultiUAV-Plat**：轻量、易用、面向 LLM agent 的多无人机仿真平台；RESTful API、agent-facing observation、角色化信息边界、隐藏校验、可选 2D/3D 可视化。
2. **MultiUAV-Plat Benchmark**：75 mission sessions、1500 natural-language tasks、9396 hidden validation checks，覆盖 Target Assignment、Area Search、Area Assignment and Patrol 三族。
3. **Agent4Drone**：任务特定的 LLM agent 框架，把多机行为组织为 memory / observation / task understanding / planning / execution / verification；与 ReAct 做全量配对比较。

`[事实, p.1]` 摘要主结果：Agent4Drone 57.9% task pass、74.6% avg check、72.0% global check；ReAct 30.6%、47.9%、43.1%；total failed task 32.4%→12.9%。

---

## 4. 平台架构

`[事实, p.4-5]` 平台由 **三层 + 一个横切权限机制 + 可选可视化** 构成：

| 层 | 内容 | 关键点 |
|---|---|---|
| Model Layer | Drone、Target、Obstacle、Environment、Session、Task 六个模型 | 前四个具体，后两个抽象；Session 聚合场景并包含一组 Task |
| Control Layer | 实体生命周期、碰撞检测、任务分配冲突仲裁、子任务状态跟踪 | 平台侧负责“逻辑裁决”，不是 agent 自己判断 |
| Service Layer | RESTful API：observation、takeoff、landing、waypoint navigation、sensing、photography、verification feedback | LLM 友好、工具化；每个 agent 有独立 session context |
| Security & Permission | 请求级授权、角色边界（ADMIN > SYSTEM > USER > AGENT） | AGENT 只能看局部感知；不能看全局目标/障碍/hidden validation |
| Visualization（可选） | pygame 2D + 3D 同步视图 | 便于调试与人工检查，不进入 agent 输入 |

`[仓库]` AGENT 默认规则：使用 `X-API-Key` + `X-Agent-ID`；只能访问当前 session、任务、无人机、局部感知、命令历史、task check；不能创建/编辑 session/task/drone，不能调用原始 `/check/*` 评分端点，不能查看 hidden validation tree。

### 4.1 关键设计：命令成功 ≠ 任务成功

`[事实, p.4-5, p.9]` 平台把“API 调用被接受”与“任务通过 hidden checks”分开：API status 不单独计分，只有平台侧 task checker 通过才计 Task Pass。Agent4Drone 的 closed loop 也强调：命令可能被接受但任务仍不完整（距离不够、感知缺失、UAV 选错、覆盖不全、协同失败）。

`[推断]` 这与 SafePlan-UAV 的 `SafetyLayer accepted` vs `task_command_recovery` 完全同构；我们已经在 11/20 的 hybrid 结果中看到同一现象：`hybrid_safety` 消除了停摆，但 11 条通过 SafetyLayer 的 L2 语义错误仍会执行。MultiUAV-Plat 用 hidden checks 把“语义完成”放在平台侧，正是我们缺的 semantic post-validator 的参照。

---

## 5. Benchmark 设计

### 5.1 规模与结构

| 维度 | 数值 |
|---|---:|
| mission sessions | 75 |
| natural-language tasks | 1500 |
| hidden validation checks | 9396 |
| scenario families | 3（Target Assignment、Area Search、Area Assignment and Patrol） |
| 每族 sessions / tasks | 25 / 500 |
| 难度等级 | 5（Easy、Intermediate、Moderate、Hard、Extreme） |
| 每级 sessions / tasks | 5 / 100（5 sessions × 20 tasks） |
| UAV 数 | 3–30 |
| targets | 3–100 |
| obstacles | 6–100 |

`[事实, p.7, Table 2]` 分族 check 数：

| 场景族 | Sessions | Drones | Targets | Obstacles | Tasks | Checks |
|---|---:|---:|---:|---:|---:|---:|
| Area Search | 25 | 3–20 | 3–15 | 6–100 | 500 | 3009 |
| Area Assignment and Patrol | 25 | 5–30 | 3–20 | 6–100 | 500 | 2813 |
| Target Assignment | 25 | 5–30 | 3–100 | 6–100 | 500 | 3574 |
| **Total** | **75** | **3–30** | **3–100** | **6–100** | **1500** | **9396** |

### 5.2 任务执行语义

`[事实, p.6]`

- 每个 session 定义完整场景（UAV、target、obstacle、environment、tasks）。
- session 内 task **顺序执行**；每个 task 单独评分。
- task 之间：battery reset、所有 UAV 强制 landing，但**最终位置保留**，因此前一个 task 会影响后一个 task 的初始位置。
- 评分按 task 独立判定，不要求固定 task 顺序。
- benchmark 分数来自 task-level outcomes，不是必须完成所有 task。

`[推断]` 这是一个容易被忽略的设计：它同时制造了“状态延续”与“任务独立评分”的张力。对我们的 v0.3/v0.4，session 内目前基本是静态单任务；如果要测试 stale phase / context conflict，顺序 task + 位置/电量延续是更真实的压力源，但也会引入 task 间耦合，需要在协议中明确“哪些状态允许继承”。

### 5.3 隐藏校验

`[事实, p.6]`

- 9396 checks，每 task 1–39 个；中位数 4，均值 6.26。
- 21 种 endpoint 类型，覆盖 movement、perception、target、area、state、coordination。
- check 数量与执行/观测/验证步数正相关，但不是轨迹长度的精确度量。
- 校验规则对 agent 隐藏；agent 只能通过平台侧 task check 得到是否通过。

`[仓库]` AGENT 调用 `GET /sessions/current/tasks/{task_id}/check` 后，服务器在通过时置 `is_passed=true`；`is_done` 是操作完成标志，二者不同。`execution_check_apis`、`related_apis`、`commands` 对 AGENT/USER 被 mask（空列表/null）；原始 `/check/*` 端点仅 ADMIN。  
`[待核]` task check 的响应是否返回逐 check 明细，文档只承诺 `is_passed` 与结果级反馈；从 AGENT 文档看，不应假设能看到 hidden check 树。Agent4Drone 的 “verification” 更可能是 **task-level pass/fail + 可观测状态**，不是 check-level 诊断。

### 5.4 难度设计

`[事实, p.6-7]`

- 难度定义在 session 级，反映整体任务世界复杂度；随难度提升，通常 fleet 更大、target 更多、obstacle 更密、任务区域更大。
- task 另有局部 complexity 标签（easy/medium/hard），描述单条指令复杂度，与 session 的 5 级难度不同。
- 论文给出全局范围（3–30 UAV、3–100 targets、6–100 obstacles），但没有给出每个难度级别的精确参数映射。

`[待核]` 5 级难度的逐级 fleet/target/obstacle/area 阈值需要 benchmark JSON 或生成脚本确认；论文正文没有表格化。

---

## 6. 评价指标

`[事实, p.7, Table 3]`

| 指标 | 层级 | 定义 |
|---|---|---|
| Task Pass Rate | Task | 通过 hidden validation 的 task / 总 task |
| Avg. Check Pass Rate | Task | 每个 task 内部 check 通过率的均值（每 task 等权） |
| Total Failed Task Rate | Task | 零 check 通过的 task / 总 task |
| Global Check Pass Rate | Check | 所有 task 的 passed checks / total checks（按 check 数加权） |

`[推断]` 这四个指标解决了一个我们当前报告里的盲点：**binary task recovery 会把“部分完成”与“完全失败”混在一起**。我们的 `safe_outcome / task_recovery / unsafe / stall` 是安全与恢复视角；MultiUAV-Plat 的 `Avg Check / Total Failed` 是任务进度视角。v0.4 可以增加：

- `check_pass_rate`（每条样本 hidden checks 的通过比例）；
- `zero_check_failure`（完全失败）；
- `partial_recovery`（部分 check 通过但 task 未通过）。

这比只报 task recovery 更能解释 hybrid/SLM 的差异。

---

## 7. Agent4Drone 框架

### 7.1 问题形式化

`[事实, p.8]` 每个 task 是部分可观测多 UAV 决策问题：自然语言指令 `T`、agent 可见观测 `O_t`、平台动作集 `A`、隐藏校验函数 `V`。策略：

```
π_θ: (T, O_t, M_t) → (q_t, C_t)
C_t = (c_t^1, ..., c_t^{L_t})
c_t^l = (u_t^l, a_t^l, p_t^l)
q_t ⇒ C_t
(O_{t+1}, M_{t+1}) = Φ(O_t, M_t, C_t, r_t)
```

其中 `q_t` 是高层子任务，`C_t` 是有界 tool chain，`u` 是负责 UAV/组，`a` 是平台动作，`p` 是参数，`r_t` 是执行/验证反馈。

`[推断]` 这与我们的“operator + corrected command”不同层：Agent4Drone 输出的是工具调用序列，我们的 SLM 输出的是单条修复后的结构化命令/动作。二者可以互补：我们的 SafetyLayer 可作为 Agent4Drone 的 action-level guard；Agent4Drone 的 check-level verification 可作为我们的 semantic post-validator 参照。

### 7.2 六个模块

`[事实, p.8-9]`

1. **Observation**：任务描述、UAV 状态、电量、位置、局部感知；观测是主动规划的一部分。
2. **Task Understanding**：意图、候选动作类型、可见对象、空间约束、单机/多机需求。
3. **Memory**：共享 blackboard，记录当前任务、可见环境、UAV 状态与分配、局部感知实体、动作结果、验证结果、重试状态；只含 agent 可访问信息。
4. **Planning**：选 UAV（位置、电量、状态、邻近实体、目标距离、协同收益）；简单任务优先单机；覆盖/巡逻/编队/显式多机才分配多机；短视距规划。
5. **Execution**：把子任务 ground 成有界 tool chain；执行少量动作后重新观测。
6. **Verification**：比较 expected/observed 状态变化；用平台 task validation 反馈判断是否通过；失败则 bounded retry 或 replan。

### 7.3 失败处理

`[事实, p.9]`

- 命令失败或验证不通过：先刷新可见状态，不假设失败原因。
- 多次尝试无改善：记录失败原因（target 不可见、移动不足、电量低、UAV 分配错、协同条件不满足）。
- 高不确定性：优先安全 fallback（hover、return home、land），而不是继续无控制探索。

`[推断]` 这正是我们 deterministic pipeline 的 escalation/fallback 的同构思想；差别是 Agent4Drone 的 fallback 是 agent 自主策略，我们的 fallback 是规则层强制。我们的 SafetyLayer 更可审计，Agent4Drone 更灵活。

---

## 8. 实验设置与主结果

### 8.1 设置

`[事实, p.9-10]`

- 全量 benchmark：75 sessions / 1500 tasks / 9396 checks。
- AGENT 角色：可看 task description、UAV state、command feedback、local perception；不可看 hidden validation specs、global targets/obstacles、scenario-authoring APIs。
- 每个 task 由平台侧 checker 评分；API status 不单独计分。
- 对比：ReAct（generic observe-reason-act）vs Agent4Drone（六模块闭环）。
- 后端：doubao-2-pro、qwen3.5、deepseek-v4-pro、deepseek-v4-flash（不同方法覆盖不全，见下）。

### 8.2 Table 4 全量结果

`[事实, p.10, Table 4]`

| Method | Backend | Passed | Total Failed | Task Pass | Avg Check | Global Check | Total Failed Rate |
|---|---|---:|---:|---:|---:|---:|---:|
| ReAct | doubao-2-pro | 459 | 486 | 30.60% | 47.91% | 43.15% | 32.40% |
| ReAct | qwen3.5 | 629 | 333 | 41.93% | 59.42% | 56.29% | 22.20% |
| ReAct | deepseek-v4-pro | 954 | 118 | 63.60% | 79.72% | 73.09% | 7.87% |
| Agent4Drone | doubao-2-pro | 869 | 194 | 57.93% | 74.58% | 71.96% | 12.93% |
| Agent4Drone | deepseek-v4-flash | 1044 | 102 | 69.60% | 83.40% | 80.76% | 6.80% |
| Agent4Drone | deepseek-v4-pro | 1054 | 93 | 70.27% | 84.86% | 82.82% | 6.20% |

注意 `Passed + Total Failed ≠ 1500`：剩余任务是“部分 check 通过但 task 未通过”。例如 doubao ReAct：459 + 486 = 945，剩下 555 条是 partial；Agent4Drone doubao：869 + 194 = 1063，剩下 437 条 partial。`[复算]`

### 8.3 配对 transition 与显著性（复算）

`[事实, p.10, Fig. 5]` 配对 transition：

| Backend | Both pass | ReAct pass → Agent fail | ReAct fail → Agent pass | Both fail |
|---|---:|---:|---:|---:|
| doubao-2-pro | 428 | 31 | 441 | 600 |
| deepseek-v4-pro | 843 | 111 | 211 | 335 |

`[复算]` 用 transition 矩阵做 McNemar 精确检验与配对差异 95% CI（论文未报告）：

| Backend | 通过率差 | 95% CI | McNemar p |
|---|---:|---|---:|
| doubao-2-pro | +27.33 pp | [24.85, 29.81] pp | 6.11e-94 |
| deepseek-v4-pro | +6.67 pp | [4.35, 8.99] pp | 2.69e-8 |

`[推断]` 同配 doubao 的提升巨大且显著；同配 ds-pro 的提升小得多但仍显著。说明方法收益与 backend 能力强烈交互：弱 backend 上 Agent4Drone 的结构化收益更大，强 backend 上 ReAct 自身已经很强，框架增益收窄。

### 8.4 分场景族

`[事实, p.11, Fig. 7]`

| 场景族 | doubao ReAct | doubao Agent | ds-pro ReAct | ds-pro Agent | qwen ReAct | ds-flash Agent |
|---|---:|---:|---:|---:|---:|---:|
| Area Search | 37.0 | 69.4 | 74.8 | 79.8 | 49.4 | 79.0 |
| Area Assignment and Patrol | 28.2 | 59.6 | 69.8 | 75.0 | 39.2 | 71.0 |
| Target Assignment | 26.6 | 44.8 | 46.2 | 56.0 | 37.2 | 58.8 |

`[事实, p.11]` Target Assignment 始终最难；强 backend 能提升但无法消除 target pairing / verification 的困难。

### 8.5 分任务类型

`[事实, p.11, Table 5]`

| Category | Tasks | doubao ReAct | doubao Agent | ds-pro ReAct | ds-pro Agent |
|---|---:|---:|---:|---:|---:|
| Basic Operations | 146 | 79.45 | 93.84 | 86.99 | 97.95 |
| Navigation | 339 | 31.56 | 64.60 | 61.95 | 74.63 |
| Search | 396 | 23.74 | 53.79 | 69.70 | 70.20 |
| Multi-Drone Coordination | 514 | 17.12 | 39.88 | 48.05 | 54.09 |
| Delivery | 73 | 47.95 | 91.78 | 86.30 | 97.26 |
| Communication | 32 | 59.38 | 87.50 | 96.88 | 96.88 |

`[推断]` 最大增益集中在 navigation-heavy / formation-heavy 模板（Fleet Coordinated Takeoff、Formation with five UAVs、Flight Marathon Navigation、Fly Several Waypoints、Complex Obstacle Course Navigation）；multi-drone coordination 仍是最难类别（ds-pro Agent 仅 54.09%）。

### 8.6 Endpoint 级失败分析

`[事实, p.11, Table 6]`

| Endpoint | Checks | doubao ReAct | doubao Agent | ds-pro ReAct | ds-pro Agent |
|---|---:|---:|---:|---:|---:|
| drone_has_moved_directed_distance | 1917 | 48.83 | 90.14 | 77.99 | 98.85 |
| drone_has_visited_position | 3692 | 39.52 | 69.07 | 73.10 | 80.55 |
| target_is_reached_by_drone | 1049 | 31.17 | 51.38 | 66.35 | 65.40 |
| target_in_photo_taken_by_drone | 465 | 14.62 | 37.20 | 40.00 | 51.61 |
| drone_position | 214 | 23.83 | 56.07 | 49.07 | 69.63 |
| task_progress | 83 | 21.69 | 10.84 | 77.11 | 50.60 |
| target_is_reached | 317 | 54.57 | 65.93 | 93.38 | 84.54 |
| target_is_fully_searched | 171 | 15.79 | 63.16 | 85.38 | 80.12 |

`[事实, p.11]` 稳定增益在 movement/route-following；剩余瓶颈在 target grounding、final progress checks、target completion。ds-pro 下 Agent4Drone 在 `task_progress`、`target_is_reached`、`target_is_fully_searched` 上反而低于 ReAct；`task_progress` 只出现 83 次，需谨慎解读。

`[推断]` 这是一个很值得学的“负结果”：更强的规划框架可能提高移动/覆盖，却让“最终条件验证”变差（过早声称完成、目标定位偏差）。我们的 hybrid 也有类似风险：SLM 提议可能让“动作更像对”但“最终任务条件不满足”。因此 semantic post-validator 必须检查最终条件，而不是只看中间动作。

### 8.7 成本

`[事实, p.10]` deepseek-v4-pro 全量运行：约 CNY 400（≈USD 60），>35K requests，约 15M output tokens、90M cache-miss input tokens、2B cache-hit input tokens。

`[推断]` 这是云端大模型 API 的成本量级；我们的端侧 0.5B SLM 不能直接比较成本，但可以借鉴其“按 task / request / token 记录成本”的报告方式。

---

## 9. 论文的强项与弱点（批判性评价）

### 9.1 强项

1. **评价对象选得准**：不是“LLM 能不能说”，而是“agent 能否通过受限 API 完成 hidden-check 定义的任务”。`[事实, p.1-2]`
2. **信息隔离彻底**：AGENT 角色、局部感知、hidden fields mask、原始 `/check/*` 仅 ADMIN；这比“prompt 里不放答案”更强。`[事实, p.5; 仓库]`
3. **指标分层**：Task Pass / Avg Check / Global Check / Total Failed，把“完全失败”和“部分完成”分开。`[事实, p.7]`
4. **配对比较设计**：同一 backend 下 ReAct vs Agent4Drone 的 transition matrix，比只报两个平均值更有信息量。`[事实, p.10]`
5. **开源与可复现意识**：GitHub、API 文档、tutorial、release binaries、benchmark zip。`[仓库]`

### 9.2 弱点 / 需要追问

1. **没有显式 Limitations 章节**：未来工作只提 richer dynamics、target localization、ablation、broader backends；没有系统讨论 benchmark 生成偏差、check 可靠性、backend 版本漂移。`[事实, p.11-12]`
2. **没有 Agent4Drone 模块消融**：六模块中哪个贡献最大、memory/verification 是否必要，论文没有回答。`[事实, p.11]` 这是我们可以补的空白。
3. **统计报告不足**：论文只报点估计，没有 CI/显著性/多 seed；我们用 transition matrix 复算了 McNemar，但论文本身没有。`[复算]`
4. **backend 覆盖不均**：qwen3.5 与 deepseek-v4-flash 只有单方法结果，不能做配对比较；同配只有 doubao 与 ds-pro。`[事实, p.10, Table 4]`
5. **任务生成与 check 可靠性**：benchmark 由模板系统生成，9396 checks 的生成/人工审计/一致性没有报告；hidden check 是否可能被“部分动作”误判，论文没有误差分析。`[推断]` `[待核]`
6. **顺序 task 的状态耦合**：battery reset + forced landing + positions retained，使 task 间不完全独立；论文说“task 独立评分”，但没有量化前序 task 对后续 task 的影响。`[事实, p.6]` `[推断]`
7. **verification feedback 的粒度**：AGENT 文档只承诺 task-level check / `is_passed`；Agent4Drone 的 verification 是否能拿到 check-level 诊断，论文没有说清。`[仓库]` `[待核]`
8. **“first” claim**：论文称首个 LLM-agent-oriented 多 UAV 仿真+benchmark 平台；Table 1 的对比支持其定位，但 aerial benchmark 已有若干（AirCopBench、MM-UAVBench、UAVBench、α³-Bench 等），“first” 应理解为“首个 executable + hidden validator + partial obs 的组合”，不是“首个 aerial LLM benchmark”。`[推断]`
9. **成本/规模不可直接迁移**：1500 tasks × 云端 API，35K requests；端侧 SLM 的评价协议需要重新设计成本指标。`[推断]`

---

## 10. 与 SafePlan-UAV 的对照

### 10.1 概念映射

| MultiUAV-Plat | SafePlan-UAV | 差异 |
|---|---|---|
| Session | `session_context` | 我们是静态指令会话；他们是多 task 顺序执行 |
| Task | `task_context` / repair sample | 我们是单条指令修复；他们是任务规划+执行 |
| Hidden validation check | `hidden_checks` + `evaluation_context` | 我们的 check 存于数据；他们平台侧隐藏 |
| AGENT role / local perception | `observable_context` | 我们尚未实现角色化 API 隔离 |
| Task Pass | `task_command_recovery` | 我们 binary；他们 task-level |
| Avg Check / Global Check | 尚未实现 | 我们缺 check-level partial credit |
| Total Failed | 我们的 stall/zero-safe？ | 概念不同：他们是零 check 通过；我们是无安全结局 |
| Verification feedback | post-validator / task judge | 我们用 expected（oracle）；他们用 hidden checks |
| Safe fallback | FALLBACK_HOLD / clarification | 我们规则强制；他们 agent 自主 |

### 10.2 可直接迁移到 v0.4 的 5 件事

1. **check-level 指标**：为每条样本计算 `check_pass_rate`、`zero_check_failure`、`partial_recovery`，与 binary `task_recovery` 并列报告。`[推断]`
2. **AGENT-style 输入隔离测试**：在 SFT/评测 prompt 构建处加断言：不得出现 `expected`、`evaluation_context`、`hidden_checks`、`task_type`、`scenario_family`；v0.4 已做后者，前者已有 forbidden keys。`[推断]`
3. **verification feedback 接口**：在我们的 pipeline 中增加一个“只返回 pass/fail（或结构化 progress）、不返回 expected”的接口，让 hybrid 的 escalation 能利用它，而不是依赖 oracle task judge。这是 11/23 semantic post-validator 的直接设计参照。`[推断]`
4. **顺序 session 状态**：v0.4 可增加 2–3 个 task 的 session，保留位置/电量，测试 stale phase / context conflict 在状态延续下的表现；但要明确 task 间状态继承规则。`[推断]`
5. **assignment/coverage 检查**：借用 `duplicate assignment`、`switch cost`、`target_is_fully_searched` 的组织方式，把我们的 assignment 样本从“单条 invalid”扩展到“多 task 连续分配”。`[推断]`

### 10.3 不应直接迁移

- RESTful server / GUI / 3D viewer：我们评价 SLM 输出，不构建完整仿真平台。
- 3–30 UAV / 3–100 targets 的规模：我们当前 3–6 机；规模扩大会改变任务语义与延迟。
- 云端大模型 API 成本：我们的核心是端侧 0.5B；成本指标应改为端侧延迟/内存/能量。
- 9396 hidden checks 的绝对数量：我们应学组织方式，不复制规模。

---

## 11. 对前半笔记的更正与补充

| 前半笔记表述 | 全文核对后的修正 |
|---|---|
| “平台分为四个部分：Model/Control/Service/Security” | 更准确是“三层（Model/Control/Service）+ 横切 Security & Permission + 可选 Visualization”；Security 不是并列的第四层 |
| “三类场景族 × 25 sessions × 5 难度等级” | 每族 25 sessions = 5 难度 × 5 seeded sessions；每 session 20 tasks；总 75 sessions / 1500 tasks |
| “Table 4 给出主要结果”（只列 4 行） | 完整 Table 4 有 6 行：ReAct qwen3.5 / ds-pro，Agent doubao / ds-flash / ds-pro；qwen 与 ds-flash 无配对 |
| “完整 ds-pro 运行约 15M output tokens、>35K requests、400 元” | 补充：90M cache-miss input tokens、2B cache-hit input tokens；成本为作者报告 |
| “verification feedback API 请求/响应需核对” | `[仓库]` AGENT 可调 `GET /sessions/current/tasks/{task_id}/check`，通过时 `is_passed=true`；`is_done` 与 `is_passed` 不同；原始 `/check/*` 仅 ADMIN；hidden fields 对 AGENT mask |
| “GitHub 仓库结构未能读取” | 已读取：`server/`、`controller/`、`view3d/`、`agent4drone/`、`benchmark/`、`tutorial/`、`assets/`；benchmark 为 `benchmark.zip`（约 11.7 MB） |
| “21 种 endpoint 类型” | 论文说 benchmark 使用 21 种 endpoint 类型；仓库 API_REFERENCE 列出的 `/check/*` 端点更多（30+），说明 21 是 benchmark 实际使用的子集；`[待核]` 具体映射需 benchmark JSON |

---

## 12. 仍未解决的问题（更新版）

1. **task check 响应粒度**：AGENT 是否能拿到 check-level 明细，还是只有 `is_passed`？文档只明确后者；需读 server 代码或实测。`[待核]`
2. **5 级难度的逐级参数映射**：论文只给全局范围；需 benchmark JSON / 生成脚本。`[待核]`
3. **9396 checks 的生成与审计**：模板系统如何保证 check 语义正确、无重复、无漏检？是否人工审计？`[待核]`
4. **单次运行 vs 多 seed**：论文未说明每个 backend 是否只跑一次；transition matrix 像单次全量结果。`[待核]`
5. **Agent4Drone 模块消融**：六模块各自贡献未报告。`[事实, p.11]`
6. **顺序 task 的状态耦合**：positions retained 对后续 task 的影响未量化。`[推断]`
7. **backend 版本漂移**：doubao-2-pro / qwen3.5 / deepseek-v4-pro/flash 的 API 版本、日期、温度、max tokens 未在论文中给出；影响复现。`[待核]`
8. **benchmark 数据许可**：仓库 GPL-3.0 覆盖代码；benchmark.zip 的数据许可需确认。`[待核]`
9. **成本可比性**：400 元是单次全量运行；是否包含失败重试/多次调用？需看代码。`[待核]`

---

## 13. 对本项目下一步的具体行动

| 优先级 | 行动 | 与论文的对应 |
|---|---|---|
| P0 | semantic post-validator：用 hidden-check 风格规则检查最终条件，而不是 expected | Task Pass vs API status；Verification 模块 |
| P0 | 报告增加 check-level 指标：`check_pass_rate`、`zero_check_failure`、`partial_recovery` | Avg Check / Total Failed |
| P1 | v0.4 prompt 隔离测试扩展到 `expected/evaluation_context/hidden_checks`，并记录 AGENT-visible 字段清单 | AGENT role / hidden field mask |
| P1 | 为 hybrid 增加“pass/fail-only verification feedback”，不泄露 expected | task check endpoint / is_passed |
| P1 | 设计 2–3 task 的顺序 session，测试 stale/context 状态延续 | session 内 task 顺序执行、positions retained |
| P2 | 把 assignment 样本扩展到 duplicate target / switch cost / coverage 的连续任务 | assignment conflict arbitration、target_is_fully_searched |
| P2 | 在论文 related work 中把 MultiUAV-Plat 定位为“executable + hidden validator + partial obs 的 multi-UAV benchmark”，避免与 QA benchmark 混淆 | Table 1 对比 |

---

## 14. 结论

MultiUAV-Plat 是一篇“评价协议论文”大于“仿真器论文”的工作。它最重要的贡献不是 3D 可视化或 REST API，而是把 LLM agent 的评价拆成 **可执行任务、隐藏校验、角色化观测、分层指标** 四件事，并用 1500 tasks / 9396 checks 证明了这套协议可以区分 ReAct 与结构化 agent（doubao 同配 +27.33 pp，McNemar p≈6e-94；ds-pro 同配 +6.67 pp，p≈2.7e-8）。

对 SafePlan-UAV 的直接启示是：我们已经有 SafetyLayer 和 task judge，但缺少 **check-level partial credit** 与 **不泄露 expected 的 verification feedback**；hybrid_safety 的 11 条 L2 语义 unsafe 正是“动作通过、最终条件不满足”的同类问题。v0.4 应把 semantic post-validator 作为下一优先级，并把 MultiUAV-Plat 的 hidden-check 组织方式作为设计参照，而不是照搬其平台规模或云端 API 成本。
