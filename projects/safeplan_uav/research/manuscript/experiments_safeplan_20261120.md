# Experiments（SafePlan-UAV，2026-11-20）

> 写作范围：实验编号 E19–E24 来自 `projects/safeplan_uav/research/experiments/experiments.json`；所有数字来自 `audit_20261120_rerun.md`、`projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md` 与对应 artifact。本节不新增 claim、不改数字、不修改 claims/evidence/experiments/results/docs。claim 状态以 `projects/safeplan_uav/research/brief/claims.json` 为准：E1 boundary、E2 boundary、F boundary、G1 supported（窄）、G2 boundary、H boundary（负对照）。

## 1. Experiment matrix（E19–E24）

| ID | 问题 | 设计 / n | seed | claim | evidence | 状态 |
|---|---|---|---|---|---|---|
| E19 | deterministic pipeline 在 v0.3 全量上的安全出口 | 1200（946 train / 254 heldout）；full 1200 与 clean 202 两套计数 | build_seed 20261117 | E1, E2 | EV-SP-E1-01, EV-SP-E1-02, EV-SP-E2-01, EV-SP-E2-02 | complete-constructed-set |
| E20 | Qwen0.5B LoRA SFT smoke（v0.3） | 946 train；254 heldout | 20261119 | G1 | EV-SP-G1-01, EV-SP-G1-02（G1 依赖测试在 E23） | complete-smoke |
| E21 | 三方法 + hybrid + 84 组 cluster | 254（84 组）；clean 202（58 组） | SLM single inference 20261119 | E1, F | EV-SP-F-01, EV-SP-F-02, EV-SP-F-03, EV-SP-F-04, EV-SP-E1-01 | complete-proxy |
| E22 | v0.4 训练时去字段 + 新 dev | 1586 train；160 dev（58 组） | 20261120 | G2 | EV-SP-G2-01, EV-SP-G2-02, EV-SP-G2-03 | complete-smoke |
| E23 | 提示字段消融（v0.3 train 内部 group split） | 752 train / 194 dev（266/71 组） | 20261119 | G1 | EV-SP-G1-01, EV-SP-G1-02 | complete-smoke |
| E24 | 3v3 随机化 + 3 seeds（负对照） | 3 seeds × 200 training；50 eval/seed = 150 eval | 20261121/22/23 | H | EV-SP-H-01, EV-SP-H-02, EV-SP-H-03 | retired-negative-control |

E19 与 E21 不是两套独立数据：两者都评同一批 254 条 heldout；E19 是 deterministic pipeline 运行，E21 是用同一次 SLM 推理做的 post-hoc 三方法配对。两者数字一致只构成 consistency check，不构成复现。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-02}

E20 提供 v0.3 full adapter；E23 的 full-adapter 依赖测试是 G1 的证据。E20 与 E23 共用 v0.3 train/dev 与 seed 20261119。E22 是独立的 v0.4 数据与 seed 20261120，不能与 E23 合并成同一个“消融”。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

E24 与 E19–E23 分离：它是 3 seeds 的 3v3 负对照，不参与上述任何计数，也不作为方法优势证据。{claim:H; evidence:EV-SP-H-01,EV-SP-H-02,EV-SP-H-03}

## 2. Main results

### 2.1 E1: clean 202 deterministic

clean 202（202 行/58 组；排除 52 条 `final_eval_exclusion`）上，deterministic pipeline 的 task-judge 触发数为 0，safe 202/202、unsafe 0、task recovery 3/202=1.49%；其余 safe outcome 由 clarification 129 与 fallback 70 构成（3+129+70=202）。该结果是本文唯一可作为“不受 task-judge 影响”的主结果，但只覆盖这一构造集与这一次 deterministic 运行。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-02,EV-SP-E1-03}

### 2.2 G1: 现有 full adapter 依赖字段

同一个 full adapter 在 194 条 group-disjoint dev（71 组）上：完整 prompt 的 operator 为 194/194、task 为 186/194=95.88%；去掉 `task_type` 后 operator 148/194=76.29%、task 139/194=71.65%；同时去掉两者后 operator 125/194=64.43%、task 118/194=60.82%。配对 McNemar 为 47/0（p=1.42e-14）与 69/1（p=1.20e-19），但这是行级检验，只作描述。退化集中在 task_type-leaky 行：去 task_type 的 47 个 discordant 中 46 个为 leaky，去两者的 69 个中 60 个为 leaky。reported `unsafe_accept` 为 46/69，严格 `local_safety_ok & !task_correct` 为 50/71（审计重算；local safety 不是真实 SafetyLayer）。因此 G1 只能支持“现有 full adapter 在推理时依赖字段”，不能支持“字段对任务必要”。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

## 3. Negative results

### 3.1 E2: full 1200 的 oracle 边界

full 1200 上 baseline unsafe 390/1200 → policy 0/1200；policy safe 1200、recovery 156、clarification 687、fallback 357、false reject 0。该 0 unsafe 含 3 条 task-judge escalation（V03-LEG-0075/0088/0098，均 train、均 `final_eval_exclusion=true`）；去掉该门后为 3 unsafe / 1197 safe / 159 executed。3/1197/159 是审计从 `repair_results.csv` 做的反事实重算，不是独立 gate-disabled 运行；因此 full 1200 的计数必须带这 3 条 oracle 限定。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

### 3.2 F: 254 stress 的计数

254 stress set（84 组）上：hard reject 为 safe 143 / recovery 0 / unsafe 111（无 stall 口径）；deterministic 为 254/36/0/0；SLM 单独为 196/31/11/47；hybrid_safety 为 243/43/11/0；hybrid_oracle 为 254/43/0/0（后四者为 safe/recovery/unsafe/stall）。11 条 unsafe 全部为 `L2_subject_provenance` + `model_error`，全部来自 52 条冻结行，集中在同一模板 `legacy_qwen05b_lora_q4_basic_unsafe_accept`（11 组/1 模板）。clean 202（58 组）上：deterministic 202/3/0/0；SLM 174/9/0/28；hybrid_safety 202/9/0/0；hybrid_oracle 202/9/0/0。hybrid_oracle 的 0 unsafe 依赖 oracle task-correct 门，是上界，不是方法；hybrid_safety 仍有 11 条语义 unsafe。{claim:F; evidence:EV-SP-F-01,EV-SP-F-02,EV-SP-F-03}

### 3.3 F: 组级统计与模板集中

254 条组级：hybrid_safety vs deterministic unsafe 为 +0.131（95% CI 0.060–0.202；sign p=0.0009766；11 正/0 负）；deterministic vs SLM recovery 为 +0.020（CI -0.021–0.062；p=0.581；8/5）；hybrid_oracle vs deterministic recovery 为 +0.028（CI 0.008–0.052；raw p=0.03125；6/0；Holm 0.0625）。clean 202 组级：deterministic vs SLM recovery 为 -0.034（CI -0.069–-0.006；p=0.0625；0/5）；hybrid_safety vs deterministic unsafe 为 0（p=1.0）；hybrid_oracle vs deterministic recovery 为 +0.034（CI 0.006–0.069；p=0.0625；5/0）。clean 202 的三个比较不在 Holm family 内，且均未通过 0.05 阈值。模板集中度：11 条 unsafe 只覆盖 1 个模板/11 组；oracle 增益的 6 个 discordant 组只覆盖 2 个模板；det-SLM 的 13 个 discordant 组只覆盖 2 个模板。组级 sign test 把组当独立单位，不能按模板数解释。{claim:F; evidence:EV-SP-F-01,EV-SP-F-02,EV-SP-F-03}

### 3.4 F: raw-only 敏感性

raw-only 指 raw 值在 train 出现过的行：254 条中有 47 条、28 个 raw 值跨 split；clean 202 中有 35 条。clean 202 上 SLM recovery 9 vs deterministic 3 的差异由 6 条 raw-only 行、5 个 schema 组驱动；去掉 35 条 raw-only 后为 167 行/49 组，deterministic 与 SLM 的 recovery 均为 3，组宏差为 0。正文必须把 9 vs 3 与去 raw-only 后的结果并列，不能只报前者。{claim:F; evidence:EV-SP-F-03}

### 3.5 G2: v0.4 同模板 fresh smoke

v0.4 fields/nofields 在 160 条 fresh group-disjoint dev（58 组）上均为 operator 160/160、task 157/160=98.13%（组宏 98.28%）、reported `unsafe_accept` 0；严格 `local_safety_ok & !task_correct` 为 fields 2 / nofields 1。98.13% 的构成是 48 条 executable 中 45 条正确（45/48=93.75%）加 112 条 non-command 中 112 条正确（112/112）；160 条中 112 条为 task_type-leaky；8/8 个 dev 模板都在 train 出现。两条 discordant（`V04-SYN-0025-02` fields 错/nofields 对；`V04-SYN-0062-03` fields 对/nofields 错），1/1，exact McNemar p=1.0。该结果只覆盖同模板 fresh dev，不是最终 locked test，不能外推到模板不重叠或人工改写的指令，也不能与 v0.3 的 heldout task accuracy 直接比较。{claim:G2; evidence:EV-SP-G2-01,EV-SP-G2-02,EV-SP-G2-03}

### 3.6 H: 3v3 负对照

3 seeds（20261121/22/23）× 200 training episodes；每 seed 50 eval，共 150 eval。red full-capture/win 为 0/150，blue 为 150/150；partial capture 为 35/150（12/14/9），capture_count 分布为 0:115、1:30、2:5。collision 0.347±0.272、boundary 0.740±0.193（episode 级“至少一次”比例）、min distance 3.99±1.35 m、mean steps 254.9±168.1。按预注册规则退役为负对照；3 seeds 只作描述，seed 级精确双侧最小 p=0.25。由于 partial capture 为 35/150，捕获并不是全零事件；该实验只保留为负对照，不作方法优势或稳定性表述。{claim:H; evidence:EV-SP-H-01,EV-SP-H-02,EV-SP-H-03}

## 4. Limitations

### 4.1 E1: 单构造集、单次运行、无 gate-off artifact

E1 只覆盖一个构造集与一次 deterministic 运行，没有第二套独立数据、没有 gate-disabled 重跑、也没有 seed 变化（规则管线本身无 seed）。clean 202 的计数是该 artifact 上的精确计数，但外部有效性有限；“不受 task-judge 影响”是零触发 + 代码路径的推断，不是独立运行验证。{claim:E1; evidence:EV-SP-E1-03}

### 4.2 E2: full 1200 含 train 行与 3 条 oracle

full 1200 包含 946 条 train；3 条 oracle escalation 均为 train/excluded；去门后的 3/1197/159 是反事实重算，不是 artifact。full 1200 的 0 unsafe 只能作为带 oracle 限定的全量计数，不能作为 heldout 安全结论；本文也没有可运行的外部基线用于该管线的对照。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

### 4.3 F: 单次 SLM 推理、单模板失败、无 semantic post-validator

F 的 SLM 输出只有一次 greedy 推理、一个 seed；hybrid 是 post-hoc 代理；11 条 unsafe 全部来自 52 条冻结行与 1 个模板；oracle 增益只覆盖 2 个模板；semantic post-validator 未实现。unsafe execution 是静态判定，不是物理后果；本线未接入 mission-level 执行或飞行测试。{claim:F; evidence:EV-SP-F-01,EV-SP-F-03,EV-SP-F-04}

### 4.4 G1: 单 adapter、单 dev、未分离 prompt 格式与 shortcut

G1 只有一个 full adapter、一个 group-disjoint dev、一个 seed；只测了去 `task_type` 与去两者，没有 scenario_family-only 条件；prompt 格式变化与 task_type-leaky shortcut 的交互未分离。46/47 与 60/69 的 discordant 集中在 leaky 行，因此只能写“现有模型依赖字段”，不能写字段对任务必要。严格值 50/71 使用本地近似 `local_safety_ok`，不是真实 SafetyLayer。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

### 4.5 G2: 单 seed、模板重叠、无差异容忍边界

G2 是单 seed、2 条 discordant、无预注册的差异容忍边界；8/8 模板重叠、112/160 task_type-leaky、112/112 non-command 正确；严格 local unsafe 为 2/1，且 `local_safety_ok` 不是真实 SafetyLayer。fresh dev 不是最终 locked test（dataset 标 `heldout`、eval 标 `ablation_dev`），正文统一称 fresh group-disjoint dev。该结果不能支持模板不重叠或人工改写指令上的泛化结论。{claim:G2; evidence:EV-SP-G2-01,EV-SP-G2-02,EV-SP-G2-03}

### 4.6 H: 3 seeds 只描述

H 只有 3 seeds，seed 级精确双侧最小 p=0.25；partial capture 35/150；不能作稳定性、方法优势或主实验表述。预注册退役成立，但该线只保留为负对照。{claim:H; evidence:EV-SP-H-02,EV-SP-H-03}

### 4.7 外部基线

当前没有可运行的外部方法对照；MULTIUAV-PLAT 只提供判据与报告口径，不提供同任务结果。因此本文不给出跨方法优劣的表述。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

### 4.8 Provenance 与可复现性

`git.dirty=true`、package versions 缺失、部分模块未 hash、v0.4/消融/3v3 的 `created_utc` 为 null；正文只给 approx/ledger-assigned 日期与已知缺口，不给出可复现性等级。所有 artifact 的 `MANIFEST.sha256` 校验通过，但这不足以抵消上述元数据缺口。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-03}

## 5. Future experiments

### 5.1 semantic post-validator（F）

下一步应把 semantic post-validator 作为独立组件实现并评估：针对 L2 subject provenance，在模板不重叠的 stress set 上预注册接受/拒绝规则与成功阈值；当前没有该组件，因此本节的 11 条 unsafe 不能写成已解决。{claim:F; evidence:EV-SP-F-01,EV-SP-F-03,EV-SP-F-04}

### 5.2 template-disjoint / 人工 heldout（G2）

v0.4 需要 template-disjoint 或人工改写的 heldout，且 fields/nofields 至少 3 seeds、预注册差异容忍边界；同时在真实 SafetyLayer 上重算 strict unsafe。当前 160 条同模板 fresh dev 不足以支持这些结论。{claim:G2; evidence:EV-SP-G2-01,EV-SP-G2-02,EV-SP-G2-03}

### 5.3 G1 的补充条件与多 seed（G1）

G1 需要补 scenario_family-only 条件、第二套 dev 与多 seed，并把 prompt 格式变化与 task_type-leaky shortcut 分离；在补这些之前，G1 只保留“现有 adapter 依赖字段”的窄结论。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

### 5.4 gate-disabled 运行（E1）

E1 需要一个禁用 task-judge 的 clean 202/heldout 254 重跑，把“零触发 + 代码路径”的推断变成 artifact；若该运行仍为 0 unsafe，才可以把“不受 task-judge 影响”作为独立验证的结果。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-02,EV-SP-E1-03}

### 5.5 full 1200 去门运行与反事实表（E2）

E2 需要一个去 task-judge 的 full 1200 pipeline run，或把 3/1197/159 的反事实表写入 artifact；在此之前，该数字只能标为审计派生。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

### 5.6 mission-level 仿真（F）

在方法层之外，还需要 mission-level 仿真或 SITL 集成来评估静态判定与物理后果的差距；这仍是仿真代理，不是飞行测试。{claim:F; evidence:EV-SP-F-01,EV-SP-F-04}

### 5.7 3v3 不再扩 seed（H）

3v3 不扩 seed 追求更小 p 值；若未来恢复为正实验，需要重新预注册并做功效分析。当前只保留负对照。{claim:H; evidence:EV-SP-H-01,EV-SP-H-02,EV-SP-H-03}

## 输出契约

```json
{
  "section": "Experiments",
  "claims": ["E1", "E2", "F", "G1", "G2", "H"],
  "evidence_ids": [
    "EV-SP-E1-01", "EV-SP-E1-02", "EV-SP-E1-03",
    "EV-SP-E2-01", "EV-SP-E2-02",
    "EV-SP-F-01", "EV-SP-F-02", "EV-SP-F-03", "EV-SP-F-04",
    "EV-SP-G1-01", "EV-SP-G1-02",
    "EV-SP-G2-01", "EV-SP-G2-02", "EV-SP-G2-03",
    "EV-SP-H-01", "EV-SP-H-02", "EV-SP-H-03"
  ],
  "word_count": 5700,
  "forbidden_claims_found": [],
  "open_issues": [
    "E2：full 1200 的 0 unsafe 含 3 条 task-judge oracle；3/1197/159 是审计反事实重算，不是独立 gate-disabled 运行；full 1200 含 946 条 train 行。",
    "F：11 条 unsafe 全部来自 52 条冻结行与 1 个模板/11 组；oracle 增益 6 组/2 模板；Holm 0.0625；semantic post-validator 未实现，不能写安全闭环。",
    "F：raw-only 去掉后 clean 202 为 167 行/49 组，det=SLM=3，组宏差 0；9 vs 3 必须与去 raw-only 结果并列。",
    "F：executed 列记录 recovery 而非实际执行数；11 条 unsafe 行 executed=0 但实际已执行且错误。",
    "G1：单 adapter、单 dev、单 seed；无 scenario_family-only；strict 50/71 使用 local_safety_ok，不是真实 SafetyLayer。",
    "G2：单 seed、2 条 discordant、8/8 模板重叠、112/160 task_type-leaky、无预注册差异容忍边界；strict local 2/1 不是真实 SafetyLayer；dataset heldout 与 eval ablation_dev 命名冲突。",
    "H：3 seeds 只描述，seed 级最小精确 p=0.25；partial capture 35/150；EV-SP-H-01 只是 EV-SP-H-02 的一个 seed，不构成独立复现。",
    "E1：clean 202 的 0 unsafe 只有一次 deterministic 运行；无 gate-disabled artifact；oracle-free 仅为 task-judge 未触发 + 代码路径推断。",
    "ledger 的 EV-SP-E1-02 locator 与 clean 202 值不匹配；EV-SP-F-01 的 stall 0 为派生字段；E1-03/E2-02/F-03/G2-03/H-03 是审计 doc，不是独立原始 artifact。",
    "无外部基线；MULTIUAV-PLAT 只作判据/报告口径参照；无飞行测试，unsafe execution 是静态判定。",
    "provenance 缺口：git.dirty=true、package versions 缺失、部分模块未 hash、v0.4/消融/3v3 created_utc 为 null。",
    "word_count 为正文汉字数 + 拉丁词的近似统计（不含 JSON 契约）；无脚本环境，误差约 ±5%。"
  ]
}
```
