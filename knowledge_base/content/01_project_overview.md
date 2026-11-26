# 01 项目总览：相位感知 LLM × 云-边 UAV 集群

> 唯一数字源：`docs/01_实验基座_20261027.md`；约束源：`docs/00_投稿约束卡_20261027.md`；缺口源：`docs/05_补实验清单_20261027.md`。
> 本文是知识库的“项目地图”，不替代上述三份文档；所有数字在文末标注证据路径。

## 1. 一句话

在云-边 UAV 集群中，把长态势压缩成 **10-token 相位协议**，让 2.7B 端侧 SLM（Phi-2 QLoRA + 五档 GGUF）解析成结构化动作，再经 **parser 外五层安全层 + PhaseLink** 进入 MAPPO/PX4 闭环；论文主线是“语义接口 + 量化边界 + 安全执行”，3D 负结果只作迁移性边界。

## 2. 系统架构

```
云端 LLM / 规则引擎
  └─ 长态势 → 10-token phase（ASSEMBLE/HOLD/RECON/RECONFIGURE/OBSTACLE_AVOID + 对抗 token）
       └─ PhaseLink（timestamp + TTL 2s + 3s 退化 + 重放拒收）
            └─ 端侧 mission_commander
                 ├─ Phi-2 v5 Q5/Q4 / Qwen2.5-0.5B / LMUCS
                 ├─ SafetyLayer（schema → 包络 → 分轴数值溯源 → 相位一致）
                 └─ /mission/primitive
                      └─ MAPPO（共享 actor + 集中 critic，CTDE）
                           └─ PX4 Offboard ×N
                                └─ AirSim（Blocks，4/6 机）
```

## 3. 五块内容

### A. 相位协议 + G1–G7 因果链

- **解决什么问题**：长态势在端侧 2.7B 上不可解析；需要把“态势→动作”的语义瓶颈显式化，而不是让 LLM 直接吃长文本。
- **方法**：10-token 相位语法；云端压缩；端侧固定短格式解析；G1–G7 七组对照把“长度/格式/相位语义”拆开。
- **最强证据**：G2 散文 0/80 → G3 同长结构化 8.8–12.5% → G4 相位标签 55.0%（+55pp）；G5 随机标签 63–70% 被跟随（相位是真语义信号）；G6 错误标签 100% 捏造、0 graceful；G7 长样本重训 0→57% 但 basic 100→82.9%（固定预算挤占）。
- **状态**：主贡献 A；离线证据完整，单模型、小 n（G3/G4 80 条/组）；无外部公平基线（B1b 已补 0.5B 单 seed）。
- **未解决**：G3/G4 多模型/多 seed；v7 语法参数化未实施；相位准确率≠闭环性能；B1b 只有 1 seed。

### B. 五档量化边界 + 复现审计

- **解决什么问题**：端侧 2.7B 能否压到 Q4；旧“Q4 悬崖”是否真实；量化结论能否跨 seed/环境复现。
- **方法**：FP16/Q8/Q6/Q5/Q4 ×3 训练 seed ×600 条；同 adapter 复量化；逐轴（x/y/z）分析；0.5B 容量对照；McNemar/Wilson/seed 方差。
- **最强证据**：服务器 3 seeds（39/39）Q4−Q8 phase = **−0.17 ± 1.89pp**，0/3 显著；basic 最低 **97.9%**；Q8 phase 跨 seed **68.0–93.0%**；同名义 seed 本地 54.5% vs 服务器 93.0%；旧 16.5pp 来自单个 2026-09-06 GGUF，同 adapter 复量化仅 −6.0pp；B1b 0.5B Q4−Q8 **−14.0pp**（单 seed）。
- **状态**：主贡献 B，但已从“Q4 悬崖”降级为“2.7B 上无可检测代价 + 复现审计 + 容量轴假设”；旧悬崖与本地 z ~5pp 不可复现。
- **未解决**：0.5B 多 seed；旧 GGUF 构建记录缺失；跨环境方差大；D4 本地 4-bit 与服务器 GGUF 不可横比。

### C. parser 外安全层 + PhaseLink

- **解决什么问题**：端侧模型不会拒绝错误高层标签，会把坏标签变成可执行动作；断连时不能继续执行陈旧指令。
- **方法**：五层确定性安全层（schema/包络/分轴数值溯源/ID 溯源/相位-动作一致）；PhaseLink（TTL 2s、3s 退化、相位无关悬停、重放拒收）；P0-4 闭环 60 集。
- **最强证据**：危险指令拦截 100%、basic 误拦 0/240；robust_160 语义残余 25/160→**13/160**（9 bad-phase + 4 long-context）；实验 A 60 集/360 命令：v5 Q5 接受 **50.8%**、Q4 53.4%（p=0.678）、Qwen **19.3%**（p=3.0e-9）；被拒命令未产生错误动作；RECONFIGURE 三类模型均 0/19–20，原因是 `unverified-number[x]:±15` 的契约缺口，不是模型失败。
- **状态**：主贡献 C；语料 + SITL 级；安全≠语义正确（Qwen 被接受命令仍有 mode 残余）。
- **未解决**：RECONFIGURE 契约；13/160 残余；无实机/对抗长跑；安全层主要防语义错动作，不是防越界（影子检查仅 1 条包络违规）。

### D. 3D 饱和/负结果与迁移边界

- **解决什么问题**：phase 元控制能否从 2D 指令解析迁移到 3D 编队，并提升性能。
- **方法**：3D 四面体环境（20 维观测、3 维动作、课程学习）；5 方法 ×10 seed；四臂 A–D、Arm E、F/G 2×2、F10；执行器一阶滞后 τ=2.0；2D→3D 桥接对拍。
- **最强证据**：5 方法 ×10 seeds **全部 100% 成功、0 碰撞、80 项 Holm 0 显著**；phase vs baseline 编队 −0.247 m（p=0.063）；F10 −0.364 m（p_holm=0.210）；Arm E 2.416 vs 1.613（p_holm=0.0044，组合负效应）；tau=2.0 下 FULL=0、ACQ=100%，降速 0.5/0.7 仍 FULL=0。
- **状态**：边界 D，只写 Discussion/Limitations；3-seed −18.5% 已撤回；3v3 六机未联调。
- **未解决**：任务饱和、指标不敏感；F10 需 ~25 seed 才有 80% 功效；bounds 提示陷阱未形式化；执行器需前馈；3v3 无实验。

### E. 工程链路与可复现性

- **解决什么问题**：端到端可跑、可复现、可交付；云端→端侧→PX4/AirSim 全链路。
- **方法**：600 条冻结集 + 隔离校验 + 固定 seed；QLoRA→merge→GGUF 五档；llama.cpp/llama_cpp.server；PX4 SITL/AirSim 4 机；服务器 3-seed 矩阵；P0-4 60 集；MANIFEST/SHA256 归档。
- **最强证据**：P0-1 7/10 seed 定量一致；P0-4 14 集 pilot + 60 集实验 A；服务器 39/39；B1b 600 条；`results/` 各目录有 README/MANIFEST（部分待补）。
- **状态**：链路完整；执行器/编队 gap 使 60/60 full_task_success=false（avg 57–62 m）。
- **未解决**：执行器 gap；Qwen schema 键漂移；RECONFIGURE；6 机未跑；v7/Jetson/实机缺失；部署脚本漂移。

## 4. 实验地图（E1–E18）

| ID | 内容 | 代码/入口 | 结果 | 状态 |
|---|---|---|---|---|
| E1 | 师兄 MAPPO 复现 | `phase-aware-repro/scripts/*` | 43 runs，7/10 seed 一致 | 完整 |
| E2 | 五档量化 ×3 seeds | `src/evaluation/run_matrix.py`、`eval_run.py` | 服务器 39/39，Q4−Q8 −0.17±1.89pp | 完整 |
| E3 | G1–G7 因果消融 | `gen_causal.py`、`eval_run.py` | G2 0→G4 55%，G6 100% 捏造 | 完整（单模型） |
| E4 | 安全层规则 | `src/common/safety_layer.py` | 拦截 100%、误拦 0/240、残余 13/160 | 完整（语料） |
| E5 | PhaseLink 故障 | `phase_link.py`、`run_comm_pilot.py` | 五场景 pilot | pilot |
| E6 | 2D 闭环实验 A | `mission_commander_node.py`、`p04_*` | 60 集/360 命令；Q5 50.8% vs Q4 53.4%；Qwen 19.3% | 完整命令级 |
| E7 | 2v2 对抗 | `referee_node.py`、`phase_generator_adv.py` | red_wins 4.6 m，单次 | pilot |
| E8 | 3D 3-seed | `experiment_core_3d.py` | −18.5% | 已撤回 |
| E9 | 3D 5 方法×10 seed | 同上 | 50/50 100% 饱和 | 完整（负结果） |
| E10 | 3D 四臂 A–D | 同上 | 18 runs | pilot |
| E11 | Arm E 10 seed | 同上 | 组合负效应 p_holm=0.0044 | 完整（3D 归因） |
| E12 | F/G 归因 | 同上 | bounds 主因 | pilot |
| E13 | F 10 seed | 同上 | Δ−0.364，p_holm=0.210 | 完整（边界） |
| E14 | 执行器滞后 probe | 同上 | tau=2.0 FULL=0 | pilot |
| E15 | 3v3 六机 | `referee_3v3.py`、`phase_generator_3v3.py` | 无联调 | 不可引用 |
| E16 | v6.1/6.2/6.3 数据修复 | `train_qlora_v6lc.py` | v6.3 修复机号 bug | 训练完成 |
| E17 | D4 门禁 | `eval_run.py` | 本地 4-bit basic 100%、phase 73% | 完整（本地） |
| E18 | 外部基线 B1/B1b/B2 | `eval_ollama_baseline.py`、`train_qlora.py` | B1 0%；B1b Q8 35.5/1.7%；B2 EM 85.49/CA 91.34 | 部分（B1b 单 seed） |

## 5. 方法地图（M1–M13）

| ID | 方法 | 项目落点 |
|---|---|---|
| M1 | MAPPO/CTDE | `src/training/experiment_core_3d.py`、`src/nodes/edge/mappo_policy_node.py` |
| M2 | 相位协议 | `src/common/phase_rules.py` |
| M3 | 云端元控制 | `src/nodes/cloud/phase_generator*.py` |
| M4 | Phi-2 QLoRA | `src/training/train_qlora.py` |
| M5 | 五档量化 | `src/evaluation/run_matrix.py` + llama.cpp |
| M6 | SafetyLayer | `src/common/safety_layer.py` |
| M7 | PhaseLink | `src/common/phase_link.py`、`p04_link.py` |
| M8 | PX4/AirSim | `launch/` + `src/nodes/edge/` |
| M9 | 3D 四面体环境 | `src/training/experiment_core_3d.py` |
| M10 | 一阶执行器滞后 | 同上 τ 参数 |
| M11 | TANet-TD3 | **未实现**，仅文献笔记 |
| M12 | 统计（Wilson/McNemar/置换/Holm） | `scripts/analyze_3d_protocol.py`、`eval_run.py` |
| M13 | 3v3 裁判 | `src/nodes/referee/referee_3v3.py` |

## 6. 未解决问题（按严重度）

| 问题 | 严重度 | 现状/证据 | 建议 |
|---|---|---|---|
| RECONFIGURE 契约缺口 | 高 | 三类模型 0/19–20，`unverified-number[x]:±15`；phase 串无坐标、x 轴无常量 | 修 `PHASE_DERIVED_CONSTANTS` 或 phase 携带坐标；重跑该类 |
| 执行器/编队 gap | 高 | 60/60 full_task_success=false，avg 57–62 m；tau=2.0 FULL=0 | 前馈/降速/改成功判据；否则任务成功率不能作主指标 |
| 3D 饱和 | 高 | 50/50 100%，80 项 Holm 0；F10 p_holm=0.210 | 只作边界；不加 seed；换更敏感任务或指标 |
| B1b 单 seed | 中 | Qwen 只 1 seed/400 步；Q4−Q8 −14pp | 补 2 个 0.5B seed（~30 min/seed） |
| 跨环境方差 | 中 | 同 seed 本地 54.5% vs 服务器 93.0% | 主表只用服务器同环境；报告版本；不要合并 |
| Qwen 600-tick 偏差 | 中 | 前 6 集 1500、后 14 集 600 | 命令级接受率不受影响；逐集指标标注 |
| LMUCS 适配层缺失 | 中 | 仅原生指标，无同口径判分 | 写 prompt→JSON 适配层，不参与主表 |
| 安全层残余 13/160 | 中 | 9 bad-phase + 4 long-context | 未知相位规则可修；长上下文列入 limitation |
| 部署脚本漂移 | 低 | `deploy_to_wsl.sh` 引用 9 个失效路径 | 改用 `scripts/deploy_formation_to_wsl.sh` |
| 文档数字冲突 | 中 | 见 `archive/deprecation_list.md` §4 | 以 01 为准，旧文档加横幅 |

## 7. 可以写 / 不能写

**可以写**：
- 相位协议把散文态势 0% 提到 55%，收益来自分布内短标签（G3/G5/G6 负对照）。
- 2.7B 上 Q4 与 Q8 的 phase 差异不可检测（−0.17±1.89pp，3 seeds，0/3 显著），basic ≥97.9%。
- 安全层把模型错误挡在执行之前；60 集闭环中 Qwen 19.3% vs Q5 50.8%，无错误动作。
- 3D 饱和/负结果与执行器边界（只作 Discussion/Limitations）。

**不能写**：
- “Q4 悬崖”（旧单产物、不可复现）；“Q4 稳定伤 z 约 5pp”（本地环境现象）。
- “3D phase-aware 优于 baseline”（10-seed 不显著，3-seed 已撤回）。
- “3v3 六机已验证”“实机飞行”“SOTA/优于现有方法”（无实机/无公平外部基线）。
- 把 SITL 写成 flight test；把任务成功率当 SLM 评价（执行器 gap 主导）。

## 8. 证据路径

- 约束/主张/短板：`docs/00_投稿约束卡_20261027.md`
- 数字源/实验清单：`docs/01_实验基座_20261027.md`
- 差距/创新：`docs/03_差距与创新_20261027.md`
- 交叉分析：`docs/04_交叉分析_20261027.md`
- 补实验：`docs/05_补实验清单_20261027.md`
- 量化：`evaluation/quant_3seeds_server_20261027.md`、`evaluation/quant_replication_20261028.md`
- 外部基线：`evaluation/b1b_qwen_baseline.md`、`evaluation/lmucs_native_accuracy.txt`
- 闭环：`evaluation/p04_sim_A_results.md`、`evaluation/p04_sim_results_20261029.md`
- 3D：`docs/实验记录_撤回_3seed_3D优势_20261024.md`、`docs/3D第三轮归因结果_20261027.md`、`docs/3D定位决策_20261030.md`
