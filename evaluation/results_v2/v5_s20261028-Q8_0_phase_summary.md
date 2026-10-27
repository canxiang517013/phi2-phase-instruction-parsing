# v5_s20261028-Q8_0 · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261028-Q8_0.gguf` | n=200 | 2026-10-26 20:37:47 | 显存 5236MB | 耗时 130.1s

## 六指标总览

- 主指标（按 judge 类型）：**150/200 (75.0%, CI [68.6, 80.5])**
- schema 有效率：195/200 (97.5%, CI [94.3, 98.9])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=646 p95=716 max=868

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 81/200 (40.5%, CI [33.9, 47.4]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 198/200 (99.0%, CI [96.4, 99.7]) |
| ty | 199/200 (99.5%, CI [97.2, 99.9]) |
| tz | 152/200 (76.0%, CI [69.6, 81.4]) |

- 坐标 MAE-x: 0.300 m (bootstrap 95% CI [0.000, 0.750], n=200)
- 坐标 MAE-y: 0.075 m (bootstrap 95% CI [0.000, 0.225], n=200)
- 坐标 MAE-z: 1.355 m (bootstrap 95% CI [0.980, 1.790], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 38/40 (95.0%, CI [83.5, 98.6]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 26/40 (65.0%, CI [49.5, 77.9]) | 40/40 | 0 |
| RECON | 40 | 35/40 (87.5%, CI [73.9, 94.5]) | 40/40 | 0 |
| RECONFIGURE | 40 | 11/40 (27.5%, CI [16.1, 42.8]) | 35/40 | 0 |

## 失败样例（前 12 / 50）

- **P-013** [ASSEMBLE/ood] target-z: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 15.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-024** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-10.0, 0.0, 5.0]}`
- **P-030** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`
- **P-036** [RECONFIGURE/in] target-z: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [-12.0, 0.0, 5.0]}`
- **P-041** [RECONFIGURE/in] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-048** [RECON/in-range-unseen] target-z: `UAV 2 and 3, move.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [107.0, 118.0, 15.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [2, 3], "target": [107.0, 118.0, 5.0]}`
- **P-049** [RECONFIGURE/in] target-z: `Squad, stand by.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-050** [RECONFIGURE/in] target-z: `Team, get clear.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-052** [RECONFIGURE/in] target-z: `All units, execute.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`

