# 3D 前馈/平滑 probe（2026-11-03）

## 目的

验证 `v_target = v + 1.5*a*near_scale + k_ff*leader_vel` 加动作一阶低通/速率限制后，
1-seed baseline 是否能把 `FULL100` 从 0 推高。只作为机制 gate，不作显著性结论。

## 固定配置

- seed 21，baseline，episode_len 600；
- `actuator_tau=2.0`、`actuator_accel_max=1.3`；
- `feedforward_gain=1.0`、`action_tau=0.2`、`max_action_delta=0.5`。

## 结果

### 400 集快速 probe

配置：`episodes=400`、`curriculum_static_episodes=100`、`curriculum_forced_start_step=200`。

| 指标 | 数值 |
|---|---:|
| ACQ100 | 0.0% |
| FULL100 | 0.0% |
| SAFE100 | 0.0% |
| follow error | 302.90 m |
| pair error | 41.38 m |
| collision rate | 35.0% |
| 耗时 | 773.5 s |

未通过，按预注册规则扩到 2500 集。

### 2500 集诊断 probe

配置：`episodes=2500`、`curriculum_static_episodes=400`、`curriculum_forced_start_step=600`。

本地跑到 ep≈2000 后按用户要求停止，改到服务器 RTX 4090 重跑。

服务器结果（2500 集，seed 21）：

| 指标 | 数值 |
|---|---:|
| ACQ100 | 92.0% |
| FULL100 | **0.0%** |
| SAFE100 | 0.0% |
| follow error | 59.74 m |
| pair error | 28.15 m |
| follow retention | 14.88% |
| collision rate | 81.0% |
| 耗时 | 944.4 s |

仍未通过；回传结果在 `results/3d_feedforward_20261103_server_20261103/`。

## 文件

- `probe400/summary_metrics.json`、`probe400/baseline_seed21/results.json`
- `probe2500/summary_metrics.json`、`probe2500/baseline_seed21/results.json`
- 日志：`03_日志/feedforward_probe400_*.log`、`03_日志/feedforward_probe2500_*.log`

## 解释边界

- 400/2500 都是单 seed，不能用于显著性；
- 2500 通过只说明“机制 gate 通过”，11/4 才做 3 seeds `[21,618,2024]`；
- 2500 仍为 0 则记录负结果，不进入 3 seeds。
