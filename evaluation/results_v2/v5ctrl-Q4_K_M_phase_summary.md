# v5ctrl-Q4_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5ctrl-Q4_K_M.gguf` | n=200 | 2026-10-26 20:49:48 | 显存 4209MB | 耗时 125.3s

## 六指标总览

- 主指标（按 judge 类型）：**105/200 (52.5%, CI [45.6, 59.3])**
- schema 有效率：184/200 (92.0%, CI [87.4, 95.0])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=624 p95=706 max=727

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 196/196 (100.0%, CI [98.1, 100.0]) |
| formation | 69/196 (35.2%, CI [28.9, 42.1]) |
| ids | 196/196 (100.0%, CI [98.1, 100.0]) |
| tx | 187/196 (95.4%, CI [91.5, 97.6]) |
| ty | 183/196 (93.4%, CI [89.0, 96.1]) |
| tz | 105/196 (53.6%, CI [46.6, 60.4]) |

- 坐标 MAE-x: 0.053 m (bootstrap 95% CI [0.000, 0.132], n=189)
- 坐标 MAE-y: 0.317 m (bootstrap 95% CI [0.106, 0.582], n=189)
- 坐标 MAE-z: 3.265 m (bootstrap 95% CI [2.672, 3.847], n=189)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 34/40 (85.0%, CI [70.9, 92.9]) | 34/40 | 0 |
| HOLD | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 23/40 (57.5%, CI [42.2, 71.5]) | 40/40 | 0 |
| RECON | 40 | 8/40 (20.0%, CI [10.5, 34.8]) | 39/40 | 0 |
| RECONFIGURE | 40 | 0/40 (0.0%, CI [0.0, 8.8]) | 31/40 | 0 |

## 失败样例（前 12 / 95）

- **P-009** [RECON/in-range-unseen] target-z: `All units, execute.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [142.0, 171.0, 15.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [142.0, 171.0, 5.0]}`
- **P-010** [ASSEMBLE/ood] target: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0]}`
- **P-011** [RECON/seen] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [225.0, 110.0, 15.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [225.0, 110.0, 5.0]}`
- **P-015** [OBSTACLE_AVOID/seen] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [15.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [15.0, 0.0, 5.0]}`
- **P-016** [RECON/seen] target-z: `Team, reshuffle.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [240.0, 228.0, 15.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [240.0, 228.0, 5.0]}`
- **P-018** [RECON/seen] target-z: `Everyone, hold.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 5.0]}`
- **P-022** [RECONFIGURE/in] unparseable: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [column, 5.0, 5.0]}`
- **P-024** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-y: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-10.0, 10.0, 5.0]}`
- **P-026** [RECONFIGURE/in] target-z: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 15.0]}`
- **P-027** [RECON/seen] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [168.0, 195.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [168.0, 195.0, 5.0]}`
- **P-030** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`

