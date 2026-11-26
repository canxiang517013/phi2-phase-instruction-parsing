# Learning to Fly：3 条 3D 前馈/执行器建模启示定稿（2026-11-06）

依据：`读书笔记_LearningToFly_RPM_SimToReal_20261105.md`；论文 arXiv:2311.13081v2。

## 启示 1：把动作历史放进 actor 观测，而不是只做隐藏平滑

**证据**：actor 观测含 action history `H`；有 rotor delay 但去掉 history 的消融可靠性显著下降，轨迹跟踪 0/10（PDF p.4, p.6）。

**本项目动作**：

- actor obs 从 20 维扩展到 23 维，加入 `action_prev`；
- 若需要更长历史，再测试 N=3；
- 必须从头训练，不能沿用旧 checkpoint；
- 与 action smoothing 分臂对照。

**验收**：同 `tau=2.0, accel_max=1.3` 下比较 FULL、per-agent retention、terminal error、速度饱和率。

## 启示 2：critic 使用特权执行器状态，actor 只用可部署观测

**证据**：critic privileged obs 为 `{p,R,v,ω,ωm,fr,τr}`，包含 RPM 与扰动；actor 不看仿真特权量（PDF p.4）。

**本项目动作**：

- critic state 可加入：
  - 每机 `action_prev`；
  - `v_target − v_actual`；
  - 执行器模型参数或等效滞后状态；
  - 可选扰动状态；
- actor 不加入不可部署量；
- 部署/评测接口不得泄漏 leader 真值、未来相位或仿真内部状态。

**验收**：训练收益不能以部署侧泄漏为代价；训练/桥接对拍仍需逐步一致。

## 启示 3：前馈/平滑放在速度目标层，配合显式 lag 与逐点诊断；不能照搬 RPM 直控

**证据**：论文策略位于 RPM setpoint 层，依赖显式电机低通、非线性推力曲线与 action history（PDF p.2–4, p.6）。PX4 本项目当前只能稳定使用 velocity setpoint。

**本项目动作**：

```text
feedforward_active = formation_complete or leader_moving
v_target = v_actual + 1.5*a*near_scale
           + k_ff*(v_leader - v_actual)
```

同时记录：

- 速度饱和率；
- 动作裁剪率；
- 前馈项范数；
- per-agent retention；
- terminal max error；
- 碰撞发生阶段。

**验收**：若公式修正 + action history 后仍 FULL=0，先跑 PD/几何控制器 100 集判定环境可解性，再决定是否继续 RL；不得以“无域随机化”为由跳过 PX4 执行器辨识。
