# v5_s20261027-Q4_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261027-Q4_K_M.gguf` | n=200 | 2026-10-26 20:35:24 | 显存 4139MB | 耗时 109.0s

## 六指标总览

- 主指标（按 judge 类型）：**105/200 (52.5%, CI [45.6, 59.3])**
- schema 有效率：200/200 (100.0%, CI [98.1, 100.0])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=546 p95=600 max=758

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 69/200 (34.5%, CI [28.3, 41.3]) |
| ids | 194/200 (97.0%, CI [93.6, 98.6]) |
| tx | 180/200 (90.0%, CI [85.1, 93.4]) |
| ty | 184/200 (92.0%, CI [87.4, 95.0]) |
| tz | 106/200 (53.0%, CI [46.1, 59.8]) |

- 坐标 MAE-x: 2.335 m (bootstrap 95% CI [1.125, 3.930], n=200)
- 坐标 MAE-y: 0.825 m (bootstrap 95% CI [0.475, 1.225], n=200)
- 坐标 MAE-z: 3.520 m (bootstrap 95% CI [2.950, 4.150], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 17/40 (42.5%, CI [28.5, 57.8]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 8/40 (20.0%, CI [10.5, 34.8]) | 40/40 | 0 |
| RECON | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 0/40 (0.0%, CI [0.0, 8.8]) | 40/40 | 0 |

## 失败样例（前 12 / 95）

- **P-003** [ASSEMBLE/ood] target-z: `All units, change formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0, 5.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0, 15.0]}`
- **P-006** [ASSEMBLE/ood] target-z: `UAV 1, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 15.0]}`
- **P-008** [OBSTACLE_AVOID/seen] target-z: `UAV 3 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [20.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "target": [20.0, 0.0, 5.0]}`
- **P-013** [ASSEMBLE/ood] target-z: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 15.0]}`
- **P-015** [OBSTACLE_AVOID/seen] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [15.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [15.0, 0.0, 5.0]}`
- **P-017** [ASSEMBLE/ood] target-z: `UAV 1, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 15.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-024** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-x: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [10.0, 0.0, 5.0]}`
- **P-026** [RECONFIGURE/in] target-x: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [5.0, 5.0, 15.0]}`
- **P-030** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`
- **P-031** [OBSTACLE_AVOID/seen] target-z: `UAV 1 and 2, tighten up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [25.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2], "target": [25.0, 0.0, 5.0]}`

