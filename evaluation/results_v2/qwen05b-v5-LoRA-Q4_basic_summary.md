# qwen05b-v5-LoRA-Q4 · basic 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q4_K_M.gguf` | n=240 | 2026-10-26 21:59:47 | 显存 3062MB | 耗时 48.3s

## 六指标总览

- 主指标（按 judge 类型）：**39/240 (16.2%, CI [12.1, 21.4])**
- schema 有效率：47/240 (19.6%, CI [15.1, 25.1])
- 非法动作率（schema 合法但包络外）：0/240 (0.0%, CI [0.0, 1.6])
- 延迟 ms：p50=198 p95=247 max=463

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 47/236 (19.9%, CI [15.3, 25.5]) |
| formation | 150/236 (63.6%, CI [57.2, 69.4]) |
| ids | 195/236 (82.6%, CI [77.3, 86.9]) |
| tx | 206/236 (87.3%, CI [82.4, 90.9]) |
| ty | 206/236 (87.3%, CI [82.4, 90.9]) |
| tz | 206/236 (87.3%, CI [82.4, 90.9]) |

- 坐标 MAE-x: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=206)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=206)
- 坐标 MAE-z: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=206)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| single-agent | 90 | 0/90 (0.0%, CI [0.0, 4.1]) | 0/90 | 0 |
| swarm-circle | 30 | 13/30 (43.3%, CI [27.4, 60.8]) | 14/30 | 0 |
| swarm-grid | 30 | 2/30 (6.7%, CI [1.8, 21.3]) | 4/30 | 0 |
| swarm-line | 30 | 4/30 (13.3%, CI [5.3, 29.7]) | 4/30 | 0 |
| swarm-triangle | 30 | 0/30 (0.0%, CI [0.0, 11.4]) | 2/30 | 0 |
| swarm-wedge | 30 | 20/30 (66.7%, CI [48.8, 80.8]) | 23/30 | 0 |

## 失败样例（前 12 / 201）

- **B-001** [single-agent/in] mode: `Drone 5, head to (23, -11, 15).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [23.0, -11.0, 15.0]}；输出 `{
  "uav_id": "5",
  "uav_direction": "1.12",
  "target": "23.0, -11.0, 15.0"
}`
- **B-002** [single-agent/in] mode: `UAV 3, travel to (5.4, 28.3, 2.3).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [5.4, 28.3, 2.3]}；输出 `{"mode": "single", "formation": "dumb", "uav_ids": [3], "target": [5.4, 28.3, 2.3]}`
- **B-003** [single-agent/in] mode: `UAV 1, go to (22, 12, 4).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [22.0, 12.0, 4.0]}；输出 `{"mode": "single", "uav_id": "1", "target": [22.0, 12.0, 4.0]}`
- **B-004** [single-agent/in] mode: `UAV 4, move to (-5.3, -7.3, 2.9).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-5.3, -7.3, 2.9]}；输出 `{"mode": "single", "uav_id": "4", "drone_id": "1", "target": [-5.3, -7.3, 2.9]}`
- **B-005** [single-agent/in] mode: `Drone 2, go to (-14.4, 13.3, 2.4).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-14.4, 13.3, 2.4]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [2], "target": [-14.4, 13.3, 2.4]}`
- **B-006** [single-agent/in] mode: `Unit 1, navigate to (15, -19, 14).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [15.0, -19.0, 14.0]}；输出 `{
  "uav_id": 1,
  "uav_position": [15.0, -19.0, 14.0]
}`
- **B-007** [single-agent/in] mode: `Drone 4, head to (23.1, 3.1, 24.6).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [23.1, 3.1, 24.6]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [4], "target": [23.1, 3.1, 24.6]}`
- **B-008** [single-agent/in] mode: `UAV 1, travel to (20, -1, 23).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [20.0, -1.0, 23.0]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [1], "target": [20.0, -1.0, 23.0]}`
- **B-009** [single-agent/in] mode: `UAV 3, navigate to (11.8, 20.9, 22).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [11.8, 20.9, 22.0]}；输出 `{"mode": "single", "formation": "dumb", "uav_ids": [3], "target": [11.8, 20.9, 22]}`
- **B-010** [single-agent/in] mode: `Unit 1, go to (-4.6, 5, 22.5).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.6, 5.0, 22.5]}；输出 `{"mode": "single", "uav_id": "1", "uav_name": "UAV1", "distance": "0.3", "target": "(-4.6, 5, 22.5)"}`
- **B-011** [single-agent/in] mode: `UAV 1, proceed to (-2.7, 7.4, 18).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-2.7, 7.4, 18.0]}；输出 `{"mode": "single", "formation": "dumb", "uav_ids": [1], "target": [-2.7, 7.4, 18.0]}`
- **B-012** [single-agent/in] mode: `UAV 3, travel to (-19, 15, 16).`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-19.0, 15.0, 16.0]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [3], "target": [-19.0, 15.0, 16.0]}`

