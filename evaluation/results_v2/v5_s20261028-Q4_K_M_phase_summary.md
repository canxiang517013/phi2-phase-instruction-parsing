# v5_s20261028-Q4_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261028-Q4_K_M.gguf` | n=200 | 2026-10-26 20:39:48 | 显存 4130MB | 耗时 118.2s

## 六指标总览

- 主指标（按 judge 类型）：**143/200 (71.5%, CI [64.9, 77.3])**
- schema 有效率：196/200 (98.0%, CI [95.0, 99.2])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=591 p95=663 max=727

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 82/200 (41.0%, CI [34.4, 47.9]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 198/200 (99.0%, CI [96.4, 99.7]) |
| ty | 199/200 (99.5%, CI [97.2, 99.9]) |
| tz | 143/200 (71.5%, CI [64.9, 77.3]) |

- 坐标 MAE-x: 0.300 m (bootstrap 95% CI [0.000, 0.750], n=200)
- 坐标 MAE-y: 0.075 m (bootstrap 95% CI [0.000, 0.225], n=200)
- 坐标 MAE-z: 1.715 m (bootstrap 95% CI [1.270, 2.195], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 38/40 (95.0%, CI [83.5, 98.6]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 26/40 (65.0%, CI [49.5, 77.9]) | 40/40 | 0 |
| RECON | 40 | 30/40 (75.0%, CI [59.8, 85.8]) | 40/40 | 0 |
| RECONFIGURE | 40 | 9/40 (22.5%, CI [12.3, 37.5]) | 36/40 | 0 |

## 失败样例（前 12 / 57）

- **P-018** [RECON/seen] target-z: `Everyone, hold.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 15.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 5.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-024** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-10.0, 0.0, 5.0]}`
- **P-026** [RECONFIGURE/in] target-z: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-030** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`
- **P-033** [RECON/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [280.0, 90.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [280.0, 90.0, 5.0]}`
- **P-036** [RECONFIGURE/in] target-z: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [-12.0, 0.0, 5.0]}`
- **P-041** [RECONFIGURE/in] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-049** [RECONFIGURE/in] target-z: `Squad, stand by.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-050** [RECONFIGURE/in] target-z: `Team, get clear.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`

