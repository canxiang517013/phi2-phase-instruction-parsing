# 3D 前馈修复后的服务器结果（2026-11-03）

## 代码版本

- `src/common/control_math_3d.py`：前馈改为 following/leader-moving gated 的速度误差形式；
- `src/training/experiment_core_3d.py`：新增 `leader_settle_steps`；leader 到达后可选继续 N 步；
- 服务器环境：RTX 4090，`mappo3d`。

## 结果

### 400 集 A/B/C

| 臂 | 配置 | ACQ | FULL | follow | pair | collision |
|---|---|---:|---:|---:|---:|---:|
| A | legacy，k=0，无平滑 | 0% | 0% | 150.8 m | 74.1 m | 50% |
| B | 修正前馈，k=1，无平滑 | 0% | 0% | 150.8 m | 74.1 m | 50% |
| C | 修正前馈 + action_tau=0.2 | 0% | 0% | — | — | 36% |

A/B 完全相同，因为 leader 未动、前馈被 gate 关闭；400 集在 tau=2.0 下不足以进入跟随。

### 2500 集

| 臂 | ACQ | leader goal | FULL | retention min/mean | follow | pair | terminal max | collision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 旧错误前馈（forced=600） | 92% | 92% | 0% | 14.9% / — | 59.7 m | 28.1 m | — | 81% |
| B gate300（forced=300，无平滑） | 100% | 100% | 0% | **10.2% / 38.2%** | 37.9 m | 35.7 m | 57.4 m | **0%** |
| C gate300（forced=300，有平滑） | 0% | 0% | 0% | 0% | 44.6 m | 28.4 m | 79.7 m | 0% |
| B settle=100 从头训练 | 5% | 5% | 0% | 0.2% / 1.7% | 65.9 m | 25.6 m | 114.0 m | 0% |

B gate300 的 per-agent retention 末 5 集约为 `[0.12, 0.16, 1.00, 0.32]`：只有 1 个 agent 能稳定跟随。用 B gate300 actor 在 `settle=100` 下评估 50 集：FULL=0，follow 25.1 m、pair 24.6 m、collision=0，仍不够 FULL。

## 结论

- 修正公式 + leader-moving gate 消除了 81% 碰撞，并把 ACQ/leader goal 推到 100%；
- 但 FULL 仍为 0：per-agent retention 和 terminal max error 是主瓶颈；
- settle 能改善跟随指标，但当前策略仍过不了阈值；
- 按停止规则，不跑 3 seeds、不接 SITL；下一步转 PD/几何控制器基线或 per-agent 奖励/分配。

## 文件

- `results/3d_feedforward_fix_20261103/armA_legacy/`
- `armB_error_ff/`、`armC_error_ff_smooth/`（400 集）
- `armB_2500_gate300/`、`armC_2500_gate300/`、`armB_2500_settle/`
- `logs/`：各臂日志
