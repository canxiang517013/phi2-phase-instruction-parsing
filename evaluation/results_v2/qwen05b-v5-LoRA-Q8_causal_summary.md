# qwen05b-v5-LoRA-Q8 · causal 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q8_0.gguf` | n=240 | 2026-10-26 21:58:56 | 显存 3045MB | 耗时 70.9s

## 六指标总览

- 主指标（按 judge 类型）：**35/240 (14.6%, CI [10.7, 19.6])**
- schema 有效率：3/240 (1.2%, CI [0.4, 3.6])
- 非法动作率（schema 合法但包络外）：0/240 (0.0%, CI [0.0, 1.6])
- 延迟 ms：p50=320 p95=388 max=412

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 56/92 (60.9%, CI [50.7, 70.2]) |
| formation | 40/92 (43.5%, CI [33.8, 53.7]) |
| ids | 47/92 (51.1%, CI [41.0, 61.1]) |
| tx | 58/92 (63.0%, CI [52.8, 72.2]) |
| ty | 57/92 (62.0%, CI [51.7, 71.2]) |
| tz | 45/92 (48.9%, CI [38.9, 59.0]) |

- 坐标 MAE-x: 9.703 m (bootstrap 95% CI [4.912, 15.277], n=73)
- 坐标 MAE-y: 9.224 m (bootstrap 95% CI [3.438, 16.119], n=73)
- 坐标 MAE-z: 3.842 m (bootstrap 95% CI [2.596, 5.247], n=73)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| G2-situation-prose | 80 | 0/80 (0.0%, CI [0.0, 4.6]) | 0/80 | 0 |
| G3-structured-summary | 80 | 4/80 (5.0%, CI [2.0, 12.2]) | 0/80 | 0 |
| G4-phase-label | 80 | 31/80 (38.8%, CI [28.8, 49.7]) | 3/80 | 0 |

## 失败样例（前 12 / 205）

- **C-001** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in line formation, virtual leader holding at (27, -6, 4) head`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [9.0, 4.0, 5.0]}；输出 `{"mode": "single-agent", "uav_ids": [1, 2], "formation": "line", "distance": 10.0, "followers": [27.0, -6.0, 4`
- **C-002** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(9,4); action=gather; calm; mode=coope`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [9.0, 4.0, 5.0]}；输出 `{"mode": "cooperative", "uav_ids": [1, 2], "d": [8, 8, 8], "s": [5, 0, 0], "squad": [8, 8, 8], "payload": [1, `
- **C-003** [G4-phase-label/ASSEMBLE] target-z: `UAV 1 and 2, tighten up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [9.0, 4.0, 5.0]}；输出 `{"mode": "single-agent", "uav_ids": [1, 2], "target": [9.0, 4.0, 0.0]}`
- **C-004** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in grid formation, virtual leader holding at (-1, 22, 11) hea`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.0, -3.0, 5.0]}；输出 `{"mode": "swarm", "uav_ids": [1], "formation": "grid", "distance": 10.0, "followers": [4.0], "virtual_leader":`
- **C-005** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(-4,-3); action=gather; moderate_wind_`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.0, -3.0, 5.0]}；输出 `{"mode": "drones", "uav_ids": [1], "drone_form": "line", "uav_command": "gather", "target": [-4.0, -3.0, 120.0`
- **C-006** [G4-phase-label/ASSEMBLE] unparseable: `UAV 1, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.0, -3.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav_position": [-4.0, -3.0, (0.0, 0.0, 5.0)]}`
- **C-007** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in grid formation, virtual leader holding at (24, 18, 6) head`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-3.0, -10.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 3, "grid_size": "grid", "formation": "grid", "followers": "-3, -10", "targe`
- **C-008** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(-3,-10); action=gather; light_breeze_`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-3.0, -10.0, 5.0]}；输出 `{"mode": "dumb", "uav_ids": [3], "target": [-3.0, -10.0, 5.0], "action": "gather", "swarm_type": "single", "ua`
- **C-009** [G4-phase-label/ASSEMBLE] target: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-3.0, -10.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 3, "drone_id": "-3.0, -10.0", "uav_direction": "-3.0, -10.0, -1.0"}`
- **C-010** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in line formation, virtual leader holding at (39, -6, 11) hea`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [10.0, 4.0, 5.0]}；输出 `{"mode": "drones", "formation": "line", "uav_ids": [3, 4], "recovery": False, "sensors": True, "target": [10.0`
- **C-011** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(10,4); action=gather; fresh_wind_from`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [10.0, 4.0, 5.0]}；输出 `{"mode": "drones", "formation": "dome", "uav_ids": [3, 4], "payload": [1.0, 4.0, 5.0, 1.0, 1.0, 1.0, 1.0, 1.0,`
- **C-012** [G4-phase-label/ASSEMBLE] target: `UAV 3 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [10.0, 4.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "target": [10.0, 4.0]}`

