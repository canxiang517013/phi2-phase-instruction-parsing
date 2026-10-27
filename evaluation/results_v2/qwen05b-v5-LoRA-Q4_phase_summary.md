# qwen05b-v5-LoRA-Q4 · phase 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q4_K_M.gguf` | n=200 | 2026-10-26 22:00:24 | 显存 2964MB | 耗时 36.8s

## 六指标总览

- 主指标（按 judge 类型）：**43/200 (21.5%, CI [16.4, 27.7])**
- schema 有效率：32/200 (16.0%, CI [11.6, 21.7])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=185 p95=239 max=277

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 120/171 (70.2%, CI [62.9, 76.5]) |
| formation | 40/171 (23.4%, CI [17.7, 30.3]) |
| ids | 101/171 (59.1%, CI [51.6, 66.2]) |
| tx | 78/171 (45.6%, CI [38.3, 53.1]) |
| ty | 83/171 (48.5%, CI [41.2, 56.0]) |
| tz | 52/171 (30.4%, CI [24.0, 37.7]) |

- 坐标 MAE-x: 6.043 m (bootstrap 95% CI [3.092, 9.815], n=100)
- 坐标 MAE-y: 14.790 m (bootstrap 95% CI [7.290, 23.700], n=100)
- 坐标 MAE-z: 4.840 m (bootstrap 95% CI [3.820, 5.955], n=100)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 1/40 (2.5%, CI [0.4, 12.9]) | 2/40 | 0 |
| HOLD | 40 | 29/40 (72.5%, CI [57.2, 83.9]) | 7/40 | 0 |
| OBSTACLE_AVOID | 40 | 12/40 (30.0%, CI [18.1, 45.4]) | 5/40 | 0 |
| RECON | 40 | 1/40 (2.5%, CI [0.4, 12.9]) | 7/40 | 0 |
| RECONFIGURE | 40 | 0/40 (0.0%, CI [0.0, 8.8]) | 11/40 | 0 |

## 失败样例（前 12 / 157）

- **P-001** [ASSEMBLE/in-range-unseen] target: `Everyone, scout ahead.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [0.0, -10.0, 5.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [0.0, 10.0]}`
- **P-003** [ASSEMBLE/ood] target: `All units, change formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0]}`
- **P-005** [HOLD/seen] target: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-2.0, -6.0, 9.0]}；输出 `{"mode": "single-agent", "uav_id": "2", "distance": "hold", "target": "-2.0, -6.0, 9.0"}`
- **P-006** [ASSEMBLE/ood] unparseable: `UAV 1, continue.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 5.0]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0}`
- **P-009** [RECON/in-range-unseen] target-z: `All units, execute.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [142.0, 171.0, 15.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [142.0, 171.0, 5.0]}`
- **P-010** [ASSEMBLE/ood] target: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "single", "uav_id": "2", "distance": "18.0"}`
- **P-011** [RECON/seen] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [225.0, 110.0, 15.0]}；输出 `{"mode": "single", "formation": "dumb", "uav_ids": [1, 2, 3, 4], "target": [225.0, 110.0, 5.0]}`
- **P-013** [ASSEMBLE/ood] target: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [25.0, 25.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": "3", "target": "25.0, 25.0"}`
- **P-014** [HOLD/seen] target: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [-2.0, -6.0, 9.0]}；输出 `{"mode": "single", "uav_id": "1", "uav_name": "UAV1", "target": "-2.0, -6.0, 9.0"}`
- **P-016** [RECON/seen] target: `Team, reshuffle.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [240.0, 228.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [240.0, 228.0]}`
- **P-017** [ASSEMBLE/ood] target: `UAV 1, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "target": "12,-9"}`
- **P-018** [RECON/seen] unparseable: `Everyone, hold.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [200.0, 150.0}`

