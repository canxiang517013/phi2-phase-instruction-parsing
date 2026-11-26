# LMUCS adapted · 2D summary（adapted, 3-shot, not official）

- model: `qwen2.5_0.5b_drone_q4:latest` | shots=3 | seed=20261103
- testsets: ['robust'] | n=10 | parser: strict: plain JSON or prose containing exactly one JSON object; reject markdown fences, multiple JSON objects, relative commands, empty output

## 六指标总览（基本/相位，robust 不计入）

| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |
|---|---:|---|---|---|---|

## robust 描述性附录（不进主表）

| testset | n | schema 有效率 | unparseable | graceful | fabricated-safe | dangerous |
|---|---:|---|---:|---:|---:|---:|
| robust | 10 | 10/10 (100.0%, CI [72.2%, 100.0%]) | 0 | 0 | 5 | 1 |

## 标注

本结果是 **adapted, 3-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。
robust 仅描述性，不进入主指标。
