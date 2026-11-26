# C 方向增强分配 40 集结果（2026-11-12）

- 总量：40 集 = 2 个速度层 × 4 方法 × 5 集
- 速度层：blue rule speed 0.50 / 0.60；red rule speed 0.95
- 动态更新：每 25 tick；episode 上限 180 tick
- `conditional_first_capture_step` 只在有捕获的 episode 中平均；无捕获 episode 不计入

## 方法总表（每方法 10 集）

| method | capture ep rate | captures | cond. first capture | collisions | invalid | switches | red win |
|---|---:|---:|---:|---:|---:|---:|---:|
| `greedy` | 1.00 | 1.00 | 46.0 | 0.00 | 3.00 | 0.00 | 0.00 |
| `nearest_dynamic` | 1.00 | 1.00 | 53.5 | 0.00 | 4.00 | 2.00 | 0.00 |
| `optimal` | 1.00 | 1.00 | 55.5 | 0.00 | 4.00 | 3.00 | 0.00 |
| `random` | 0.60 | 0.60 | 52.5 | 7.80 | 6.00 | 3.80 | 0.00 |

## 分速度结果（每 cell 5 集）

| speed | method | capture ep rate | captures | cond. first capture | collisions | invalid | switches |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.50 | `greedy` | 1.00 | 1.00 | 44.0 | 0.00 | 3.00 | 0.00 |
| 0.50 | `nearest_dynamic` | 1.00 | 1.00 | 52.0 | 0.00 | 4.00 | 2.00 |
| 0.50 | `optimal` | 1.00 | 1.00 | 53.0 | 0.00 | 4.00 | 3.00 |
| 0.50 | `random` | 1.00 | 1.00 | 51.4 | 7.40 | 6.00 | 3.80 |
| 0.60 | `greedy` | 1.00 | 1.00 | 48.0 | 0.00 | 3.00 | 0.00 |
| 0.60 | `nearest_dynamic` | 1.00 | 1.00 | 55.0 | 0.00 | 4.00 | 2.00 |
| 0.60 | `optimal` | 1.00 | 1.00 | 58.0 | 0.00 | 4.00 | 3.00 |
| 0.60 | `random` | 0.20 | 0.20 | 58.0 | 8.20 | 6.00 | 3.80 |

## 相对 nearest_dynamic 的差异

| method | capture delta | capture ep rate delta | collision delta | invalid delta | switch delta |
|---|---:|---:|---:|---:|---:|
| `greedy` | +0.00 | +0.00 | +0.00 | -1.00 | -2.00 |
| `nearest_dynamic` | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| `optimal` | +0.00 | +0.00 | +0.00 | +0.00 | +1.00 |
| `random` | -0.40 | -0.40 | +7.80 | +2.00 | +1.80 |
