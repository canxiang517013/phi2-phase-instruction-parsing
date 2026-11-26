# LMUCS adapted · 2D summary（adapted, 3-shot, not official）

- model: `qwen2.5_0.5b_drone_q4:latest` | shots=3 | seed=20261103
- testsets: ['basic', 'phase'] | n=20 | parser: strict: plain JSON or prose containing exactly one JSON object; reject markdown fences, multiple JSON objects, relative commands, empty output

## 六指标总览（基本/相位，robust 不计入）

| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |
|---|---:|---|---|---|---|
| basic | 10 | 5/10 (50.0%, CI [23.7%, 76.3%]) | 10/10 (100.0%, CI [72.2%, 100.0%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 185/325 |
| phase | 10 | 0/10 (0.0%, CI [0.0%, 27.8%]) | 10/10 (100.0%, CI [72.2%, 100.0%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 218/284 |
| **合计** | 20 | 5/20 (25.0%, CI [11.2%, 46.9%]) | 20/20 (100.0%, CI [83.9%, 100.0%]) | 0/20 (0.0%, CI [0.0%, 16.1%]) | 206/284 |

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 17/20 (85.0%, CI [64.0%, 94.8%]) |
| formation | 10/20 (50.0%, CI [29.9%, 70.1%]) |
| ids | 18/20 (90.0%, CI [69.9%, 97.2%]) |
| tx | 10/20 (50.0%, CI [29.9%, 70.1%]) |
| ty | 11/20 (55.0%, CI [34.2%, 74.2%]) |
| tz | 11/20 (55.0%, CI [34.2%, 74.2%]) |

## 坐标 MAE

- MAE-x: 21.750 m (n=20)
- MAE-y: 22.000 m (n=20)
- MAE-z: 2.150 m (n=20)

## 标注

本结果是 **adapted, 3-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。
robust 仅描述性，不进入主指标。
