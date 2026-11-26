# P0-4 experiment A：20 集 ×6 指令 ×3 模型的闭环结果（2026-10-29）

> 目的：把“Q4 是否真的无损、0.5B 的解析缺陷会不会变成任务失败”做成命令级、可统计的闭环实验。
> 场景：UE4 Blocks + AirSim，4 机 Red_1/2/3 + Blue_1；PX4 SITL ×4；DDS + mission_commander + MAPPO；llama_cpp.server 提供 SLM。
> 指令：20 个固定 schedule，每个 6 条，覆盖 phase_200 的 ASSEMBLE/HOLD/RECON/RECONFIGURE/OBSTACLE_AVOID 各 1 条 + basic_240 1 条；同一 schedule 复用于三个模型，命令级比较是配对的。
> 模型：v5 Q5、v5 Q4（同一 v5 adapter 的复量化 `v5ctrl-Q4_K_M.gguf`）、Qwen2.5-0.5B Q8。

## 0. 主结果

| 模型 | 命令数 | 接受 | 拒绝 | 缺失 | 接受率 (95% CI) | 延迟 p50/p95 |
|---|---|---|---|---|---|---|
| v5 Q5 | 120 | 61 | 59 | 0 | **50.8% [42.0, 59.6]** | 613 / 781 ms |
| v5 Q4 | 120 | 62 | 54 | 4 | **53.4% [44.4, 62.3]** | 651 / 742 ms |
| Qwen2.5-0.5B Q8 | 120 | 23 | 96 | 1 | **19.3% [13.2, 27.3]** | 293 / 427 ms |

配对 McNemar（同 episode、同命令位）：

| 对比 | both accept | A only | B only | both reject | exact p |
|---|---|---|---|---|---|
| v5 Q5 vs v5 Q4 | 49 | 10 | 13 | 44 | **0.678** |
| v5 Q5 vs Qwen Q8 | 20 | 40 | 3 | 56 | **3.0e-9** |
| v5 Q4 vs Qwen Q8 | 19 | 42 | 4 | 50 | **5.1e-9** |

逐类接受率：

| category | v5 Q5 | v5 Q4 | Qwen Q8 |
|---|---|---|---|
| ASSEMBLE | 12/20 | 13/20 | 5/20 |
| HOLD | 18/20 | 19/20 | 4/20 |
| RECON | 4/20 | 3/19 | 0/20 |
| OBSTACLE_AVOID | 7/20 | 9/20 | 2/20 |
| RECONFIGURE | **0/20** | **0/19** | 0/20 |
| basic/single-agent | 7/7 | 5/5 | **0/7** |
| basic/swarm（5 类） | 13/13 | 14/14 | **12/12** |

逐集指标（20 集；terminal max err 取中位数，剔除 1e8 哨兵）：

| 模型 | leader 到达 | formation complete | full_task_success | avg pos err | terminal max err | min follow |
|---|---|---|---|---|---|---|
| v5 Q5 | 16/20 | 16/20 | 0/20 | 57.0 m | 56.0 m | 0.399 |
| v5 Q4 | 17/20 | 17/20 | 0/20 | 57.1 m | 55.1 m | 0.438 |
| Qwen Q8 | 9/20 | 13/20 | 0/20 | 62.3 m | 76.6 m (n=18) | 0.237 |

## 1. 关键发现

1. **Q4 在命令级闭环中与 Q5 等价**：50.8% vs 53.4%，McNemar **p=0.678**；逐类、逐集指标都在噪声内。与离线 3-seed 的 −0.17±1.89pp 一致；旧 41.5% 的“Q4 悬崖”在闭环中也观察不到。[事实]
2. **Qwen 0.5B 显著更差**：19.3% vs 50.8%（p=3.0e-9），差距集中在 RECON（0/20）、HOLD（4/20）、single-agent basic（0/7）和 OBSTACLE（2/20）；swarm basic 仍 12/12。拒绝原因以 `ids-invalid`（33）、`formation-invalid`（16）、`target-invalid`（12）、`unparseable-json`（8）为主——与 B1b 的 schema 键名漂移一致。[事实]
3. **RECONFIGURE 是部署契约缺口，不是模型失败**：三个模型都是 0/19–20，拒绝原因几乎全是 `unverified-number[x]:±15`。phase_200 的 RECONFIGURE 期望 target 是常量 [15,15,8]，但 phase 串 `RECONFIGURE@grid` 不含坐标，安全层的 x 轴契约常量为空，**即使模型输出与期望一致也会被拒**。相位派生原语仍把 formation 下发给 MAPPO，系统功能不受影响，但 NL 动作永远进不了执行链。这是需要在部署前修的安全层/相位契约问题。[事实+推断]
4. **RECON/OBSTACLE 的拒绝是真正的模型错误**：v5 的 `phase-target-mismatch` 在 RECON 14/20、OBSTACLE 7/20；Q4 为 9/19、8/20。模型输出的目标与相位坐标不一致，安全层拒绝。HOLD 和 basic/swarm 基本全过。[事实]
5. **Q4 的错误模式与 Q5 不同，但净值相同**：v5 的拒绝以 `unverified-number[x]:-15` 为主（22 次），Q4 以 `x:15`（13 次）和 `target-invalid`（16 次）为主；接受率相同。量化改变的是错误的“形状”，不是错误的总量。[事实]
6. **full_task_success 仍然 0/20**：leader 到达 16–17/20，但编队/执行器误差（avg 57 m）使完整任务成功为 0。任务层指标仍不能单独评价 SLM；命令级接受率才是本实验的主指标。[事实]

## 2. 安全层旁路影子检查（拒绝的命令如果被放行会怎样）

| 模型 | 拒绝数 | schema-invalid（本来也无法执行） | schema-valid | 其中包络/ID 违规 |
|---|---|---|---|---|
| v5 Q5 | 59 | 6 | 53 | 1 |
| v5 Q4 | 54 | 16 | 38 | 0 |
| Qwen Q8 | 96 | 61 | 35 | 0 |

- 绝大多数拒绝是 **schema/溯源/相位一致性** 问题，不是“越界危险动作”；真正包络/ID 违规的只有 v5 的 1 条。安全层的价值主要是“防语义错动作”，不是“防越界”。[事实]
- Qwen 的 61 条 schema-invalid 说明即使旁路，安全层也只能把它们记为不可执行；不存在“放行后 Qwen 会执行危险动作”的证据。这一点要写清楚，避免夸大安全层的作用。[推断]

## 3. 协议与偏差

- 20 集/模型，6 条/集；共 360 条命令，其中 Q4 缺 4 条、Qwen 缺 1 条（episode 提前结束/未记录），按实际记录计。
- v5/Q4 的 `episode_ticks` 上限 1500，但通常 leader 到达后提前结束（约 170–300 ticks）。Qwen 后 14 集为控制时长设 `EPISODE_TICKS=600`（前 6 集 1500）；6 条命令在开始后 10 s 内全部发出，**命令级接受率不受影响**，逐集指标只作参考。
- RECONFIGURE 的 0% 是契约缺口，不应写成模型能力结论；修 `PHASE_DERIVED_CONSTANTS` 或让 phase 串携带坐标后需要重跑该类。
- 4 机、单一 Blocks 场景、无风/无障碍/无对抗；不能外推为统计性能。
- Q4/Q5 的接受率 CI 约 ±9pp，只能支持“无可检测差异”，不能支持“严格等价”。
- Qwen 只有 1 个训练 seed；容量轴仍是假设级证据。

## 4. 与之前 9 集的关系

- 之前的 9 集（2 条手写指令/集）是 pilot：证明链路能跑、安全层能兜住错误。
- 本实验把命令级样本从 18 条增到 360 条、覆盖 5 个相位 + 6 类 basic、跨模型配对，并区分了“模型错误”（RECON/OBSTACLE）与“契约错误”（RECONFIGURE）。**论文用本实验，9 集只作 pilot 引用。**

## 5. 复现

```bash
# 1) 生成 schedules（20×6，固定 seed 20261029）
python evaluation/gen_p04_schedules.py > results/p04_sim_A/schedules.json
# 2) 起模型服务（v5 Q5 / v5ctrl-Q4 / qwen05b-v5-Q8）
python -m llama_cpp.server --model <gguf> --model_alias <alias> \
  --host 0.0.0.0 --port 8080 --n_ctx 512 --n_gpu_layers -1
# 3) 批量 20 集
PREFIX=A_v5 START=0 END=19 PHI2_MODEL=phi2-phased-v5-q5_k_m.gguf \
  bash scripts/p04_run_A_batch.sh
# 4) 汇总
python evaluation/analyze_p04_A.py
```

- schedule：`evaluation/gen_p04_schedules.py`
- 单集驱动：`scripts/p04_episode_driver.py`
- 单集封装：`scripts/p04_run_episode_A.sh`
- 批量：`scripts/p04_run_A_batch.sh`
- 分析：`evaluation/analyze_p04_A.py`
- 日志：`results/p04_sim_A/logs/`（commander/mappo/driver 各 60 份）

## 6. 2026-11-06 契约修复后 RECONFIGURE 重跑

- 新目录：`results/p04_reconfigure_20261106/`，不覆盖本文件 10/29 数据；
- 三模型各 20 条 RECONFIGURE，4 episode × 5 条；
- 新安全层：Windows/WSL selftest 13/13，RECONFIGURE 金标准 40/40 接受；
- 闭环接受率仍为 0/20（三模型）；
- 反拒绝原因已迁移：
  - v5 Q5：20/20 `unverified-number[x]:-15`（输出捏造 -15，不是契约误拒）；
  - v5 Q4：10/20 `phase-target-mismatch`，其余为捏造数值/formation 不匹配；
  - Qwen Q8：schema 错误为主（mode/target/ids/formation）；
- 60 条闭环输出中没有一条等于 `(15,15,8)`，因此“正确输出是否被拒”由金标准预检验证，而不是由本次模型输出验证；
- 结论：`unverified-number[x]:±15` 契约缺口已修复；残余 0 接受率是模型输出错误，不是安全层误拒。详见 `docs/RECONFIGURE重跑报告_20261106.md`。
