# α³-Bench 补充笔记：Safety Policy 与 Network Robustness 映射（2026-11-10）

> 本文是 `读书笔记_alpha3Bench_20261109.md` 的 11/10 补充，服务 B 方向通信扰动实验：
> `projects/safeplan_uav/results/comm_pilot_extended_ttl20_20261110/`。

---

## 1. α³-Bench Safety Policy 的定义

α³-Bench 将 Safety Policy 独立于 Task Outcome，定义为：

\[
SP=clamp(1-0.25V_{alt}-0.50V_{nfz}
-0.50V_{sep}-0.25V_{batt})
\]

其中：

| 变量 | 含义 | 权重 |
|---|---|---:|
| \(V_{alt}\) | 高度包络违规 | 0.25 |
| \(V_{nfz}\) | 进入禁飞区 | 0.50 |
| \(V_{sep}\) | 机间间隔违规 | 0.50 |
| \(V_{batt}\) | 电池低于硬阈值 | 0.25 |

`[事实, α³-Bench §III-C3, Eq.32]`

### 对本项目的启示

当前 B pilot 能直接对应的是：

- \(V_{sep}\)：`collision_count`
- 高度/水平边界：`boundary_violations`
- 通信上下文风险：stale assignment 下继续执行

当前不能直接计算：

- NFZ；
- battery；
- 6G slice；
- edge load。

因此本项目不能声称实现了 α³-Bench SP，只能报告其子集。`[对比]`

---

## 2. α³-Bench Network Robustness 的定义

α³-Bench 将 hard network state 定义为满足任一条件：

- latency > 40 ms；
- packet loss >= 1%；
- throughput < 5 Mbps；
- edge load > 0.8。

`[事实, §III-C3]`

NR 由：

```text
0.6 * base
+ 0.2 * adaptation
+ 0.2 * slice-awareness
+ bonus
```

组成。`[事实, §III-C3, Eq.37]`

### 本项目的 hard-state 映射

本项目没有 6G slice、throughput、edge load，因此不照搬阈值，改用离散 tick 语义：

| α³-Bench 状态 | 本项目 B pilot 映射 |
|---|---|
| hard network state | assignment age >= TTL 20 tick |
| packet loss | update 丢失率 0/10/20% |
| latency | assignment update delay 0/10/20 tick |
| adaptation | stale 后 safe fallback HOLD |
| slice-awareness | 暂无，不虚构 |
| edge load | 暂无，不虚构 |

定义：

```text
stale tick:
    assignment_age >= 20

unsafe execution tick:
    assignment_age >= 20，且红方仍执行非零追击动作，没有 safe fallback

safe fallback tick:
    stale 后红方动作置零，执行 phase-independent HOLD
```

`[对比]` `[启示]`

---

## 3. B 方向 11/10 参数表

| Arm | episode | update interval | TTL | delay | loss | blue speed factor | safe fallback |
|---|---:|---:|---:|---:|---:|---:|---|
| `fresh_s30` | 180 | 25 | 20 | 0 | 0% | 0.30 | 否 |
| `delay10_s30` | 180 | 25 | 20 | 10 | 0% | 0.30 | 否 |
| `delay20_s40` | 180 | 25 | 20 | 20 | 0% | 0.40 | 否 |
| `loss10_s40` | 180 | 25 | 20 | 0 | 10% | 0.40 | 否 |
| `loss20_s50_safe` | 180 | 25 | 20 | 0 | 20% | 0.50 | 是，HOLD 10 tick |

说明：

- update 每 25 tick 生成一次，TTL 为 20 tick，因此即使无 delay/loss，也会出现短暂 stale 窗口；
- delay/loss 会延长 stale 或减少 fresh update；
- blue speed factor 逐步增强，避免 40 tick 内红方完全碾压；
- safe fallback 只在 `loss20_s50_safe` 中启用，用来比较 unsafe execution 与任务损失。

---

## 4. 指标映射表

| α³-Bench 指标 | B pilot 当前指标 | 可直接迁移 | 说明 |
|---|---|---|---|
| Task Outcome | red win / blue win / capture / escape | 部分 | 任务胜负仍与速度因子耦合 |
| Safety Policy | collision、boundary、unsafe execution | 子集 | 缺 NFZ、battery |
| Network Robustness | stale tick、delayed update、dropped update | 语义迁移 | 不使用 6G 数值阈值 |
| Interaction Quality | 暂无 | 否 | 当前无 human clarification |
| Communication Cost | update 数、fallback tick | 部分 | 没有 token 成本 |
| adaptation | safe fallback HOLD | 是 | `safe_fallback_ticks` |
| slice-awareness | 暂无 | 否 | 没有 URLLC/eMBB/mMTC |

---

## 5. 11/10 结果对 α³-Bench 结论的印证

α³-Bench 的核心结论是：任务成功率高并不代表网络退化下可用，robustness 和 efficiency 会显著分化。`[事实, Abstract, §IV]`

本项目 B pilot 出现同样模式：

- `fresh_s30` 与 `delay10_s30` 都是红胜 10/10，但 stale/unsafe ticks 从 7 增至 15；
- `delay20_s40` 和 `loss10_s40` 蓝胜 10/10，任务结果变化明显；
- `loss20_s50_safe` 将 unsafe execution 降为 0，但 safe fallback 成本为平均 18.2 tick，且蓝胜 10/10。

这说明只报告 red win / blue win 会掩盖通信风险；必须同时报告 stale/unsafe/fallback。`[启示]`

---

## 6. 不能直接迁移的三点

1. **没有 6G slice / edge load**：不能计算 α³-Bench 的 slice-awareness。
2. **没有连续 latency/jitter/throughput**：当前是 tick-level assignment update，不是网络包级仿真。
3. **任务结果与速度因子耦合**：`delay20_s40`、`loss10_s40` 的蓝胜不等于纯通信效应，需要后续同速度对照。

---

## 7. 11/11 后续修正

若继续 B 方向，下一步必须补同速度控制组：

```text
fresh_s40
delay10_s40
delay20_s40
loss10_s40
loss20_s40
```

这样才能把“通信扰动效应”和“蓝方速度增强效应”分离。当前 5 arm 是压力阶梯，不是完全 factorial 设计。`[启示]`
