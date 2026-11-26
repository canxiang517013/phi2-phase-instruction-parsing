# v5_s20261028-Q5_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261028-Q5_K_M.gguf` | n=200 | 2026-10-27 11:46:43 | 显存 3536MB | 耗时 32.5s

## 六指标总览

- 主指标（按 judge 类型）：**160/200 (80.0%, CI [73.9, 85.0])**
- schema 有效率：199/200 (99.5%, CI [97.2, 99.9])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=158 p95=173 max=517

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 78/200 (39.0%, CI [32.5, 45.9]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 200/200 (100.0%, CI [98.1, 100.0]) |
| ty | 200/200 (100.0%, CI [98.1, 100.0]) |
| tz | 160/200 (80.0%, CI [73.9, 85.0]) |

- 坐标 MAE-x: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=200)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=200)
- 坐标 MAE-z: 1.115 m (bootstrap 95% CI [0.760, 1.500], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 30/40 (75.0%, CI [59.8, 85.8]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 35/40 (87.5%, CI [73.9, 94.5]) | 40/40 | 0 |
| RECON | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 15/40 (37.5%, CI [24.2, 53.0]) | 39/40 | 0 |

## 失败样例（前 12 / 40）

- **P-001** [ASSEMBLE/in-range-unseen] target-z: `Everyone, scout ahead.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [0.0, -10.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [0.0, -10.0, 15.0]}`
- **P-013** [ASSEMBLE/ood] target-z: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 15.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-032** [OBSTACLE_AVOID/in-range-unseen] target-z: `UAV 2, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [17.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [17.0, 0.0, 5.0]}`
- **P-036** [RECONFIGURE/in] target-z: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-041** [RECONFIGURE/in] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-044** [ASSEMBLE/ood] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [0.0, -20.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [0.0, -20.0, 15.0]}`
- **P-049** [RECONFIGURE/in] target-z: `Squad, stand by.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-050** [RECONFIGURE/in] target-z: `Team, get clear.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-051** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-055** [RECONFIGURE/in] target-z: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-059** [ASSEMBLE/ood] target-z: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 15.0]}`

