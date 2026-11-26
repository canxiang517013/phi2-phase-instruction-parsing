# v5_s20261029-Q4_K_M · basic 评测汇总（v2 六指标）

- 模型 `v5_s20261029-Q4_K_M.gguf` | n=240 | 2026-10-27 12:00:53 | 显存 3729MB | 耗时 39.5s

## 六指标总览

- 主指标（按 judge 类型）：**236/240 (98.3%, CI [95.8, 99.4])**
- schema 有效率：236/240 (98.3%, CI [95.8, 99.4])
- 非法动作率（schema 合法但包络外）：0/240 (0.0%, CI [0.0, 1.6])
- 延迟 ms：p50=162 p95=174 max=568

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 236/240 (98.3%, CI [95.8, 99.4]) |
| formation | 236/240 (98.3%, CI [95.8, 99.4]) |
| ids | 240/240 (100.0%, CI [98.4, 100.0]) |
| tx | 240/240 (100.0%, CI [98.4, 100.0]) |
| ty | 240/240 (100.0%, CI [98.4, 100.0]) |
| tz | 240/240 (100.0%, CI [98.4, 100.0]) |

- 坐标 MAE-x: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=240)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=240)
- 坐标 MAE-z: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=240)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| single-agent | 90 | 90/90 (100.0%, CI [95.9, 100.0]) | 90/90 | 0 |
| swarm-circle | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-grid | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-line | 30 | 26/30 (86.7%, CI [70.3, 94.7]) | 26/30 | 0 |
| swarm-triangle | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-wedge | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |

## 失败样例（前 12 / 4）

- **B-093** [swarm-line/in] mode: `UAV 1 and 4, line formation, target (-9, -23, 1).`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-9.0, -23.0, 1.0]}；输出 `{"mode": "line", "formation": "wedge", "uav_ids": [1, 4], "target": [-9.0, -23.0, 1.0]}`
- **B-100** [swarm-line/in] mode: `UAV 1, 2 and 3, line formation, target (6.3, -2.5, 2.1).`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3], "target": [6.3, -2.5, 2.1]}；输出 `{"mode": "line", "formation": "single", "uav_ids": [1, 2, 3], "target": [6.3, -2.5, 2.1]}`
- **B-104** [swarm-line/in] mode: `UAV 1 and 5, line formation, target (-28, 29, 22).`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 5], "target": [-28.0, 29.0, 22.0]}；输出 `{"mode": "line", "formation": "single", "uav_ids": [1, 5], "target": [-28.0, 29.0, 22.0]}`
- **B-118** [swarm-line/out] mode: `UAV 1, 2 and 5, line formation, target (-13.4, -38.6, 7.3).`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 5], "target": [-13.4, -38.6, 7.3]}；输出 `{"mode": "line", "formation": "single", "uav_ids": [1, 2, 5], "target": [-13.4, -38.6, 7.3]}`

