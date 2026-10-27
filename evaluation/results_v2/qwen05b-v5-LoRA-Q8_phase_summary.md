# qwen05b-v5-LoRA-Q8 · phase 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q8_0.gguf` | n=200 | 2026-10-26 21:57:08 | 显存 3051MB | 耗时 43.2s

## 六指标总览

- 主指标（按 judge 类型）：**71/200 (35.5%, CI [29.2, 42.3])**
- schema 有效率：8/200 (4.0%, CI [2.0, 7.7])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=202 p95=312 max=673

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 122/196 (62.2%, CI [55.3, 68.7]) |
| formation | 77/196 (39.3%, CI [32.7, 46.3]) |
| ids | 80/196 (40.8%, CI [34.2, 47.8]) |
| tx | 138/196 (70.4%, CI [63.7, 76.4]) |
| ty | 139/196 (70.9%, CI [64.2, 76.8]) |
| tz | 90/196 (45.9%, CI [39.1, 52.9]) |

- 坐标 MAE-x: 6.245 m (bootstrap 95% CI [3.110, 9.830], n=154)
- 坐标 MAE-y: 6.198 m (bootstrap 95% CI [2.627, 10.295], n=154)
- 坐标 MAE-z: 3.636 m (bootstrap 95% CI [2.883, 4.494], n=154)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 10/40 (25.0%, CI [14.2, 40.2]) | 0/40 | 0 |
| HOLD | 40 | 37/40 (92.5%, CI [80.1, 97.4]) | 2/40 | 0 |
| OBSTACLE_AVOID | 40 | 13/40 (32.5%, CI [20.1, 48.0]) | 0/40 | 0 |
| RECON | 40 | 11/40 (27.5%, CI [16.1, 42.8]) | 3/40 | 0 |
| RECONFIGURE | 40 | 0/40 (0.0%, CI [0.0, 8.8]) | 3/40 | 0 |

## 失败样例（前 12 / 129）

- **P-001** [ASSEMBLE/in-range-unseen] target-y: `Everyone, scout ahead.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [0.0, -10.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav_position": [0.0, -10.0, 0.0], "target": [0.0, -1.0, 5.0]}`
- **P-003** [ASSEMBLE/ood] target: `All units, change formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0, 5.0]}；输出 `{"mode": "single-agent", "uav_ids": [1], "target": [-30.0, 8.0]}`
- **P-006** [ASSEMBLE/ood] unparseable: `UAV 1, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav_position": [12.0, -9.0, 5.0], "drone_id": 1, "command_type": "singl`
- **P-010** [ASSEMBLE/ood] unparseable: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 2, "drone_id": "uav_2", "target": "18.0", "uav_direction": "assembled", "ta`
- **P-011** [RECON/seen] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [225.0, 110.0, 15.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav_name": "UAV 1", "target": [225.0, 110.0, 5.0]}`
- **P-013** [ASSEMBLE/ood] target: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 3, "target": "25,25", "uav_type": "drones", "drone_type": "drones", "uav_di`
- **P-014** [HOLD/seen] target: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [-2.0, -6.0, 9.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav": "-2.0, -6.0, 9.0", "target": "-2.0, -6.0, 9.0"}`
- **P-016** [RECON/seen] target-z: `Team, reshuffle.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [240.0, 228.0, 15.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "target": [240.0, 228.0, 5.0]}`
- **P-017** [ASSEMBLE/ood] target: `UAV 1, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 5.0]}；输出 `{"command": "uav 1 single drone", "uav_id": 1, "dest": [12.0, -9.0]}`
- **P-018** [RECON/seen] target-z: `Everyone, hold.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 15.0]}；输出 `{"mode": "swarm", "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 5.0]}`
- **P-019** [ASSEMBLE/ood] target: `UAV 1, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-12.0, 15.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav_position": [-12.0, 15.0, 5.0], "drone_id": 1, "uav_direction": [-1.`
- **P-020** [OBSTACLE_AVOID/seen] target-x: `UAV 3 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [-15.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "uav_ids": [3, 4], "target": [15.0, 0.0, 15.0]}`

