# qwen05b-v5-LoRA-Q4 · causal 评测汇总（v2 六指标）

- 模型 `qwen05b-v5-Q4_K_M.gguf` | n=240 | 2026-10-26 22:02:06 | 显存 2959MB | 耗时 65.6s

## 六指标总览

- 主指标（按 judge 类型）：**36/240 (15.0%, CI [11.0, 20.1])**
- schema 有效率：14/240 (5.8%, CI [3.5, 9.6])
- 非法动作率（schema 合法但包络外）：0/240 (0.0%, CI [0.0, 1.6])
- 延迟 ms：p50=298 p95=372 max=402

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 56/115 (48.7%, CI [39.8, 57.7]) |
| formation | 46/115 (40.0%, CI [31.5, 49.1]) |
| ids | 70/115 (60.9%, CI [51.7, 69.3]) |
| tx | 62/115 (53.9%, CI [44.8, 62.7]) |
| ty | 68/115 (59.1%, CI [50.0, 67.7]) |
| tz | 49/115 (42.6%, CI [34.0, 51.7]) |

- 坐标 MAE-x: 9.919 m (bootstrap 95% CI [5.287, 15.194], n=80)
- 坐标 MAE-y: 7.388 m (bootstrap 95% CI [2.587, 13.438], n=80)
- 坐标 MAE-z: 3.612 m (bootstrap 95% CI [2.538, 4.737], n=80)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| G2-situation-prose | 80 | 4/80 (5.0%, CI [2.0, 12.2]) | 0/80 | 0 |
| G3-structured-summary | 80 | 15/80 (18.8%, CI [11.7, 28.7]) | 3/80 | 0 |
| G4-phase-label | 80 | 17/80 (21.2%, CI [13.7, 31.4]) | 11/80 | 0 |

## 失败样例（前 12 / 204）

- **C-001** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in line formation, virtual leader holding at (27, -6, 4) head`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [9.0, 4.0, 5.0]}；输出 `{"mode": "single", "formation": "line", "uav_ids": [1, 2], "distance": [7.0, 0.0, 0.0], "heading": [-1.0, 1.0,`
- **C-002** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(9,4); action=gather; calm; mode=coope`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [9.0, 4.0, 5.0]}；输出 `{"mode": "cooperative", "uav_ids": [1, 2], "uav_pairs": [[9.0, 4.0, 8.0], [9.0, 4.0, 8.0], [9.0, 4.0, 8.0], [9`
- **C-003** [G4-phase-label/ASSEMBLE] target-z: `UAV 1 and 2, tighten up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2], "target": [9.0, 4.0, 5.0]}；输出 `{"mode": "swarm", "uav_ids": [1, 2], "target": [9.0, 4.0, 0.0]}`
- **C-004** [G2-situation-prose/ASSEMBLE] target-z: `UAV swarm control context: 4 followers in grid formation, virtual leader holding at (-1, 22, 11) hea`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.0, -3.0, 5.0]}；输出 `{"mode": "swarm", "formation": "grid", "uav_ids": [1], "target": [-4.0, -3.0, 11.0], "advance": 4.0, "formatio`
- **C-005** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(-4,-3); action=gather; moderate_wind_`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.0, -3.0, 5.0]}；输出 `{"mode": "dumb", "uav_ids": [1], "command": "gather", "swarm_type": "single", "uav_drones": [1, 1, 1, 1, 1, 1,`
- **C-006** [G4-phase-label/ASSEMBLE] unparseable: `UAV 1, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [-4.0, -3.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": 1, "uav_position": [-4.0, -3.0, (1.0 + (uav_position[2] % 1.0)).01}`
- **C-007** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in grid formation, virtual leader holding at (24, 18, 6) head`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-3.0, -10.0, 5.0]}；输出 `{"mode": "single", "uav_ids": [3], "formation": "grid", "distance": 6.0, "header": [5.0, 0.0, 0.0], "followers`
- **C-008** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(-3,-10); action=gather; light_breeze_`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-3.0, -10.0, 5.0]}；输出 `{"mode": "dumb", "uav_ids": [3], "uav_drones": [8], "target": [-3.0, -10.0, 5.0], "action": "gather", "target_`
- **C-009** [G4-phase-label/ASSEMBLE] target: `UAV 3, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-3.0, -10.0, 5.0]}；输出 `{"mode": "single-agent", "uav_id": "3", "target": "-3.0, -10.0"}`
- **C-010** [G2-situation-prose/ASSEMBLE] unparseable: `UAV swarm control context: 4 followers in line formation, virtual leader holding at (39, -6, 11) hea`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [10.0, 4.0, 5.0]}；输出 `{"mode": "single", "formation": "line", "uav_ids": [3, 4], "sensors": [39.0, -6.0, 11.0], "heading": "ne north`
- **C-011** [G3-structured-summary/ASSEMBLE] unparseable: `Situation summary: context=swarm control; units=4; rendezvous=(10,4); action=gather; fresh_wind_from`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [10.0, 4.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "payload": [1.0, 4.0, 0.0, 5.0, 5.0, 5.0, 5.0, 5.0, `
- **C-012** [G4-phase-label/ASSEMBLE] target: `UAV 3 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [10.0, 4.0, 5.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "target": [10.0, 4.0]}`

