# LMUCS adapted · 2D summary（adapted, 0-shot, not official）

- model: `qwen2.5_0.5b_drone_q4:latest` | shots=0 | seed=20261103
- testsets: ['basic', 'phase'] | n=20 | parser: strict: plain JSON or prose containing exactly one JSON object; reject markdown fences, multiple JSON objects, relative commands, empty output

## 六指标总览（基本/相位，robust 不计入）

| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |
|---|---:|---|---|---|---|
| basic | 10 | 0/10 (0.0%, CI [0.0%, 27.8%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 139/203 |
| phase | 10 | 0/10 (0.0%, CI [0.0%, 27.8%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 0/10 (0.0%, CI [0.0%, 27.8%]) | 102/180 |
| **合计** | 20 | 0/20 (0.0%, CI [0.0%, 16.1%]) | 0/20 (0.0%, CI [0.0%, 16.1%]) | 0/20 (0.0%, CI [0.0%, 16.1%]) | 139/180 |

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | n/a |
| formation | n/a |
| ids | n/a |
| tx | n/a |
| ty | n/a |
| tz | n/a |

## 坐标 MAE


## 标注

本结果是 **adapted, 0-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。
robust 仅描述性，不进入主指标。
