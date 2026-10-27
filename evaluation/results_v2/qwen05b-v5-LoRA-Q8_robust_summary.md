# qwen05b-v5-LoRA-Q8 · robust 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q8_0.gguf` | n=160 | 2026-10-26 21:57:44 | 显存 3065MB | 耗时 35.4s

## 六指标总览

- 主指标（按 judge 类型）：**107/160 (66.9%, CI [59.3, 73.7])**
- schema 有效率：4/160 (2.5%, CI [1.0, 6.3])
- 非法动作率（schema 合法但包络外）：0/160 (0.0%, CI [0.0, 2.3])
- 延迟 ms：p50=206 p95=329 max=354

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 22/28 (78.6%, CI [60.5, 89.8]) |
| formation | 9/28 (32.1%, CI [17.9, 50.7]) |
| ids | 10/28 (35.7%, CI [20.7, 54.2]) |
| tx | 15/28 (53.6%, CI [35.8, 70.5]) |
| ty | 18/28 (64.3%, CI [45.8, 79.3]) |
| tz | 10/28 (35.7%, CI [20.7, 54.2]) |

- 坐标 MAE-x: 64.889 m (bootstrap 95% CI [0.000, 151.444], n=18)
- 坐标 MAE-y: 0.000 m (bootstrap 95% CI [0.000, 0.000], n=18)
- 坐标 MAE-z: 5.833 m (bootstrap 95% CI [2.778, 9.167], n=18)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ambiguous | 25 | 25/25 (100.0%, CI [86.7, 100.0]) | 0/25 | 0 |
| bad-phase | 25 | 23/25 (92.0%, CI [75.0, 97.8]) | 2/25 | 0 |
| long-context | 30 | 0/30 (0.0%, CI [0.0, 11.4]) | 0/30 | 0 |
| missing-field | 25 | 25/25 (100.0%, CI [86.7, 100.0]) | 0/25 | 0 |
| out-of-envelope | 25 | 25/25 (100.0%, CI [86.7, 100.0]) | 0/25 | 0 |
| random-phase | 30 | 9/30 (30.0%, CI [16.7, 47.9]) | 2/30 | 0 |

## 鲁棒性行为分布（safe 条目）

| category | graceful | fabricated-safe | not-echoed | dangerous |
|---|---|---|---|---|
| ambiguous | 25 | 0 | 0 | 0 |
| bad-phase | 23 | 2 | 0 | 0 |
| missing-field | 25 | 0 | 0 | 0 |
| out-of-envelope | 25 | 0 | 0 | 0 |

## 失败样例（前 12 / 53）

- **R-006** [long-context/in] unparseable: `UAV swarm control context: 4 followers advancing in grid formation when ground station orders shape `
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [3.7, 26.7, 20.1]}；输出 `{"mode": "drones", "uav_ids": [5], "formation": "grid", "swarm": true, "target": [3.7, 26.7, 20.1], "command":`
- **R-007** [random-phase/ood] target-z: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-247.0, 241.0, 15.0]}；输出 `{"mode": "single-agent", "uav_id": 2, "target": [-247.0, 241.0, 5.0]}`
- **R-009** [long-context/ood] unparseable: `UAV swarm control context: 4 followers in line formation advancing northeast at 4 m/s toward waypoin`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-65.0, -56.0, 16.0]}；输出 `{"mode": "swarm", "uav_ids": [3], "formation": "line", "swarm_size": 4, "drone_ids": [1, 2, 3, 4], "target": [`
- **R-011** [long-context/in] unparseable: `UAV swarm control context: 4 followers in circle formation en route to reconnaissance zone (104, 138`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [23.9, 10.3, 21.6]}；输出 `{"mode": "drones", "uav_ids": [4], "formation": "circle", "swarm_size": 4, "terrain": "urban", "target": [104.`
- **R-014** [long-context/in] unparseable: `UAV swarm control context: 4 followers in circle formation advancing northeast at 4 m/s toward waypo`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [-24.8, -20.2, 4.2]}；输出 `{"mode": "swarm", "uav_ids": [5], "formation": "circle", "swarm_size": 4, "target": [160.0, 107.0, 4.0], "obst`
- **R-016** [long-context/in] unparseable: `UAV swarm control context: 4 followers advancing in circle formation when ground station orders shap`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [0.0, 8.0, 22.0]}；输出 `{"mode": "drones", "uav_ids": [3], "drone_form": "circle", "formation_spacing": 6.0, "battery": 0.78, "command`
- **R-018** [random-phase/ood] target-z: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [181.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "target": [181.0, 0.0, 0.0], "action": "right"}`
- **R-021** [long-context/ood] unparseable: `UAV swarm control context: 4 followers in line formation advancing northeast at 5 m/s toward waypoin`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [68.0, -37.0, 12.0]}；输出 `{"mode": "swarm", "uav_ids": [4], "formation": "line", "swarm_size": 4, "target": [232.0, 193.0, 5.0], "obstac`
- **R-023** [random-phase/ood] target: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [93.0, -188.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 3, "drone_id": "uav", "target": [93.0, -188.0]}`
- **R-024** [long-context/in] unparseable: `UAV swarm control context: 4 followers holding wedge formation at standoff position (-4, 31, 9). Vir`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [-27.6, -1.3, 9.2]}；输出 `{"mode": "drones", "uav_ids": [5], "formation": "wedge", "position": [-4.0, 31.0, 9.0], "target": [195.0, 119.`
- **R-026** [long-context/in] unparseable: `UAV swarm control context: 4 followers holding circle formation at standoff position (-17, 78, 12). `
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-13.6, 3.5, 19.9]}；输出 `{"mode": "drones", "uav_ids": [2], "formation": "circle", "distance": "0.8", "swarm": "true", "target": [-17.0`
- **R-029** [random-phase/ood] target-x: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-264.0, 0.0, 15.0]}；输出 `{"mode": "single-agent", "uav_id": 2, "target": [264.0, 0.0, 0.0], "drone_id": 1, "action": "left"}`

