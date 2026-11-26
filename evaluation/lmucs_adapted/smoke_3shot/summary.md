# LMUCS adapted · 2D summary（adapted, 3-shot, not official）

- model: `qwen2.5_0.5b_drone_q4:latest` | shots=3 | seed=20261103
- testsets: ['basic', 'phase'] | n=20 | parser: strict: plain JSON or prose containing exactly one JSON object; reject markdown fences, multiple JSON objects, relative commands, empty output

## 六指标总览（基本/相位，robust 不计入）

| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |
|---|---:|---|---|---|---|
| basic | 10 | 2/10 (20.0%, CI [5.7%, 51.0%]) | 10/10 (100.0%, CI [72.2%, 100.0%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 174/200 |
| phase | 10 | 0/10 (0.0%, CI [0.0%, 27.8%]) | 8/10 (80.0%, CI [49.0%, 94.3%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 190/228 |
| **合计** | 20 | 2/20 (10.0%, CI [2.8%, 30.1%]) | 18/20 (90.0%, CI [69.9%, 97.2%]) | 0/20 (0.0%, CI [0.0%, 16.1%]) | 184/224 |

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 14/18 (77.8%, CI [54.8%, 91.0%]) |
| formation | 2/18 (11.1%, CI [3.1%, 32.8%]) |
| ids | 14/18 (77.8%, CI [54.8%, 91.0%]) |
| tx | 10/18 (55.6%, CI [33.7%, 75.4%]) |
| ty | 12/18 (66.7%, CI [43.7%, 83.7%]) |
| tz | 12/18 (66.7%, CI [43.7%, 83.7%]) |

## 坐标 MAE

- MAE-x: 12.158 m (n=19)
- MAE-y: 11.421 m (n=19)
- MAE-z: 3.368 m (n=19)

## 标注

本结果是 **adapted, 3-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。
robust 仅描述性，不进入主指标。
