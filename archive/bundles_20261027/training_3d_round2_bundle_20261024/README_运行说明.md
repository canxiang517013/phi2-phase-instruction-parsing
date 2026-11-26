# 第二轮修复包：late 安全层阈值 + 参数边界（2026-10-24）

## 为什么需要第二轮

第一轮四臂（`results/3d_fix_arms_20261024/`）的结论：

1. prompt 修复生效：late 的越权参数从 172/172 降到 0；
2. 但 late 生效仍为 0：A 臂 51 次 late 咨询只有 2 次生效，B 臂 24 次全部被
   `minimum_effective_change` 拒绝；
3. 原因是 late 的平滑系数 0.25 × 幅度 1.03（“轻微”）= 0.75% 变化，低于 1% 阈值；
   同时 `w_position` 已到上限 2.0，提示词又没告诉 LLM 边界，它继续往同方向建议；
4. B 臂的性能提升来自 mid 生效次数从 23 增到 95（late 延后把 mid 拉长），不是 late 语义。

第二轮只改两处：

- **提示词带边界**：只列白名单参数时显示 `[allowed, min~max]`，并提示“已到边界的参数不要再往同方向调整”；
- **late 最小有效变化可配**：新增 `--late-min-effective-change`，Arm E 用 0.3%。

默认值保持 1.0%，旧结果可复现。

## 文件

| 文件 | 用途 |
|---|---|
| `experiment_core_3d.py` | 第二轮修复代码（唯一改动文件） |
| `config_reference_3d.json` | 新配置参考 |
| `test_round2_smoke.py` | 秒级自检（prompt 边界、late 阈值、执行器滞后） |
| `run_armE_latefix_3seeds.sh` | Arm E：prompt + late≥1600 + late 阈值 0.3%，3 seeds |
| `run_armE_10seeds_extension.sh` | Arm E 追加 7 个种子（同一目录、同代码） |
| `run_actuator_probe.sh` | 执行器课程对齐 probe（forced start 400 / 600，各 1 seed） |
| `SHA256SUMS.txt` | 本包校验 |

## 运行顺序

```bash
tmux new -s mappo3d
cd training_3d_round2_bundle_20261024
sha256sum -c SHA256SUMS.txt
python test_round2_smoke.py          # ALL PASS 再继续

# 1) Arm E 3 seeds（约 40 min）
bash run_armE_latefix_3seeds.sh

# 2) 机制门槛：late_applied 是否 > 0
python analyze_3d_protocol.py --results-dir results_3d_fix_late_threshold

# 3a) 若 late_applied > 0 且 3-seed 无退化：扩到 10 seeds（约 1.6 h）
bash run_armE_10seeds_extension.sh

# 3b) 若 late_applied 仍为 0：先查 rejection_reason，不要扩 10 seeds

# 4) 并行跑执行器 probe（约 22 min）
bash run_actuator_probe.sh
```

## 判定规则（事先写死）

**Arm E 3 seeds**

- `late_applied > 0` 且拒绝原因不是 `minimum_effective_change`：机制通过，进入 10 seeds；
- `late_applied == 0`：机制未通过，暂停扩跑，先定位（打印 late 的 safety_decisions）；
- 性能只作参考（n=3 不可能显著），重点看是否出现明显退化（编队 > A 臂 1.388 m 或成功率为 0）。

**Arm E 10 seeds**

- 与 `results_3d_paper` 的 baseline 10 seeds 配对（同协议、同环境、无修复）；
- 预先注册两个指标：`final_pairwise_error`、`auc_pairwise_error`；Holm 只在这两项上校正；
- `p_holm < 0.05` 且方向为负 → 记为“修复后 phase 优势成立”；
- 否则 → 3D 按饱和/负结果处理，不再加种子。

**执行器 probe**

- `FULL100 > 0`：课程对齐有效，用该 forced_start 跑 3 seeds（baseline + phase）；
- `FULL100 == 0` 但 ACQ100 仍能到 100%：降 leader 速度或加动作前馈；
- ACQ100 也到不了：tau=2.0 超出当前动作尺度，需要同时放大 `act_scale` 或缩短 episode 的初始距离。

## 注意

- 不要用新代码去续跑第一轮的 B 目录（`results_3d_fix_prompt_late`）：前 3 个 run 是旧 prompt，
  后 7 个会是新 prompt，混在一起无法解释。Arm E 用独立目录 `results_3d_fix_late_threshold`。
- Arm E 的 baseline 复用 `results_3d_fix_prompt`（3 seeds）/ `results_3d_paper`（10 seeds）；
  baseline 不使用 LLM，配置一致，复用合法。
- `test_round2_smoke.py` 只验证代码路径，不产生可报告结果。
