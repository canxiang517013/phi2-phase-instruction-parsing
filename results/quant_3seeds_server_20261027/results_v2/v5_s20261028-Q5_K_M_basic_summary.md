# v5_s20261028-Q5_K_M · basic 评测汇总（v2 六指标）

- 模型 `v5_s20261028-Q5_K_M.gguf` | n=240 | 2026-10-27 11:44:10 | 显存 3536MB | 耗时 38.1s

## 六指标总览

- 主指标（按 judge 类型）：**235/240 (97.9%, CI [95.2, 99.1])**
- schema 有效率：240/240 (100.0%, CI [98.4, 100.0])
- 非法动作率（schema 合法但包络外）：0/240 (0.0%, CI [0.0, 1.6])
- 延迟 ms：p50=157 p95=167 max=495

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 235/240 (97.9%, CI [95.2, 99.1]) |
| formation | 235/240 (97.9%, CI [95.2, 99.1]) |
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
| single-agent | 90 | 85/90 (94.4%, CI [87.6, 97.6]) | 90/90 | 0 |
| swarm-circle | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-grid | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-line | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-triangle | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |
| swarm-wedge | 30 | 30/30 (100.0%, CI [88.6, 100.0]) | 30/30 | 0 |

## 失败样例（前 12 / 5）

- **B-020** [single-agent/in] mode: `Drone 2, go to (-24, 19, 8).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-24.0, 19.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2], "target": [-24.0, 19.0, 8.0]}`
- **B-040** [single-agent/in] mode: `Unit 4, head to (-9, 17, 7).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-9.0, 17.0, 7.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [4], "target": [-9.0, 17.0, 7.0]}`
- **B-053** [single-agent/in] mode: `Unit 2, navigate to (0.7, 10.3, 12.1).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [0.7, 10.3, 12.1]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2], "target": [0.7, 10.3, 12.1]}`
- **B-056** [single-agent/in] mode: `Unit 5, head to (-29, 4, 10).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [-29.0, 4.0, 10.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [5], "target": [-29.0, 4.0, 10.0]}`
- **B-086** [single-agent/out] mode: `Unit 4, head to (-24.8, 56.1, 15.1).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-24.8, 56.1, 15.1]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [4], "target": [-24.8, 56.1, 15.1]}`

