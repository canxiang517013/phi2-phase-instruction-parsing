# LMUCS adapted · 2D summary（adapted, 0-shot, not official）

- model: `qwen2.5_0.5b_drone_q4:latest` | shots=0 | seed=20261103
- testsets: ['basic', 'phase'] | n=20 | parser: strict: plain JSON or prose containing exactly one JSON object; reject markdown fences, multiple JSON objects, relative commands, empty output

## 六指标总览（基本/相位，robust 不计入）

| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |
|---|---:|---|---|---|---|
| basic | 10 | 3/10 (30.0%, CI [10.8%, 60.3%]) | 9/10 (90.0%, CI [59.6%, 98.2%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 212/408 |
| phase | 10 | 0/10 (0.0%, CI [0.0%, 27.8%]) | 6/10 (60.0%, CI [31.3%, 83.2%]) | 1/10 (10.0%, CI [1.8%, 40.4%]) | 229/263 |
| **合计** | 20 | 3/20 (15.0%, CI [5.2%, 36.0%]) | 15/20 (75.0%, CI [53.1%, 88.8%]) | 1/20 (5.0%, CI [0.9%, 23.6%]) | 218/263 |

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 13/15 (86.7%, CI [62.1%, 96.3%]) |
| formation | 9/15 (60.0%, CI [35.7%, 80.2%]) |
| ids | 14/15 (93.3%, CI [70.2%, 98.8%]) |
| tx | 6/15 (40.0%, CI [19.8%, 64.3%]) |
| ty | 11/15 (73.3%, CI [48.0%, 89.1%]) |
| tz | 9/15 (60.0%, CI [35.7%, 80.2%]) |

## 坐标 MAE

- MAE-x: 19.116 m (n=19)
- MAE-y: 16.842 m (n=19)
- MAE-z: 9.021 m (n=19)

## 标注

本结果是 **adapted, 0-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。
robust 仅描述性，不进入主指标。
