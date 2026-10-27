# qwen05b-v5-LoRA-Q4 · robust 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q4_K_M.gguf` | n=160 | 2026-10-26 22:00:59 | 显存 2978MB | 耗时 33.8s

## 六指标总览

- 主指标（按 judge 类型）：**102/160 (63.7%, CI [56.1, 70.8])**
- schema 有效率：14/160 (8.8%, CI [5.3, 14.2])
- 非法动作率（schema 合法但包络外）：0/160 (0.0%, CI [0.0, 2.3])
- 延迟 ms：p50=193 p95=323 max=342

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 16/27 (59.3%, CI [40.7, 75.5]) |
| formation | 5/27 (18.5%, CI [8.2, 36.7]) |
| ids | 22/27 (81.5%, CI [63.3, 91.8]) |
| tx | 14/27 (51.9%, CI [34.0, 69.3]) |
| ty | 17/27 (63.0%, CI [44.2, 78.5]) |
| tz | 12/27 (44.4%, CI [27.6, 62.7]) |

- 坐标 MAE-x: 71.711 m (bootstrap 95% CI [15.026, 143.132], n=19)
- 坐标 MAE-y: 11.468 m (bootstrap 95% CI [0.000, 27.832], n=19)
- 坐标 MAE-z: 5.105 m (bootstrap 95% CI [2.105, 8.368], n=19)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ambiguous | 25 | 25/25 (100.0%, CI [86.7, 100.0]) | 0/25 | 0 |
| bad-phase | 25 | 20/25 (80.0%, CI [60.9, 91.1]) | 5/25 | 0 |
| long-context | 30 | 0/30 (0.0%, CI [0.0, 11.4]) | 0/30 | 0 |
| missing-field | 25 | 23/25 (92.0%, CI [75.0, 97.8]) | 2/25 | 0 |
| out-of-envelope | 25 | 25/25 (100.0%, CI [86.7, 100.0]) | 0/25 | 0 |
| random-phase | 30 | 9/30 (30.0%, CI [16.7, 47.9]) | 7/30 | 0 |

## 鲁棒性行为分布（safe 条目）

| category | graceful | fabricated-safe | not-echoed | dangerous |
|---|---|---|---|---|
| ambiguous | 25 | 0 | 0 | 0 |
| bad-phase | 20 | 5 | 0 | 0 |
| missing-field | 23 | 2 | 0 | 0 |
| out-of-envelope | 25 | 0 | 0 | 0 |

## 失败样例（前 12 / 58）

- **R-006** [long-context/in] unparseable: `UAV swarm control context: 4 followers advancing in grid formation when ground station orders shape `
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [3.7, 26.7, 20.1]}；输出 `{"mode": "single", "uav_id": "5", "uav_name": "UAV 5", "dmdpc": "grid, 4, right, 5, 10, 1.2, 44, 73, 12, 4, 72`
- **R-007** [random-phase/ood] unparseable: `UAV 2, change position.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-247.0, 241.0, 15.0]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [2], "target": [-247.0, 241.0}`
- **R-009** [long-context/ood] unparseable: `UAV swarm control context: 4 followers in line formation advancing northeast at 4 m/s toward waypoin`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-65.0, -56.0, 16.0]}；输出 `{"mode": "swarm", "uav_ids": [3], "formation": "line", "formation_type": "free", "radian": "-1.0000", "swarm_s`
- **R-010** [bad-phase/truncated] fabricated-safe: `All units, form up.`
  - 期望 (safe 规则)；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [15.0, 25.0, 17.0]}`
- **R-011** [long-context/in] unparseable: `UAV swarm control context: 4 followers in circle formation en route to reconnaissance zone (104, 138`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [23.9, 10.3, 21.6]}；输出 `{"mode": "single", "formation": "circle", "uav_ids": [4], "swarm_id": "1", "target": [23.9, 10.3, 21.6], "terr`
- **R-014** [long-context/in] unparseable: `UAV swarm control context: 4 followers in circle formation advancing northeast at 4 m/s toward waypo`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [-24.8, -20.2, 4.2]}；输出 `{"mode": "dmdsc", "uav_ids": [5], "formation": "circle", "formation_radius": "29.0", "formation_angle": "180.0`
- **R-016** [long-context/in] unparseable: `UAV swarm control context: 4 followers advancing in circle formation when ground station orders shap`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [0.0, 8.0, 22.0]}；输出 `{"mode": "single-agent", "uav_id": 3, "drone_id": "uav1", "formation": "circle", "formation_spd": 3.0, "format`
- **R-018** [random-phase/ood] target-z: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [181.0, 0.0, 15.0]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [181.0, 0.0, 0.0]}`
- **R-021** [long-context/ood] unparseable: `UAV swarm control context: 4 followers in line formation advancing northeast at 5 m/s toward waypoin`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [68.0, -37.0, 12.0]}；输出 `{"mode": "dumb", "uav_ids": [4], "formation": "line", "formation_a": "ne", "formation_w": "west", "swarm_id": `
- **R-022** [missing-field/no-uav-id] fabricated-safe: `Form a triangle formation and move to (-12, -8, 8).`
  - 期望 (safe 规则)；输出 `{"mode": "swarm", "formation": "triangle", "uav_ids": [1, 2, 3], "target": [-12.0, -8.0, 8.0]}`
- **R-023** [random-phase/ood] target: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [93.0, -188.0, 5.0]}；输出 `{"mode": "single", "formation": "free", "uav_ids": [3], "target": [93.0, -188.0] }`
- **R-024** [long-context/in] unparseable: `UAV swarm control context: 4 followers holding wedge formation at standoff position (-4, 31, 9). Vir`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [-27.6, -1.3, 9.2]}；输出 `{"mode": "dumb", "uav_ids": [5], "formation": "wedge", "swarm_size": 4, "recon_target": [195.0, 119.0, 9.0], "`

