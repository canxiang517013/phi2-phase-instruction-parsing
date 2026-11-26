# 服务器 3D 前馈/平滑 2500 集结果（2026-11-03）

- 主机：实验室 RTX 4090 24GB
- 环境：`mappo3d`（torch 2.5.1+cu121）
- 代码包：`server_pkg_3d_feedforward_20261103.zip`
- 配置：baseline，seed 21，2500 episodes，episode_len 600；
  `actuator_tau=2.0`、`actuator_accel_max=1.3`；
  `feedforward_gain=1.0`、`action_tau=0.2`、`max_action_delta=0.5`；
  `curriculum_static_episodes=400`、`curriculum_forced_start_step=600`。

## 结果

| 指标 | 数值 |
|---|---:|
| ACQ100 | 92.0% |
| FULL100 | **0.0%** |
| SAFE100 | 0.0% |
| follow error | 59.74 m |
| pair error | 28.15 m |
| follow retention | 14.88% |
| collision rate | 81.0% |
| mean collisions | 29.8 |
| 训练耗时 | 944.4 s（约 15.7 min） |

## 结论

2500 集仍未通过 FULL100>0 的机制 gate。ACQ 升到 92%，但跟随保持率仅 14.9%、碰撞率 81%，说明前馈+平滑能帮助集结但不能维持跟随。11/4 的 3-seed 不启动；若要继续，先做“仅前馈/仅平滑/两者全开”的最小消融。

## 文件

- `results/3d_feedforward_20261103/probe2500/`：完整结果、图表、checkpoint
- `logs/probe2500_*.log`：训练日志
- `3d_feedforward_results_20261103.tar.gz`：服务器原始回传包
- `MANIFEST.sha256`：36 个回传文件的 SHA-256 清单（校验通过）
