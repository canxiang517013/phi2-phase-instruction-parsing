# Learning to Fly in Seconds：架构/课程对照表（2026-11-04）

> 文献：Jonas Eschmann, Dario Albani, Giuseppe Loianno. "Learning to Fly in Seconds." IEEE Robotics and Automation Letters, 9(7):6336-6343, 2024. DOI: 10.1109/LRA.2024.3396025；arXiv:2311.13081v2。
> 本地 PDF：`external/LearningToFly/paper/learning_to_fly_seconds_arxiv_2311.13081v2.pdf`
> 今日范围：非对称 actor-critic、课程学习；为 11/5 的 RPM/sim-to-real 阅读做铺垫。
> 标注：[事实] 来自论文；[对比] 与本项目 3D MAPPO/PX4 SITRA 的差异；[启示] 可检验做法。

## 1. 非对称 actor-critic

| 维度 | Learning to Fly in Seconds | 本项目 3D MAPPO/PX4 | 差异与启示 |
|---|---|---|---|
| 训练/部署分离 | critic 只在训练期使用，可访问仿真 privileged information；actor 只用可部署观测 [事实，PDF p.2, p.4] | MAPPO 也是 CTDE：centralized critic 用全局状态，actor 用 20 维局部观测 [事实，代码] | 高层结构相似；差异在 privileged 信息的内容和是否显式建模延迟 |
| critic privileged 输入 | critic 看 RPM、随机力/力矩扰动；28 维 `oc={p,R,v,ω,ωm,fr,τr}` [事实，p.4] | critic 用全局状态/leader 与 agent 状态；不含执行器滞后或动作历史 [事实，代码] | 可增加 critic 侧执行器状态/扰动，但部署侧不能泄漏 |
| actor 观测 | `oa={p,R,v,ω,H}`，含动作历史 `H`；18+4NH 维 [事实，p.4] | actor 20 维，无 `action_prev`；11/3 的 action smoothing 引入隐藏状态但未进 obs [事实，代码] | **关键差异**：若保留动作平滑，应把 `action_prev` 加入 obs（20→23）或去掉平滑 |
| 处理部分可观测 | 动作历史 + 观测噪声；电机 delay 0.15s 相当于 5–25 控制步 [事实，p.4] | 执行器 tau=2.0/accel=1.3；未给 actor 延迟历史 [事实] | 学习“延迟下控制”需要历史或前馈；单步观测不够 |
| 控制层级 | 直接输出 motor commands/RPM setpoints（taxonomy level 5.1）[事实，p.2-3] | 速度 setpoint + 速度误差前馈，PX4 内部速度环 [事实] | 它绕过速度环，本项目保留 PX4 低层；不能直接照搬 RPM 结论 |

**启示 1**：非对称 actor-critic 的可借鉴点不是“critic 更大”，而是 **actor 只看可部署量、critic 可看仿真特权量，并用 action history 补偿延迟**。本项目当前最缺的是 action history/执行器状态。

## 2. 课程学习与训练稳定性

| 维度 | Learning to Fly | 本项目 3D | 差异与启示 |
|---|---|---|---|
| 课程对象 | reward 权重从 `Cinit,*` 逐步收紧到 `Ctarget,*`，每 100,000 steps 调整 [事实，p.4] | leader 速度课程 `[(400,6),(1400,8),(2000,10)]`、static episodes、forced start [事实，代码] | 它课程化“惩罚严格度”，本项目课程化“任务/leader 速度”；后者不必然改善控制平滑性 |
| 探索调度 | exploration noise 与 reward 课程同步衰减 [事实，p.4] | PPO 策略噪声由学习得到；无显式探索噪声课程 [事实] | 可测试 entropy/reward 权重课程，而不是只调 leader 速度 |
| 训练效率 | 300k steps / 18s（2020 MacBook Pro）；50 seeds中最差 5 个也能快速学会 [事实，p.5] | 2500 episodes/600 steps，服务器 4090 约 13–16 min/seed；FULL 对延迟敏感 [事实] | 它的 simulator 极快且任务低层；本项目多机编队+高层成功判据更复杂，不能直接比时间 |
| 可靠性 | 50 seeds 稳定；实机取前 10 seeds，不 cherry-pick [事实，p.5-6] | 10 seeds 在无滞后任务上饱和；带滞后时单 seed 已 FULL=0 [事实] | 多 seed 不能修复控制结构缺陷；先做机制/控制器证伪再加 seed |

**启示 2**：课程不应只作用于 leader 速度。可试验 reward-weight curriculum（position/formation/action penalty 逐步收紧），并与 entropy/exploration decay 同步。

## 3. 执行器/动作历史与本项目 11/3 结果的直接对照

| 论文机制 | 作用 | 本项目现状 | 可检验移植 |
|---|---|---|---|
| 一阶电机低通 `tau≈0.15s` | 显式仿真 rotor delay；不建模则无可用的策略 [事实，p.4, p.6] | 已有 `actuator_tau=2.0`、`accel_max=1.3`，但 actor 不知历史 | 增加 `action_prev`/近 N 步动作到 obs |
| action history | 补偿 5–25 步纯延迟；去掉后可靠性和精度明显下降 [事实，p.4, p.6] | 无动作历史；11/3 C 臂加 action smoothing 但状态不可观测，结果更差 | 对照实验：`action_prev in obs` vs `action smoothing` vs 两者都开 |
| 非对称 critic | 训练期看真值扰动，部署期不泄漏 | critic 可看全局，但未看 tau/accel/扰动 | critic 加执行器状态/扰动，actor 不加 |
| 不做 domain randomization 也能 sim2real | 因动力学和 delay 建模准确，实机 Crazyflie 可迁移 [事实，p.7-8] | PX4 SITL 与训练环境仍有速度环差异；FULL=0 | 不应以“无域随机化”为由跳过执行器辨识 |

**启示 3**：11/3 B/C 臂的结果与论文消融方向一致：只加平滑/前馈不等价于解决延迟。下一步最小实验应是 **action history + explicit lag**，不是继续加训练集数。

## 4. Sim-to-real 与评价指标

| 维度 | Learning to Fly | 本项目 | 说明 |
|---|---|---|---|
| 平台 | Crazyflie 27g，开源固件，微控制器实时运行 [事实，p.4, p.8] | 4 机 PX4 SITL/AirSim，后续实机 | 平台、控制频率、动力学均不同 |
| 实验规模 | >300 real flights；10 seeds；位置控制与轨迹跟踪 [事实，p.5-7] | 10 seeds 仿真饱和；SITL 4/4 失败；无实机 | 不能把它的实机成功率映射到本项目 |
| 轨迹跟踪 | Lissajous；fast 情况优于 PID/geometric/INDI 等基线 [事实，p.7] | 编队跟随，FULL 需要每机 retention≥0.80、terminal≤30m | 任务判据更严格，且多机耦合 |
| 局限 | 作者承认设计空间仍未充分探索，主要是单机位置控制 [事实，p.8] | 多机编队+相位 LLM meta-control | 引用时应限定为单机低层控制证据 |

## 5. 对本项目 3D 的 5 条可执行启示

1. **把 `action_prev` 加入 actor obs**：20→23 维，从头训练；这是论文最直接、成本最低的延迟补偿方法。
2. **critic 增加特权执行器状态**：如 `action_prev`、速度指令/实际速度差、tau/accel 状态；部署时不泄漏。
3. **reward-weight curriculum**：对 position/formation/action penalty 从宽松到严格，同步衰减探索噪声；不要只课程化 leader 速度。
4. **显式记录速度饱和/动作裁剪/前馈项**：论文依赖精确动力学和消融定位问题；本项目 11/3 缺这些逐点诊断。
5. **先做 PD/几何控制器基线**：如果在同一 tau/accel 下 PD 能 FULL>0，说明 RL 策略不足；若 PD 也 0，说明任务/阈值/动力学设置过难。

## 6. 不能直接迁移的结论

- “18 秒训练”依赖极快 simulator、单机低层控制、RPM 直控和精确电机模型，不能推广到 4 机 MAPPO 编队。
- “无域随机化可 sim-to-real”不等于 PX4 SITL 可迁移；本项目必须先做执行器辨识和桥接一致。
- 它的轨迹跟踪误差不能与本项目编队误差/FULL 直接比较。

## 7. 证据位置

- 非对称 actor-critic / privileged critic / action history：PDF p.2, p.4
- taxonomy 与 RPM 层级：p.2–3
- reward curriculum / exploration decay：p.4
- 18s/300k steps / 50 seeds：p.5
- ablation（rotor delay/action history/AAC/curriculum）：p.6
- Crazyflie 实机与轨迹跟踪：p.6–7
- 局限与 future work：p.8
