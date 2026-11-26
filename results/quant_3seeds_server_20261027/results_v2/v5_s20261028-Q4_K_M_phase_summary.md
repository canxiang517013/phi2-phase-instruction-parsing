# v5_s20261028-Q4_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261028-Q4_K_M.gguf` | n=200 | 2026-10-27 11:47:15 | 显存 3298MB | 耗时 30.3s

## 六指标总览

- 主指标（按 judge 类型）：**172/200 (86.0%, CI [80.5, 90.1])**
- schema 有效率：192/200 (96.0%, CI [92.3, 98.0])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=147 p95=160 max=501

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 199/199 (100.0%, CI [98.1, 100.0]) |
| formation | 84/199 (42.2%, CI [35.6, 49.2]) |
| ids | 199/199 (100.0%, CI [98.1, 100.0]) |
| tx | 199/199 (100.0%, CI [98.1, 100.0]) |
| ty | 199/199 (100.0%, CI [98.1, 100.0]) |
| tz | 172/199 (86.4%, CI [81.0, 90.5]) |

- 坐标 MAE-x: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=199)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=199)
- 坐标 MAE-z: 0.910 m (bootstrap 95% CI [0.593, 1.291], n=199)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 32/40 (80.0%, CI [65.2, 89.5]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 32/40 (80.0%, CI [65.2, 89.5]) | 40/40 | 0 |
| RECON | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 28/40 (70.0%, CI [54.6, 81.9]) | 32/40 | 0 |

## 失败样例（前 12 / 28）

- **P-013** [ASSEMBLE/ood] target-z: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 15.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-10.0, 0.0, 5.0]}`
- **P-032** [OBSTACLE_AVOID/in-range-unseen] target-z: `UAV 2, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [17.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [17.0, 0.0, 5.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [-12.0, 0.0, 8.0]}`
- **P-044** [ASSEMBLE/ood] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [0.0, -20.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [0.0, -20.0, 15.0]}`
- **P-050** [RECONFIGURE/in] target-z: `Team, get clear.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-059** [ASSEMBLE/ood] target-z: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 15.0]}`
- **P-070** [OBSTACLE_AVOID/ood] target-z: `UAV 3, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [12.0, 0.0, 8.0]}`
- **P-075** [RECONFIGURE/in] target-z: `Team, push forward.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-077** [RECONFIGURE/in] target-z: `Everyone, hold.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-079** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`

