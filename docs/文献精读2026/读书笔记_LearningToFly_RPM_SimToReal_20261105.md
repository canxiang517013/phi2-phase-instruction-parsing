# Learning to Fly in Seconds：RPM 控制 / sim-to-real / 局限（2026-11-05）

> 文献：Jonas Eschmann, Dario Albani, Giuseppe Loianno. "Learning to Fly in Seconds." IEEE Robotics and Automation Letters, 9(7):6336–6343, 2024. DOI: 10.1109/LRA.2024.3396025；arXiv:2311.13081v2。
> 本地 PDF：`external/LearningToFly/paper/learning_to_fly_seconds_arxiv_2311.13081v2.pdf`
> 昨日已读：非对称 actor-critic、课程学习（见 `LearningToFly_架构课程对照表_20261104.md`）。
> 今日范围：RPM 直接控制、sim-to-real 实验与局限；产出 3 条对 3D 前馈/执行器建模的启示。
> 标注：[事实，页码] 来自论文；[对比] 是与本项目 3D MAPPO/PX4 SITL 的差异；[启示] 是可检验行动。

## 1. RPM 控制 vs 速度 setpoint vs 加速度 setpoint

### 1.1 三类接口的因果链

论文把多旋翼控制抽象成从位置到电机命令的层级链：位置 → 速度 → 加速度 → CTBR → SRT → RPM → motor commands。每往下一层，就多一阶积分或一个非线性/域参数变换 [事实，PDF p.2–3]。

| 接口 | 论文中的层级 | 因果链 | 延迟/难点位置 | 与本项目关系 |
|---|---|---|---|---|
| RPM setpoint / motor command | 5.1 | 策略直接给 4 个电机 RPM，经过一阶电机低通后产生推力/力矩 | 电机 `tau≈0.15s`；非线性 thrust/torque 曲线；需要动作历史补偿 | PX4 不直接暴露该层；不能照搬 |
| 加速度 setpoint | level 2 | 位置/速度控制器输出加速度，低层再转姿态/推力 | 需要质量、姿态、推力模型 | 本项目尚未用；PX4 可填 acceleration setpoint 但当前为 NaN |
| 速度 setpoint | level 1 | 外环给速度，PX4 速度环通过姿态/推力追踪 | PX4 速度环滞后、加速度上限、转弯半径 | 本项目当前接口；训练侧用 `tau=2.0`、`accel=1.3` 近似 |

论文策略输出 RPM setpoints，属于 taxonomy 5.1；它绕过经典速度/姿态环，但代价是必须显式建模电机延迟和非线性推力曲线 [事实，p.2–4]。

### 1.2 为什么论文能绕开速度环

- 策略直接输出 `a={ωsp1,ωsp2,ωsp3,ωsp4}` [事实，p.4]；
- 电机被建模为一阶低通，`tau` 取 0.15 s，与厂商 step response 一致 [事实，p.4]；
- actor 观测包含 action history，补偿 5–25 个控制步的纯延迟 [事实，p.4]；
- critic 在训练期看到 RPM、随机力/力矩扰动等特权信息 [事实，p.4]。

因此，"RPM 直控有效"的前提不是 RL 本身，而是：**低层动力学足够准确 + 延迟可观测 + actor 有历史动作**。

### 1.3 PX4 上能否做类似抽象？

[对比] 结论：不能直接等价迁移，但可以借鉴层级思想。

- PX4 SITL/实机通常通过 `TrajectorySetpoint.velocity` 控制速度；当前本项目也是速度 setpoint。
- 若强行绕到 RPM/actuator 层，需要 PX4 firmware、电机辨识、推力曲线和非线性控制权限；这超出当前 SITL 桥接范围。
- 更现实的层次是：
  1. 训练环境保留速度执行器模型 `tau=2.0, accel_max=1.3`；
  2. 策略目标层使用速度误差前馈；
  3. actor 增加 `action_prev`/动作历史，让策略知道执行器状态；
  4. 桥接端继续向 PX4 发速度 setpoint，而不是伪造 RPM 控制。

## 2. sim-to-real 关键因素与实验证据

### 2.1 关键机制

| 因素 | 论文做法 | 作用 |
|---|---|---|
| 显式 rotor delay | 一阶电机低通，`tau≈0.15s` | 不建模 delay 的消融策略完全不可用 [事实，p.4, p.6] |
| action history | actor obs 包含历史控制动作 | 有 delay 但无 history 时可靠性和精度显著下降 [事实，p.4, p.6] |
| asymmetric critic | critic 看 RPM/扰动特权信息，actor 只看可部署观测 | 训练利用仿真真值，部署不泄漏 [事实，p.4] |
| reward curriculum | reward 权重逐步收紧，探索噪声衰减 | 改善样本复杂度和 sim-to-real [事实，p.4] |
| 不依赖 domain randomization | 不做域随机化仍迁移到 Crazyflie | 说明准确动力学/延迟建模比盲目随机化更关键 [事实，p.7–8] |

### 2.2 实验规模与结果

- 300,000 steps / 18 s 训练于 2020 MacBook Pro；50 seeds，最差 5 个也能快速学会 [事实，p.5]。
- 消融包含 300,000 与 3,000,000 steps 两个 checkpoint、10 seeds 实机验证，不 cherry-pick [事实，p.6]。
- 全组件 baseline 在实机位置控制 10/10 成功；去掉 action history 后可靠性下降，在轨迹跟踪中 0/10 [事实，p.6]。
- 实机轨迹跟踪使用 Lissajous 轨迹，fast 情况达到约 3 m/s、0.9g 加速度；该方法在 fast 情况优于 PID/geometric/INDI 与复现 RL baselines [事实，p.7]。
- 作者声明方法可部署到微控制器并满足实时约束 [事实，p.1, p.8]。

### 2.3 可迁移到 4 机/6 机编队的结论

可迁移：

1. 显式建模执行器延迟；
2. 给 actor 动作历史；
3. critic 使用特权执行器状态；
4. 课程作用于 reward/探索，而不只是任务难度；
5. 实机评估不 cherry-pick seeds。

不可直接迁移：

1. 18 s 训练时间：依赖极快单机 simulator 与 RPM 直控；
2. RPM 直控结论：平台和 firmware 权限不同；
3. 单机轨迹误差：不能与多机 FULL/编队误差直接比较；
4. 无域随机化成功：Crazyflie 模型辨识准确，不代表 PX4 SITL/实机可跳过执行器辨识。

## 3. 与本项目 3D 的直接对照

| 论文机制 | 本项目 11/3 结果 | 解释 |
|---|---|---|
| rotor delay 不建模 → 无可用策略 | 3D 原始训练无执行器滞后，SITL 4/4 失败 | 支持显式执行器建模 |
| action history 缺失 → 可靠性下降 | C 臂 action smoothing 引入隐藏状态但 obs 无 `action_prev`，结果不稳定 | 与论文消融方向一致 |
| AAC + privileged critic | MAPPO 有 centralized critic，但无执行器特权状态 | 可扩展 critic 输入 |
| reward curriculum | 目前主要课程化 leader 速度 | 缺少 reward 权重/探索课程 |
| 无域随机化但动力学准确 | PX4 SITL 仍与训练环境有速度环差异 | 不能据此跳过辨识 |

## 4. 正式 3 条对 3D 前馈/执行器建模的启示

### 启示 1：把动作历史放进 actor 观测，而不是只做隐藏平滑

论文证据：actor 观测为 `oa={p,R,v,ω,H}`，`H` 是 action history；有 delay 但去掉 history 的消融可靠性显著下降，轨迹跟踪 0/10 [事实，p.4, p.6]。

本项目动作：

- 将 actor obs 从 20 维扩展为 23 维，加入 `action_prev`；
- 若需要更长历史，先测试 `N=1`，再考虑 `N=3`；
- 从头训练，不能沿用旧 checkpoint；
- 对照臂：
  1. 无历史、无平滑；
  2. `action_prev` 入 obs、无平滑；
  3. `action_prev` 入 obs + action smoothing。

验收：在相同 `tau=2.0, accel=1.3` 下比较 FULL、per-agent retention、terminal error、速度饱和率。

### 启示 2：critic 使用特权执行器状态，actor 只用可部署观测

论文证据：critic 的 privileged obs 是 28 维 `oc={p,R,v,ω,ωm,fr,τr}`，包含 RPM 与扰动力/力矩；actor 不看这些仿真特权量 [事实，p.4]。

本项目动作：

- critic state 可加入：
  - 每机 `action_prev`；
  - `v_target − v_actual`；
  - 执行器模型参数或等效滞后状态；
  - 可选扰动状态。
- actor 不加入不可部署量；
- 部署/评测接口不能泄漏 leader 真值、未来相位或仿真内部状态。

验收：训练收益不能以部署侧泄漏为代价；桥接对拍仍需逐步一致。

### 启示 3：前馈/平滑应加在速度目标层，并配合显式 lag 与逐点诊断；不能用 RPM 直控直接替换 PX4 速度环

论文证据：策略位于 RPM setpoint 层，成功依赖显式电机低通、非线性推力曲线与动作历史 [事实，p.2–4, p.6]。

本项目动作：

- 保留 PX4 velocity setpoint；
- 使用修正后的速度误差前馈：

```text
feedforward_active = formation_complete or leader_moving
v_target = v_actual + 1.5*a*near_scale
           + k_ff*(v_leader - v_actual)
```

- 同时记录：
  - 速度饱和率；
  - 动作裁剪率；
  - 前馈项范数；
  - per-agent retention；
  - terminal max error；
  - 碰撞发生阶段。
- 不再把 RPM 直控或“无域随机化”当作可跳过执行器辨识的理由。

验收：若修公式 + action history 后仍 FULL=0，先跑 PD/几何控制器 100 集判定环境可解性，再决定是否继续 RL。

## 5. 未解释清楚的问题（≥3）

### 问题 1：PX4 acceleration setpoint 是否比 velocity setpoint 更适合我们的延迟补偿？

- 原文位置：论文 taxonomy level 2/5.1，讨论不同控制抽象层 [p.2–3]。
- 当前理解：论文证明低层控制可加速训练，但 PX4 acceleration setpoint 仍会经过姿态/推力映射，不一定减少滞后。
- 待验证：在 PX4 SITL 中做速度阶跃与加速度 setpoint 阶跃对比，实测加速度、延迟与超调。

### 问题 2：动作历史长度 `N` 应该取多少？

- 原文位置：actor obs 为 `18+4*NH`，但论文未给出逐长度消融 [p.4]。
- 当前理解：`N=1` 可暴露上一动作，`N=3` 可能覆盖更长延迟，但增加 obs 维度与样本需求。
- 待验证：本项目 10 Hz 控制下比较 `N=0/1/3`，固定 `tau=2.0`，看 FULL 与 retention。

### 问题 3：Crazyflie 无域随机化迁移结论能否推广到 PX4 SITL？

- 原文位置：结论声明直接迁移到 real-world 且无 domain randomization [p.7–8]。
- 当前理解：其前提是 Crazyflie 动力学与电机延迟建模准确；本项目 PX4 SITL 与训练环境仍有速度环差异。
- 待验证：先做 PX4 执行器辨识与训练/桥接速度轨迹对拍，再决定是否需要域随机化。

### 问题 4：critic 特权信息是否会在多机 MAPPO中造成训练/部署差异？

- 原文位置：asymmetric actor-critic 设计 [p.4]。
- 当前理解：critic 特权只影响价值估计，不影响部署；但若奖励/优势归一化依赖特权状态，可能间接改变策略。
- 待验证：同一 seed 下比较 critic 加/不加执行器特权状态的训练曲线与离线确定性评估。

## 6. 一句话结论

Learning to Fly 的可借鉴核心不是"RL 可以 18 秒学会飞"，而是：**在准确建模执行器延迟的前提下，让 actor 看到可部署的历史动作、让 critic 看到仿真特权状态，并把课程作用在 reward/探索上。**
对本项目，下一步优先级是 `action_prev` 入 obs + critic 特权执行器状态 + 逐点诊断；不能直接照搬 RPM 直控或跳过 PX4 执行器辨识。
