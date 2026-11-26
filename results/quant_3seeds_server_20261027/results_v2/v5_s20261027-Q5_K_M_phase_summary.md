# v5_s20261027-Q5_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261027-Q5_K_M.gguf` | n=200 | 2026-10-27 11:31:14 | 显存 3536MB | 耗时 32.5s

## 六指标总览

- 主指标（按 judge 类型）：**186/200 (93.0%, CI [88.6, 95.8])**
- schema 有效率：193/200 (96.5%, CI [93.0, 98.3])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=158 p95=172 max=524

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 86/200 (43.0%, CI [36.3, 49.9]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 200/200 (100.0%, CI [98.1, 100.0]) |
| ty | 197/200 (98.5%, CI [95.7, 99.5]) |
| tz | 189/200 (94.5%, CI [90.4, 96.9]) |

- 坐标 MAE-x: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=200)
- 坐标 MAE-y: 4.050 m (bootstrap 95% CI [0.000, 9.450], n=200)
- 坐标 MAE-z: 0.525 m (bootstrap 95% CI [0.250, 0.850], n=200)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 37/40 (92.5%, CI [80.1, 97.4]) | 40/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 33/40 (82.5%, CI [68.0, 91.3]) | 40/40 | 0 |
| RECON | 40 | 36/40 (90.0%, CI [76.9, 96.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 33/40 | 0 |

## 失败样例（前 12 / 14）

- **P-013** [ASSEMBLE/ood] target-z: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 15.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 4], "target": [-10.0, 0.0, 10.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [-12.0, 0.0, 5.0]}`
- **P-048** [RECON/in-range-unseen] target-z: `UAV 2 and 3, move.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [107.0, 118.0, 15.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [2, 3], "target": [107.0, 118.0, 5.0]}`
- **P-059** [ASSEMBLE/ood] target-z: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [25.0, 25.0, 15.0]}`
- **P-062** [RECON/ood] target-y: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [50.0, 300.0, 15.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [50.0, 30.0, 15.0]}`
- **P-063** [RECON/ood] target-y: `Everyone, scout ahead.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [50.0, 300.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [50.0, 30.0, 15.0]}`
- **P-070** [OBSTACLE_AVOID/ood] target-z: `UAV 3, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [12.0, 0.0, 5.0]}`
- **P-140** [OBSTACLE_AVOID/ood] target-z: `Team, gather.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 5.0]}`
- **P-147** [OBSTACLE_AVOID/ood] target-z: `UAV 4, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-50.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-50.0, 0.0, 5.0]}`
- **P-160** [OBSTACLE_AVOID/ood] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [12.0, 0.0, 5.0]}`
- **P-167** [OBSTACLE_AVOID/ood] target-z: `UAV 4, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [12.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [12.0, 0.0, 5.0]}`

