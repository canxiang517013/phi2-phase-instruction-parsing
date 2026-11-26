# v5_s20261028-FP16 · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261028-fp16.gguf` | n=200 | 2026-10-27 11:41:57 | 显存 6766MB | 耗时 64.2s

## 六指标总览

- 主指标（按 judge 类型）：**183/200 (91.5%, CI [86.8, 94.6])**
- schema 有效率：193/200 (96.5%, CI [93.0, 98.3])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=312 p95=343 max=690

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 85/200 (42.5%, CI [35.9, 49.4]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 200/200 (100.0%, CI [98.1, 100.0]) |
| ty | 200/200 (100.0%, CI [98.1, 100.0]) |
| tz | 183/200 (91.5%, CI [86.8, 94.6]) |

- 坐标 MAE-x: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=200)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=200)
- 坐标 MAE-z: 0.670 m (bootstrap 95% CI [0.375, 0.995], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 32/40 (80.0%, CI [65.2, 89.5]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 34/40 (85.0%, CI [70.9, 92.9]) | 40/40 | 0 |
| RECON | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 37/40 (92.5%, CI [80.1, 97.4]) | 33/40 | 0 |

## 失败样例（前 12 / 17）

- **P-013** [ASSEMBLE/ood] target-z: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 15.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-10.0, 0.0, 5.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [-12.0, 0.0, 8.0]}`
- **P-044** [ASSEMBLE/ood] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [0.0, -20.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [0.0, -20.0, 15.0]}`
- **P-059** [ASSEMBLE/ood] target-z: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 15.0]}`
- **P-070** [OBSTACLE_AVOID/ood] target-z: `UAV 3, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [12.0, 0.0, 8.0]}`
- **P-075** [RECONFIGURE/in] target-z: `Team, push forward.`
  - 期望 {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-082** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`
- **P-089** [ASSEMBLE/ood] target-z: `UAV 1 and 2, follow through.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2], "target": [18.0, 0.0, 15.0]}`
- **P-140** [OBSTACLE_AVOID/ood] target-z: `Team, gather.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 8.0]}`
- **P-148** [ASSEMBLE/ood] target-z: `All units, change formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [18.0, 0.0, 15.0]}`
- **P-160** [OBSTACLE_AVOID/ood] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 8.0]}`

