# v5_s20261029-Q4_K_M · phase 评测汇总（v2 六指标）

- 模型 `v5_s20261029-Q4_K_M.gguf` | n=200 | 2026-10-27 12:03:35 | 显存 3720MB | 耗时 34.1s

## 六指标总览

- 主指标（按 judge 类型）：**140/200 (70.0%, CI [63.3, 75.9])**
- schema 有效率：190/200 (95.0%, CI [91.0, 97.3])
- 非法动作率（schema 合法但包络外）：0/200 (0.0%, CI [0.0, 1.9])
- 延迟 ms：p50=167 p95=181 max=579

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 200/200 (100.0%, CI [98.1, 100.0]) |
| formation | 76/200 (38.0%, CI [31.6, 44.9]) |
| ids | 200/200 (100.0%, CI [98.1, 100.0]) |
| tx | 192/200 (96.0%, CI [92.3, 98.0]) |
| ty | 196/200 (98.0%, CI [95.0, 99.2]) |
| tz | 145/200 (72.5%, CI [65.9, 78.2]) |

- 坐标 MAE-x: 1.954 m (bootstrap 95% CI [0.457, 3.985], n=197)
- 坐标 MAE-y: 0.076 m (bootstrap 95% CI [0.000, 0.228], n=197)
- 坐标 MAE-z: 1.203 m (bootstrap 95% CI [0.873, 1.558], n=197)

## 按类别

| category | n | 主指标 | schema | 非法 |
|---|---|---|---|---|
| ASSEMBLE | 40 | 33/40 (82.5%, CI [68.0, 91.3]) | 37/40 | 0 |
| HOLD | 40 | 39/40 (97.5%, CI [87.1, 99.6]) | 40/40 | 0 |
| OBSTACLE_AVOID | 40 | 28/40 (70.0%, CI [54.6, 81.9]) | 40/40 | 0 |
| RECON | 40 | 40/40 (100.0%, CI [91.2, 100.0]) | 40/40 | 0 |
| RECONFIGURE | 40 | 0/40 (0.0%, CI [0.0, 8.8]) | 33/40 | 0 |

## 失败样例（前 12 / 60）

- **P-003** [ASSEMBLE/ood] target: `All units, change formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0, 5.0]}；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0]}`
- **P-010** [ASSEMBLE/ood] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 5.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [18.0, 0.0, 15.0]}`
- **P-022** [RECONFIGURE/in] target-z: `Squad, take cover.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-023** [HOLD/ood] target-x: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [3, 4], "target": [0.0, -15.0, 15.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [3, 4], "target": [-15.0, 0.0, 15.0]}`
- **P-024** [RECONFIGURE/in] target-z: `All units, form up.`
  - 期望 {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-025** [OBSTACLE_AVOID/ood] target-z: `UAV 1 and 4, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [1, 4], "target": [-10.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [1, 4], "target": [-10.0, 0.0, 5.0]}`
- **P-026** [RECONFIGURE/in] target-z: `All units, evade.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-030** [RECONFIGURE/in] target-z: `UAV 2, proceed.`
  - 期望 {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [15.0, 15.0, 5.0]}`
- **P-036** [RECONFIGURE/in] target-z: `UAV 3 and 4, tighten up.`
  - 期望 {"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "column", "uav_ids": [3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-039** [RECONFIGURE/in] target-z: `Team, gather.`
  - 期望 {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`
- **P-040** [OBSTACLE_AVOID/ood] target-z: `UAV 2 and 3, adjust formation.`
  - 期望 {"mode": "swarm", "formation": null, "uav_ids": [2, 3], "target": [-12.0, 0.0, 15.0]}；输出 `{"mode": "swarm", "formation": "line", "uav_ids": [2, 3], "target": [-12.0, 0.0, 5.0]}`
- **P-041** [RECONFIGURE/in] target-z: `Squad, respond to the situation.`
  - 期望 {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}；输出 `{"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 5.0]}`

