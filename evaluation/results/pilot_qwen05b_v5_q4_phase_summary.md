# pilot_qwen05b_v5_q4 · phase 评测汇总

- 模型: `qwen05b-v5-Q4_K_M.gguf` | n=10 | 2026-11-05 12:09:24
- 显存(加载后总量): 3932MB | 耗时 2.0s

## 总体

- 主指标（basic=精确匹配 / phase=规则容差）：**4/10 (40.0%, CI [16.8, 68.7])**
- 次级（指令主体 mode+uav_ids）：4/10 (40.0%, CI [16.8, 68.7])
- JSON 解析失败: 2/10
- 延迟 ms: mean=201 p50=189 max=382

## 按 split

| split | n | 主指标 |
|---|---|---|
| seen | 2 | 1/2 (50.0%, CI [9.5, 90.5]) |
| in-range-unseen | 4 | 2/4 (50.0%, CI [15.0, 85.0]) |
| ood | 4 | 1/4 (25.0%, CI [4.6, 69.9]) |

## 按类别

| category | n | 主指标 | subject_ok |
|---|---|---|---|
| ASSEMBLE | 4 | 0/4 (0.0%, CI [0.0, 49.0]) | 1/4 |
| HOLD | 4 | 3/4 (75.0%, CI [30.1, 95.4]) | 1/4 |
| OBSTACLE_AVOID | 1 | 1/1 (100.0%, CI [20.7, 100.0]) | 1/1 |
| RECON | 1 | 0/1 (0.0%, CI [0.0, 79.3]) | 1/1 |

## 失败样例（前 10 / 共 6）

- **P-001** [ASSEMBLE/in-range-unseen] target: `Everyone, scout ahead.`
  - 期望 target=[0.0, -10.0, 5.0]；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [0.0, 10.0]}`
- **P-003** [ASSEMBLE/ood] target: `All units, change formation.`
  - 期望 target=[-30.0, 8.0, 5.0]；输出 `{"mode": "single-agent", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [-30.0, 8.0]}`
- **P-005** [HOLD/seen] unparseable: `UAV 2, proceed.`
  - 期望 target=[-2.0, -6.0, 9.0]；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [2], "target": [-2.0, -6.0, 9.0}`
- **P-006** [ASSEMBLE/ood] unparseable: `UAV 1, continue.`
  - 期望 target=[12.0, -9.0, 5.0]；输出 `{"mode": "single", "formation": "free", "uav_ids": [1], "target": [12.0, -9.0}`
- **P-009** [RECON/in-range-unseen] target-z: `All units, execute.`
  - 期望 target=[142.0, 171.0, 15.0]；输出 `{"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [142.0, 171.0, 5.0]}`
- **P-010** [ASSEMBLE/ood] target: `UAV 2, proceed.`
  - 期望 target=[18.0, 0.0, 5.0]；输出 `{"mode": "single", "uav_id": "2", "distance": "18.0"}`

