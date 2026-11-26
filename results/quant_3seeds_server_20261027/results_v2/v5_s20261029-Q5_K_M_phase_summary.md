# v5_s20261029-Q5_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261029-Q5_K_M.gguf` | n=200 | 2026-10-27 12:02:59 | 显存 3966MB | 耗时 35.9s

## 六指标总览

- 主指标（按 judge 类型）：**138/200 (69.0%, CI [62.3, 75.0])**
- schema 有效率：192/200 (96.0%, CI [92.3, 98.0])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=174 p95=191 max=590

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 75/200 (37.5%, CI [31.1, 44.4]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 189/200 (94.5%, CI [90.4, 96.9]) |
| ty | 200/200 (100.0%, CI [98.1, 100.0]) |
| tz | 147/200 (73.5%, CI [67.0, 79.1]) |

- 坐标 MAE-x: 3.310 m (bootstrap 95% CI [1.390, 5.810], n=200)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=200)
- 坐标 MAE-z: 1.225 m (bootstrap 95% CI [0.890, 1.600], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 37/40 (92.5%, CI [80.1, 97.4]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 21/40 (52.5%, CI [37.5, 67.1]) | 40/40 | 0 |
| RECON | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 0/40 (0.0%, CI [0.0, 8.8]) | 32/40 | 0 |

## 失败样例（前 12 / 62）

- **P-010** [ASSEMBLE/ood] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 15.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-024** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-x: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [10.0, 0.0, 5.0]}`
- **P-026** [RECONFIGURE/in] target-z: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-030** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`
- **P-031** [OBSTACLE_AVOID/seen] target-z: `UAV 1 and 2, tighten up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [25.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2], "target": [25.0, 0.0, 5.0]}`
- **P-036** [RECONFIGURE/in] target-z: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-039** [RECONFIGURE/in] target-z: `Team, gather.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-x: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [12.0, 0.0, 5.0]}`
- **P-041** [RECONFIGURE/in] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-049** [RECONFIGURE/in] target-z: `Squad, stand by.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`

