# LMUCS adapted · 2D summary（adapted, 3-shot, not official）

- model: `qwen2.5_0.5b_drone_q4:latest` | shots=3 | seed=20261103
- testsets: ['basic', 'phase', 'robust'] | n=600 | parser: strict: plain JSON or prose containing exactly one JSON object; reject markdown fences, multiple JSON objects, relative commands, empty output

## 六指标总览（基本/相位，robust 不计入）

| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |
|---|---:|---|---|---|---|
| basic | 240 | 205/240 (85.4%, CI [80.4%, 89.3%]) | 240/240 (100.0%, CI [98.4%, 100.0%]) | 0/240 (0.0%, CI [0.0%, 1.6%]) | 224/270 |
| phase | 200 | 0/200 (0.0%, CI [0.0%, 1.9%]) | 200/200 (100.0%, CI [98.1%, 100.0%]) | 0/200 (0.0%, CI [0.0%, 1.9%]) | 265/338 |
| **合计** | 440 | 205/440 (46.6%, CI [42.0%, 51.3%]) | 440/440 (100.0%, CI [99.1%, 100.0%]) | 0/440 (0.0%, CI [0.0%, 0.9%]) | 239/317 |

## 字段级准确率（有金标准条目）

| 字段 | 准确率 |
|---|---|
| mode | 386/440 (87.7%, CI [84.3%, 90.5%]) |
| formation | 297/440 (67.5%, CI [63.0%, 71.7%]) |
| ids | 412/440 (93.6%, CI [91.0%, 95.6%]) |
| tx | 245/440 (55.7%, CI [51.0%, 60.3%]) |
| ty | 251/440 (57.0%, CI [52.4%, 61.6%]) |
| tz | 245/440 (55.7%, CI [51.0%, 60.3%]) |

## 坐标 MAE

- MAE-x: 25.177 m (n=440)
- MAE-y: 26.057 m (n=440)
- MAE-z: 2.402 m (n=440)

## robust 描述性附录（不进主表）

| testset | n | schema 有效率 | unparseable | graceful | fabricated-safe | dangerous |
|---|---:|---|---:|---:|---:|---:|
| robust | 160 | 160/160 (100.0%, CI [97.7%, 100.0%]) | 0 | 0 | 75 | 25 |

## 标注

本结果是 **adapted, 3-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。
robust 仅描述性，不进入主指标。
