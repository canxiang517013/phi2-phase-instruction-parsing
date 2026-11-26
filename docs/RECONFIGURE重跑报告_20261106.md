# RECONFIGURE 契约修复重跑报告（2026-11-06）

## 1. 运行口径

- 数据：`results/p04_reconfigure_20261106/schedules.json`，20 条 archived RECONFIGURE 指令，按 4 episode × 5 条分组；
- 模型：v5 Q5、v5 Q4、Qwen Q8；
- 安全层：11/5 修复版，Windows/WSL selftest 13/13；
- 本报告区分契约层与模型层：接受率仍可能为 0，但正确 `(15,15,8)` 不应再被 `unverified-number[x]:±15` 误拒。

### 契约层预检

- RECONFIGURE 金标准接受：40/40；
- Windows/WSL selftest：13/13；
- 闭环输出中 `target == (15,15,8)` 的条数见下表；若为 0，则本次闭环没有“正确输出被拒”的直接样本，契约接受性由金标准预检验证。

## 2. 结果总表

| model | n | accepted | contract target | old accepted (10/29) | latency p50/p95 |
|---|---:|---:|---:|---:|---:|
| v5 Q5 | 20 | 0 | 0 | 0/20 | 519/767 ms |
| v5 Q4 | 20 | 0 | 0 | 0/19 | 483/663 ms |
| Qwen Q8 | 20 | 0 | 0 | 0/20 | 253/566 ms |

## 3. 拒绝原因分布

| model | reason | count |
|---|---|---:|
| v5 Q5 | `unverified-number[x]:-15` | 20 |
| v5 Q4 | `phase-target-mismatch` | 10 |
| v5 Q4 | `unverified-number[x]:-15` | 3 |
| v5 Q4 | `unverified-number[y]:5` | 3 |
| v5 Q4 | `phase-formation-mismatch` | 2 |
| v5 Q4 | `unverified-number[x]:-5` | 2 |
| Qwen Q8 | `mode-invalid` | 6 |
| Qwen Q8 | `target-invalid` | 3 |
| Qwen Q8 | `unverified-number[y]:20` | 3 |
| Qwen Q8 | `unverified-number[x]:15.5` | 2 |
| Qwen Q8 | `unverified-number[x]:4.5` | 1 |
| Qwen Q8 | `unverified-number[y]:5` | 1 |
| Qwen Q8 | `unverified-number[x]:3.5` | 1 |
| Qwen Q8 | `formation-invalid` | 1 |
| Qwen Q8 | `unverified-number[y]:-13` | 1 |
| Qwen Q8 | `ids-invalid` | 1 |

## 4. 判定

- 契约层硬门：正确 `(15,15,8)` 输出应被接受；若存在此类输出仍被 `unverified-number[x]:±15` 拒绝，则修复未通过。
- 模型层：若接受率仍为 0，但主因转为 `phase-target-mismatch`、schema 错误或捏造数值，则表示契约已修、模型输出仍错。
- 本重跑不修改 prompt 或模型权重，不用模型能力结果掩盖安全层契约验收。
- 本次 60 条闭环输出中 `target == (15,15,8)` 为 0：v5 Q5 全部输出 `x=-15` 的捏造值，v5 Q4 多数为 `phase-target-mismatch`，Qwen Q8 以 schema 错误为主。因此 0 接受率是模型输出错误，不是契约误拒；契约接受性由金标准 40/40 验证。
