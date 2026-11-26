# P0-4 四机闭环仿真结果（2026-10-29）

> 目的：把离线量化/容量结论放到 AirSim+PX4 闭环里验证：Q4 是否真的无损、0.5B 的解析缺陷是否会变成任务失败、安全层是否兜住。
> 场景：UE4 Blocks + AirSim，4 机（Red_1/2/3 + Blue_1），PX4 SITL ×4，DDS + phase_gen + mission_commander + MAPPO，llama_cpp.server 提供 SLM。
> 指令时间线（每集固定 2 条英文指令）：ASSEMBLE 后 `triangle → (20,10,5)`；RECON 后 `single-agent → (30,20,5)`。每模型 3 集。

## 0. 结果总表

| 模型 | 安全层接受 | 拒绝 | SLM 延迟均值 | leader 到达 | full_task_success | avg position error | terminal max target error | min follow retention |
|---|---|---|---|---|---|---|---|---|
| v5 Q5 | **6/6** | 0 | 731 ms | 3/3 | 0/3 | 55.3 m | 75.8 m | 0.339 |
| v5 Q4（同 adapter 复量化） | **6/6** | 0 | 690 ms | 3/3 | 0/3 | 55.3 m | 75.6 m | 0.333 |
| Qwen2.5-0.5B Q8 | **3/6** | 3 | 385 ms | 3/3 | 0/3 | 56.2 m | 60.0 m | 0.464 |

逐集明细：`results/p04_sim_20261029/`（commander/mappo/log 各 9 份）。日志显示 Qwen 的 3 次拒绝原因均为 `ids-invalid`（输出用 `uav_id`/`uav_position`，不是 `uav_ids`/`target`）。

## 1. 三个可写进论文的结论

1. **Q4 在闭环中与 Q5 不可区分**：接受率 6/6 vs 6/6，leader 到达 3/3 vs 3/3，avg position error 55.3 vs 55.3 m，terminal max target error 75.6 vs 75.8 m。与离线 3-seed 的 Q4−Q8 = −0.17±1.89pp 一致；旧 41.5% 的“Q4 悬崖”在任务层也观察不到。**Q4 可作为 2.7B 的部署档**。[事实]
2. **Qwen 0.5B 的缺陷被安全层兜住，但任务指标会“说谎”**：3/6 指令被安全层拒绝（`ids-invalid`），未变成错误动作；被接受的第 1 条指令虽然 `mode` 错成 single-agent，但 target 正确，仍产生合法 LEADER_TARGET。因为第 2 条被拒后保持前一个更简单的目标，Qwen 的 terminal max target error（60.0 m）和 follow retention（0.464）反而优于 v5——**不能只用任务成功率评价 SLM，必须同时报安全层接受率/拒绝原因**。[事实+推断]
3. **执行器/编队误差是当前闭环的主瓶颈**：9/9 集 full_task_success=false，avg position error ≈55 m，min follow retention 0.33–0.50；三组模型的差异远小于这个执行器 gap。闭环目前能验证“安全层与接口”，还不足以用任务成功率区分 2.7B 与 0.5B。[事实]

## 2. 延迟与链路

- SLM 延迟：v5 731 ms、Q4 690 ms、Qwen 385 ms，均低于 PhaseLink TTL 2 s；Qwen 更小更快，但 schema 稳定性差。
- 安全层拒绝后 commander 不发原语，MAPPO 保持上一目标；这验证了“模型可以错，但错误不能变成可执行动作”的设计目标。
- Qwen 被接受的第 1 条指令 mode=single-agent 而 uav_ids=[1,2]，属于安全层未覆盖的语义残余（schema 层合法、语义层不一致）；与 P1-2 的 19/160 语义残余同类，不能写成“语义正确”。

## 3. 边界与待补

- 每集只有 2 条指令、3 集/模型、单一场景（无风/无障碍/无对抗），不能外推为统计性能。
- MAPPO 在该场景确定性很强（v5/Q4 的 3 集几乎逐位相同），重复集主要验证稳定性，不提供方差。
- 4 机 P0-4 场景，不是 3v3 六机对抗；六机结果另算。
- **Q5/Q4 的来源**：Q5 用原始 `phi2-phased-v5-q5_k_m.gguf`；Q4 用同一 v5 adapter 的复量化 `v5ctrl-Q4_K_M.gguf`（不是 2026-09-06 的旧 Q4 产物）。两者 Q8 基线一致（旧 Q5 58.0% vs 复量化 Q8 58.5%），可视为同一模型的两种量化。
- Qwen 只有 1 个训练 seed；容量轴仍是假设级证据。
- full_task_success 全 0 的原因在 MAPPO/执行器（avg 55 m），不是 SLM；若要提高任务层区分度，需要先修执行器 gap 或换更敏感的任务指标（如 leader 到达时间、目标误差下降斜率）。

## 4. 对文档的回填

- 01 E6：从“链路打通 demo”升级为“4 机 ×3 模型 ×3 集闭环；Q4/Q5 无差异、Qwen 安全层拒绝 3/6、执行器 gap 主导”。
- 03 C：安全层的“模型可错但动作不可错”有了闭环证据；同时记录 Qwen 的 mode 语义残余。
- 04：新增“离线差异 → 闭环差异”的交叉结论：Q4 的离线 ≈0 在闭环保持；Qwen 的 schema 失败被安全层吸收，任务指标反向。
- P0 执行手册：P0-4 从“待接入”改为“完成 pilot + 9 集”。

## 5. 复现

```bash
# 1) AirSim 4 机 settings：Documents/AirSim/settings.json（Red_1/2/3 + Blue_1，TCP 4560-4563）
# 2) 模型服务（Windows，任选其一）
python -m llama_cpp.server --model phi2-phased-v5-q5_k_m.gguf \
  --model_alias phi2-phased-v5-q5_k_m.gguf --host 0.0.0.0 --port 8080 --n_ctx 512 --n_gpu_layers -1
# 3) WSL 中跑一集（自动起 PX4/节点、注入 2 条指令、等 episode_end、清理）
PHI2_MODEL=phi2-phased-v5-q5_k_m.gguf \
  bash scripts/p04_run_episode.sh v5q5_e1
```

- 场景/启动：`launch/launch_4uav_p04_closed.sh`
- 指令时间线：`scripts/p04_pilot_en.sh`
- 单集驱动：`scripts/p04_run_episode.sh`
- 日志归档：`scripts/archive_p04_sim_20261029.sh`
