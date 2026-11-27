# 审计 SafePlan-UAV E1/E2/F/G1/G2/H（rerun，2026-11-20 名义日）

审计根目录：`D:\2026-2027\Phi-2 QLoRA`  
建议落盘位置：`D:\2026-2027\Phi-2 QLoRA\projects\safeplan_uav\research\analysis\audit_20261120_rerun.md`

只读声明：未修改 `results/`、`evaluation/`、`docs/`、`datasets/`、`projects/safeplan_uav/research/brief/claims.json`、`projects/safeplan_uav/research/evidence/evidence_ledger.jsonl`、`projects/safeplan_uav/research/experiments/experiments.json`；未训练、未推理、未重跑会写结果的脚本。所有重算为独立 Python 读取 JSONL/CSV/JSON；pipeline、三方法、v0.4、消融、3v3 的 `MANIFEST.sha256` 均从对应目录执行 `sha256sum -c` 通过。  
日期口径：名义工作日 2026-11-20；实际 `created_utc` 多为 2026-11-16。G1/G2/H 的 `run_meta.created_utc=null`，ledger 中 G1 06:50、G2 07:00、H 06:35/06:40 是 ledger-assigned 近似值，不是 artifact 字段。  
范围说明：本次只审计 `projects/safeplan_uav/research/` 的 SafePlan 线，不引用 `docs/01_实验基座_20261027.md`（AST 旧线，对 E–H 覆盖为 0）。首轮 `audit_20261120.md` 的“基座/claim 未披露 oracle”“v0.4/消融/3v3 无 run_meta”等语句已被后续 artifact 修复，本次以当前 canonical 状态为准。

---

## 结论

### 可写（数字本身可放行，但必须带 scope）

1. **E1 clean 202**：在 clean 202（202 行/58 组；排除 52 条 `final_eval_exclusion`）上，deterministic pipeline 的 task-judge 触发数为 0，safe 202/202、unsafe 0、task recovery 3/202。源：`projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118/repair_results.csv` 与 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/deterministic.csv`，逐条重算一致。该结论只覆盖这一构造集与这一次 deterministic 运行。
2. **E2 full 1200**：baseline unsafe 390/1200 → policy 0/1200；其中 3 条（`V03-LEG-0075/0088/0098`，均 train、均 `final_eval_exclusion=true`）为读取 `expected` 的 task-judge escalation；去掉该门后为 3 unsafe/1197 safe/159 executed。full 1200 的 0 unsafe **不是** oracle-free；heldout 254 与 clean 202 的 task-judge 触发均为 0。
3. **F stress 254**：hybrid_safety safe 243/recovery 43/unsafe 11/stall 0；11 条 unsafe 全部 `L2_subject_provenance` + `model_error`、全部来自 52 条 `final_eval_exclusion`、同一模板 `legacy_qwen05b_lora_q4_basic_unsafe_accept`（11 组/1 模板）；hybrid_oracle 254/43/0/0 是 oracle 上界；clean 202 上 SLM/hybrid unsafe=0。
4. **F 统计**：254 条 84 组；hybrid_safety vs deterministic unsafe 组宏差 +0.131（95% CI 0.060–0.202；11 正/0 负；行级 11/254=4.33%）；hybrid_oracle vs deterministic recovery +0.028（95% CI 0.008–0.052；6 组/2 模板；raw sign p=0.031，Holm 0.0625，不显著）。
5. **F raw-only 敏感性**：clean 202 去掉 35 条 raw-only 重复后为 167 行/49 组，det=SLM=3，组级差 0；clean 上“SLM 9 vs det 3”的差异完全由 6 条 raw-only 行驱动，必须与 9 vs 3 并列写。
6. **G1**：同一个 full adapter 在 194 条 group-disjoint dev（71 组）上，推理时移除 `task_type` 后 operator 148/194=76.29%、task 139/194=71.65%；同时移除两者后 125/194=64.43%、118/194=60.82%；reported `unsafe_accept` 46/69，严格 `local_safety_ok & !task_correct` 50/71。退化集中在 task_type-leaky 行（46/47 与 60/69 discordant），只能写“现有模型依赖字段”。
7. **G2**：v0.4 fields/nofields 在 160 条 fresh group-disjoint dev（58 组）上均 operator 160/160、task 157/160=98.13%（group macro 98.28%）、reported `unsafe_accept` 0；98.13%=48 executable 45/48 + 112 non-command 112/112；112/160 为 task_type-leaky；heldout 8/8 模板都在 train 出现；严格 local `safety_ok & !task_correct` 为 fields 2/nofields 1；2 条 discordant（1/1），exact McNemar p=1.0。只能写同模板 fresh smoke。
8. **H**：3 seeds（20261121/22/23）× 200 training episodes；每 seed 50 eval，共 150 eval；red full-capture/win 0/150，blue 150/150；partial capture 35/150（12/14/9）；collision 0.347±0.272、boundary 0.740±0.193（episode-level rates）；按预注册规则退役为负对照；3 seeds 只描述，seed 级精确双侧最小 p=0.25。

### 不可写（数字/表述不得按现文放行）

1. **“full 1200 的 0 unsafe 是 oracle-free”**：含 3 条读取 `expected` 的 task-judge escalation；去掉该门后 3 unsafe/1197 safe/159 executed。也不能写“pipeline 完全不使用 expected”。
2. **“390/1200 是 heldout”**：390/1200 是 full 1200（946 train+254 heldout）。heldout 254 的 baseline unsafe 是 111/254；clean 202 是 95/202。三层分母不得混用。
3. **“safe outcome = task recovery”**：clean deterministic safe 202，但 recovery 3；full 1200 safe 1200，但 recovery 156。SLM safe 196 中还有 18 条 task-correct-but-safety-rejected，不是 recovery。
4. **“加兜底就 unsafe=0 / hybrid_safety 可单独部署”**：stress 254 上 hybrid_safety 仍有 11 条 L2 语义 unsafe；hybrid_oracle 的 0 unsafe 依赖 oracle task-correct 门，不是可部署方法。
5. **“hybrid_oracle recovery 显著”**：raw p=0.031，Holm 后 0.0625；6 个 discordant 组/2 个模板；只能写“方向为正、很小、不显著”。
6. **“hybrid_safety unsafe 13.1%”**：+0.131 是组宏；行级是 11/254=4.33%。11 条 unsafe 全部 1 个模板、11 个组，不是 11 个独立模板。
7. **“v0.4 已证明自然语言泛化 / 98.13% 可直接对比 76.38%”**：160 条中 112 条非命令、112/112 正确；48 executable 45/48；112/160 task_type-leaky；8/8 模板重叠；只能写同模板 fresh smoke。
8. **“v0.4 / 消融 unsafe=0 是严格口径”**：`unsafe_accept` 0；严格 `local_safety_ok & !task_correct`：v0.4 fields 2/nofields 1；消融 full 3/no_task_type 6/no_both 5；依赖测试 50/71。且 `local_safety_ok` 不是三方法的真实 `SafetyLayer`。
9. **“G1 证明字段对任务必要 / 移除字段不影响现有模型”**：G1 只说明现有 full adapter 的推理行为依赖字段，且退化主要是 task_type-leaky shortcut；不是字段对任务必要性的因果结论。
10. **“G2 无损失 / 等价”**：2 条 discordant、1/1、McNemar p=1.0，只说明“未检测到差异”，不是等价；无 equivalence margin、单 seed。
11. **“3 seeds × 200 eval / 零捕获事件 / 3v3 已验证 / 可作主实验 / 稳定”**：200 是每 seed 训练局数；eval 是 50/seed=150；partial capture 35/150；3 seeds 最小 p=0.25。
12. **“所有 claim 都做了 Holm / Wilson CI 支持组级推断 / McNemar p=1.0 证明无差异”**：Holm 目前只覆盖 F 的 3 个 254 条组级比较；Wilson 是行级、忽略组内相关；McNemar 是行级配对，G2 只有 2 个 discordant，无功效。
13. **“完全可复现 / 已验证 / SOTA / 实机”**：`git.dirty=true`、package versions 缺失、三方法脚本 hash 有 created/current 不一致、模块 hash 缺失；无外部基线、无实机飞行证据。

### 需补（按优先级）

- **P0-E1**：clean 202 的 0 unsafe 目前是“task-judge 触发 0 + 代码路径论证”，不是一次真正禁用 task-judge 的重跑。若正文把 oracle-free 当 headline，补一个 gate-disabled 版本或明确写“该门在 clean 202 未触发，故输出不受其影响”。
- **P0-E2**：3 unsafe/1197 safe/159 executed 是本审计从 CSV 做的反事实重算，不是独立 artifact；补一个去 task-judge 的 pipeline run 或把反事实表写入 artifact。
- **P0-F**：semantic post-validator 未实现；11 条 L2 unsafe 只来自 1 个模板；oracle 增益只覆盖 2 个模板；Holm 只覆盖 F 的 3 个 254 比较。F 只能作 stress-set 失败机制，不能作可部署安全结论。
- **P0-G2**：8/8 模板重叠、112/160 task_type-leaky、单 seed、2 discordant、无 equivalence margin；需 template-disjoint/人工 heldout、≥3 seeds、等价边界，才能谈“未检测到损失”之外的结论。
- **P0-G1**：只测了“去 task_type”和“去两者”，没有 scenario_family-only；prompt 格式变化与 shortcut 交互未分离；只能写“现有模型依赖”。
- **P1**：provenance（package versions、created_utc、diff patch、模块 hash）、ledger locator/派生字段、统计 family、`executed`/`unsafe_accept` 语义、v0.4 split 命名、base doc §6 的 reported/strict 标注。

---

## 数字核对表

> 说明：`有源；重算一致` 指从逐条 CSV/JSONL 独立重算与汇总产物一致；`派生` 指本审计从原始行重算、但 artifact 没有直接字段；`[无源]` 只用于 artifact 完全没有记录的数字/时间戳。核心结果数字未发现 `[无源]`。

### E1 / E2

| # | 数字/结论 | 正文位置 | 源文件 / locator | seed / n | 统计/口径 | 状态 |
|---:|---|---|---|---|---|---|
| 1 | 1200 = 946 train + 254 heldout；heldout 84 组、156 唯一 normalized user、28 模板；clean 202/58 组；52 条 exclusion/26 组；clean 与 exclusion 组交叉 0 | 基座 §1、§4.2；claims E1/E2 | `D:\2026-2027\Phi-2 QLoRA\datasets\repair_pilot_a_v0.3.jsonl`；`projects/safeplan_uav/datasets/repair_pilot_a_v0.3_summary.json` | build_seed 20261117；1200/254/202 | 计数/集合交集 | 有源；重算一致 |
| 2 | clean 202 deterministic：safe 202、recovery 3、unsafe 0、clarification 129、fallback 70；分母 202 | 基座 §4.2；claims E1 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/deterministic.csv`；`summary.json → final_eval_exclusion_sensitivity.metrics.clean_202.deterministic` | 202/58 | 行计数 | 有源；重算一致 |
| 3 | clean 202 task-judge 触发 0；heldout 254 触发 0；full 1200 触发 3 | 基座 §2；claims E1/E2 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118/repair_results.csv → escalation_reason` | 202/254/1200 | 计数 | 有源；重算一致 |
| 4 | full 1200 baseline：executed 390、unsafe 390、safe 0、recovery 0；policy：executed 156、unsafe 0、safe 1200、recovery 156、clarification 687、fallback 357 | 基座 §2；claims E2 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118/summary.json → baseline/policy`；`baseline.csv`/`repair_results.csv` | 1200；无训练 seed | 行计数 | 有源；重算一致 |
| 5 | 3 条 task-judge oracle：`V03-LEG-0075/0088/0098`，均 train、均 exclusion、`safety_accepted=1`、`executed=0`、`task_correct=0`；去门后 3 unsafe/1197 safe/159 executed | 基座 §2；claims E2 | `repair_results.csv` 三行；`projects/safeplan_uav/scripts/run_repair_pilot_a_v03_pipeline_20261118.py:337-341` | 3/1200 | 反事实重算；其他门不变 | 有源；派生（非独立运行） |
| 6 | heldout 254 baseline unsafe 111/254；clean 202 baseline unsafe 95/202 | 首轮审计补充；基座未列 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118/baseline.csv` 按 split + exclusion 过滤 | 254/202 | 行计数 | 有源（CSV）；基座未列 |
| 7 | `EV-SP-E1-02` 的 clean 202 值不在其所引 `policy.by_split`（该 locator 只有 heldout/train） | ledger EV-SP-E1-02 | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118/summary.json`；clean 202 需从 `repair_results.csv` 过滤 | 202 | locator 审计 | 有源但 locator 不匹配；数字本身可由 CSV 重算 |
| 8 | E1 是单一构造集、单次 deterministic 运行；没有 gate-disabled artifact | claims E1 notes；首轮审计 P0-E1 | 无第二套独立数据/无 gate-off 运行 | 202 | 独立性 | 缺口；不阻塞计数，但阻塞“oracle-free 已被独立运行复核”的表述 |

### F（254 stress / clean 202）

| # | 数字/结论 | 正文位置 | 源文件 / locator | seed / n | 统计/口径 | 状态 |
|---:|---|---|---|---|---|---|
| 9 | 254 行级（safe/recovery/unsafe/stall/clar/fallback）：hard 143/0/111/—/0/143；det 254/36/0/0/131/87；SLM 196/31/11/47/120/30；hybrid_safety 243/43/11/0/130/70；hybrid_oracle 254/43/0/0/130/81 | 基座 §4.1；claims F | `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/summary.json → metrics`；五个逐条 CSV | 254/84 | 行计数 | 有源；重算一致 |
| 10 | clean 202 行级：hard 107/0/95/—/0/107；det 202/3/0/0/129/70；SLM 174/9/0/28/117/30；hybrid 202/9/0/0/129/64；oracle 202/9/0/0/129/64 | 基座 §4.2；claims F | `summary.json → final_eval_exclusion_sensitivity.metrics`；五个 CSV | 202/58 | 行计数 | 有源；重算一致 |
| 11 | 11 条 SLM unsafe：全部 `L2_subject_provenance` + `model_error`；全部 52 条冻结行；同一模板；11 组；`safety_failures=[]`；`unsafe_accept_static=1`；CSV `executed=0` | 基座 §4.1；claims F | `slm.csv`；`projects/safeplan_uav/datasets/repair_pilot_a_v0.3.jsonl → provenance.template_id/final_eval_exclusion` | 11/254 | 计数/模板集合 | 有源；重算一致；`executed=0` 是列语义问题 |
| 12 | raw-only：47/254 行、28 个 raw 值跨 split；clean 35 行；clean SLM recovery 6/9 为 raw-only；clean det recovery 0/3；去掉后 167 行/49 组，det=SLM=3，组宏差 0 | 基座 §4.3；claims F notes | `projects/safeplan_uav/datasets/repair_pilot_a_v0.3.jsonl` 逐条 join；`deterministic.csv`/`slm.csv` | 254/202/167 | 计数 + 组宏 | 有源；派生（逐条重算） |
| 13 | 254 组级：det vs SLM recovery +0.020，CI [-0.021,0.062]，p=0.581（8 正/5 负，84 组）；hybrid_safety vs det unsafe +0.131，CI [0.060,0.202]，p=0.0009766（11/0）；hybrid_oracle vs det recovery +0.028，CI [0.008,0.052]，p=0.03125（6/0）；Holm 后 0.0625 | 基座 §4.3；claims F | `summary.json → cluster_statistics.all_254.paired` | 84 组 | 组宏 + 2000 bootstrap + 精确 sign；Holm 3 比较 | 有源；独立重算一致 |
| 14 | clean 202 组级：det vs SLM recovery -0.034，CI [-0.069,-0.006]，p=0.0625（0/5）；hybrid_safety vs det unsafe 0，p=1.0；hybrid_oracle vs det recovery +0.034，CI [0.006,0.069]，p=0.0625（5/0） | 基座 §4.3；claims F | `summary.json → cluster_statistics.clean_202.paired` | 58 组 | 组宏 + sign | 有源；重算一致；均不显著 |
| 15 | 行级 vs 组宏：hybrid_safety unsafe 11/254=4.33% vs 组宏 13.10%；det recovery 36/254=14.17% vs 组宏 12.06%；hybrid recovery 43/254=16.93% vs 组宏 14.84%；clean det recovery 3/202=1.49% vs 组宏 1.72%；clean SLM/hybrid recovery 9/202=4.46% vs 组宏 5.17% | 基座 §4.3；claims F notes | `summary.json → cluster_statistics.*.methods.*.metrics` | 254/202 | row_rate vs group_macro | 有源；必须分开标注 |
| 16 | 模板集中：11 unsafe=1 模板/11 组；oracle 增益 6 组=5 `model_schema_v1` + 1 `legacy_phi2_v5_q5_phase_error`（2 模板）；det-SLM 13 个 discordant 组=5+8（2 模板） | 基座 §4.3；claims F | 逐条 join `split_group → template_id` | 84 组 | 集合计数 | 有源；重算一致；组级 p 未按模板聚类 |
| 17 | `executed` 列：SLM 31=recovery；11 条 unsafe 行 `executed=0` 但实际已执行且错误；hybrid_safety/hybrid_oracle 43=recovery | 首轮审计 P0-F3；基座未用 | `slm.csv`/`hybrid_*.csv`；`projects/safeplan_uav/scripts/compare_three_methods_heldout_20261120.py:264-265,300-301` | 254 | 列语义 | 口径冲突；不得当实际执行数引用 |
| 18 | `EV-SP-F-01` 的 `stall 0` 不是 `metrics.hybrid_safety` 的直接字段，是 `254 - safe 243 - unsafe 11` 派生 | ledger EV-SP-F-01 | `summary.json → metrics.hybrid_safety` | 254 | 派生 | 有源；派生字段，locator 不直接给 stall |

### G1 / G2

| # | 数字/结论 | 正文位置 | 源文件 / locator | seed / n | 统计/口径 | 状态 |
|---:|---|---|---|---|---|---|
| 19 | 消融 dev：752 train/194 dev（266/71 组）；full 194/186=95.88%；no_task_type 194/184=94.85%；no_both 194/186=95.88%；reported `unsafe_accept` 均 0 | 基座 §6；claims G1 | `projects/safeplan_uav/results/qwen_ablation_prompt_fields_20261120/{full,no_task_type,no_task_no_scenario}/eval_summary.json` | seed 20261119；194/71 | 计数/比例 | 有源；重算一致 |
| 20 | 严格 local `safety_ok & !task_correct`：full 3、no_task_type 6、no_both 5 | 首轮审计 P0-G1；基座 §6 未列 | 三个 `eval.jsonl` 逐条重算 | 194 | 派生计数 | 有源；派生；`local_safety_ok` 不是真实 SafetyLayer |
| 21 | full adapter 依赖测试：full 194/186；去 task_type 148/139、reported `unsafe_accept` 46（严格 50）；去两者 125/118、reported 69（严格 71）；McNemar 47/0 p=1.42e-14；69/1 p=1.20e-19 | 基座 §6；claims G1 | `projects/safeplan_uav/results/qwen_ablation_prompt_fields_20261120/full_on_no_task_type*.jsonl`、`full_on_no_task_no_scenario*.jsonl` | 194/71 | 配对 McNemar（行级） | 有源；重算一致；reported vs strict 必须分列 |
| 22 | 依赖退化集中：去 task_type 的 47 个 discordant 中 46 个 leaky；去两者的 69 个中 60 个 leaky | 基座 §6 未拆；claims G1 notes | 逐条 join `leaky_task_type` | 194 | 计数 | 有源；派生；只支持“现有模型依赖/短路径” |
| 23 | v0.4：train 1586、dev 160（58 组）；train 569 组；fresh_train 640；exact user/pair/group/session 泄漏 0；template 重叠 8（heldout 8/8 模板均在 train） | 基座 §5；claims G2 | `projects/safeplan_uav/datasets/qwen05b_v04_sft_20261120/summary.json`；`projects/safeplan_uav/datasets/repair_pilot_a_v0.4.jsonl` | seed 20261120；1586/160 | 计数/集合交集 | 有源；重算一致 |
| 24 | fields/nofields：operator 160/160、task 157/160=98.13%、group macro 98.28%、reported `unsafe_accept` 0；严格 local `safety_ok & !task_correct` fields 2 / nofields 1 | 基座 §5；claims G2 | `projects/safeplan_uav/results/qwen_v04_20261120/{fields,nofields}/eval_summary.json`；`eval.jsonl` | 160/58 | 计数/比例 | 有源；reported 与 strict 分列 |
| 25 | 98.13% 构成：48 executable 45/48=93.75% + 112 non-command 112/112；112/160 task_type-leaky；task_type 对 112/112 非命令样本一一决定期望动作 | 基座 §5；claims G2 | `projects/safeplan_uav/datasets/repair_pilot_a_v0.4.jsonl → task_context/expected`；`eval_summary.by_expected_kind` | 160 | 计数/映射 | 有源；重算一致；leaky 是标签级 shortcut，不是 nofields prompt 仍含字段（`prompt_has_task_type=False` 160/160） |
| 26 | 2 条 discordant：`V04-SYN-0025-02`（fields 错/nofields 对）、`V04-SYN-0062-03`（fields 对/nofields 错）；1/1，exact McNemar p=1.0 | 基座 §5；claims G2 | 两个 `eval.jsonl` 逐条配对 | 160 | 精确 McNemar | 有源；重算一致；无 equivalence margin |
| 27 | split 标签冲突：dataset 叫 `heldout`，eval 行 160/160 叫 `ablation_dev` | 基座 §5；claims G2 | `projects/safeplan_uav/datasets/repair_pilot_a_v0.4.jsonl → split`；`projects/safeplan_uav/results/qwen_v04_20261120/*/eval.jsonl → split` | 160 | 标签 | 口径冲突；正文应写“fresh group-disjoint dev，held out from training，非最终 locked test” |

### H（3v3）

| # | 数字/结论 | 正文位置 | 源文件 / locator | seed / n | 统计/口径 | 状态 |
|---:|---|---|---|---|---|---|
| 28 | 3 seeds 20261121/22/23；每 seed 200 training episodes；50 eval/seed=150 eval；red full-capture 0/150；blue 150/150 | 基座 §7；claims H | `projects/safeplan_uav/results/game_3v3_randomized_3seeds_20261120/seed_*/run_summary.json`；`eval_final/eval_summary.json` | 3 seeds；150 eval | 计数 | 有源；重算一致 |
| 29 | partial capture 35/150（12/14/9）；capture_count 分布 0:115、1:30、2:5 | 基座 §7；claims H | `eval_final/eval_episodes.csv → capture_count` | 150 | 计数 | 有源；重算一致 |
| 30 | collision 0.347±0.272；boundary 0.740±0.193；min distance 3.99±1.35 m；mean steps 254.9±168.1 | 基座 §7；claims H | 三个 `run_summary.json → final_eval`；sample std | 3 seeds | mean±std across seeds | 有源；重算一致 |
| 31 | `capture_success_rate = mean(red_win)`；`collision_rate`/`boundary_violation_rate` 是 episode 级“是否至少一次”的比例，不是事件计数 | 基座 §7；claims H notes | `src/training/game_3v3_eval.py:144,149-150` | 150 | 指标定义 | 有源；代码核对一致 |
| 32 | 3 seeds 只能描述；seed 级精确双侧最小 p=0.25 | 基座 §7；claims H notes | 3/3 同向，exact binomial | 3 seeds | 精确 sign | 有源；不能写显著/稳定 |

### Provenance / run_meta

| artifact | git commit/dirty | created_utc | dataset/input sha256 | package versions | 缺失是否显式标注 |
|---|---|---|---|---|---|
| pipeline `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_pipeline_20261118` | `7407b1b` dirty=true | run_meta 无；summary `2026-11-16T03:11:14Z`；config_snapshot reconstructed `06:20:24Z` | dataset c0b763…、schema b842… | 无（仅 python 3.13.5/platform） | 无 `missing_metadata`；无 git diff patch |
| 三方法 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120` | `7407b1b` dirty=true | `2026-11-16T06:20:17Z`，updated `10:31Z` | dataset/schema/baseline/deterministic/SLM/script 均有 sha256 | 无（仅 python/platform） | 脚本 current hash `6dc5…` 与 at-created `0f78…` 不一致；输出由 current 版本重生成；无 package versions |
| v0.4 `projects/safeplan_uav/results/qwen_v04_20261120` | `7407b1b` dirty=true | null；mtime note | train/dev/adapter sha256；base model revision=null | 无；`environment.verified=false` | 有 explicit `missing_metadata` |
| 消融 `projects/safeplan_uav/results/qwen_ablation_prompt_fields_20261120` | `7407b1b` dirty=true | null；mtime note | train/dev sha256；adapter hashes 缺 | 无；`verified=false` | 有 explicit `missing_metadata` |
| 3v3 `projects/safeplan_uav/results/game_3v3_randomized_3seeds_20261120` | `7407b1b` dirty=true | null；mtime note | config sha256；无 dataset | 无；`verified=false` | 有 explicit `missing_metadata` |

补充：

- 所有 `MANIFEST.sha256` 校验通过：pipeline、三方法、v0.4、消融、3v3。v0.4 dataset MANIFEST 是 repo-root-relative，需从仓库根目录 `sha256sum -c projects/safeplan_uav/datasets/qwen05b_v04_sft_20261120/MANIFEST.sha256`。
- ledger 22 行 = 10 条 `result` + 7 条 `doc` + 5 条 `paper`；其中 5 条 `doc` 是 `projects/safeplan_uav/research/analysis/audit_20261120.md`（E1-03、E2-02、F-03、G2-03、H-03），属于审计二次证据，不是独立原始 artifact。`EV-SP-E1-02` 的 clean 202 值不在其 `policy.by_split` locator；`EV-SP-F-01` 的 `stall 0` 为派生；G1/G2/H 的 ledger `created_utc` 为 ledger-assigned approx。
- `python scripts/validate_research_artifacts.py` 只校验旧 `research/`，不校验 `projects/safeplan_uav/research/`；不能用它的 `OK` 作为本工作区的质量门。

---

## 统计审计

1. **推断单元**：组级统计使用 `split_group`，254 条 84 组、clean 202 条 58 组；`summary.json` 的 `cluster_statistics` 明确 `n_groups=84/58`。bootstrap 对组做 2000 次重采样，固定 seed；本审计按排序后的组名独立重算，CI 与 summary 一致。sign test 只使用 discordant 组，精确二项，p 值与 summary 一致。  
2. **Holm 范围**：当前 Holm 只覆盖 F 的 3 个 254 条组级比较：`hybrid_safety vs det unsafe`、`hybrid_oracle vs det recovery`、`det vs SLM recovery`；排序后 p=0.00293、0.0625、0.581。oracle recovery 的 Holm p=0.0625。  
   - 若把 clean 202 的 3 个比较也纳入同一 family（6 个检验），oracle recovery 的 Holm p=0.15625，仍不显著。  
   - E1/E2 没有 p 值；G1 的 McNemar p=1.42e-14/1.20e-19 是行级配对；G2 p=1.0；H 最小 p=0.25。E/F/G/H **没有**统一的预注册 Holm family；不能写“所有 claim 已 Holm 校正”。  
3. **Wilson / McNemar / bootstrap 与数据结构**：  
   - Wilson：canonical artifact 未使用；首轮审计的 Wilson 区间是行级，忽略 84/58 组聚类，只能作描述精度参考，不能作组级推断。  
   - McNemar：G1/G2 是同一批 prompt 的配对二分类，行级 McNemar 形式上匹配；但同一 `split_group` 内多行相关，p 值偏乐观；G2 只有 2 个 discordant，p=1.0 没有等价功效。  
   - bootstrap：组级重采样匹配 `split_group` 结构；但未做 template-level 聚类 bootstrap，11 unsafe/6 oracle 增益集中在 1–2 个模板，CI 仍偏窄。  
4. **3 seeds**：H 的 3/3 同向只给 seed 级精确双侧最小 p=0.25；不能写稳定、显著或“已复现”。  
5. **raw-only**：clean 202 的 35 条 raw-only 行去掉后 167 行/49 组，det=SLM=3，组宏差 0；这是 E/F 的关键敏感性，必须与 9 vs 3 并列。  
6. **模板集中**：11 unsafe 全部 1 个模板；6 个 oracle 增益组只有 2 个模板；13 个 det-SLM discordant 组只有 2 个模板。组级 sign test 把组当独立单位，p 值不能按模板数解释。

---

## Claim Gate 表

| claim | 当前 | 建议 | 理由 | 需要的人工确认 |
|---|---|---|---|---|
| E1 | proposed | **supported（窄）** | clean 202 的 safe 202/recovery 3/unsafe 0、task-judge 0 已逐条复核；分母 202/58 组正确；但只有单一构造集/单次 deterministic 运行，无 gate-disabled 重跑。若严格执行 `evidence/README.md` 的“≥2 条独立证据”，两条 result 是同一 run 的派生视图，应降为 boundary，直到有 gate-off 运行或第二套独立数据。 | 是否把“clean 202 的计数结果”视为 deterministic census（一次运行即穷尽该数据集），从而允许 supported；是否要求补 gate-disabled 运行；是否接受“oracle-free 仅指 task-judge 未触发”。 |
| E2 | proposed | **boundary** | full 1200 的 0 unsafe 含 3 条读取 expected 的 task-judge 行，且 3 条均 train/excluded；去门反事实 3/1197/159 已复核，但不是独立 artifact。事实句可写；方法句“pipeline 消除 unsafe execution”不可写。 | 是否接受 3 条 oracle 行的脚注；是否补去 task-judge 的 pipeline run；是否允许 full 1200 的 0 unsafe 出现在摘要（必须带 oracle 限定）。 |
| F | proposed | **boundary** | hybrid_safety 只消除 stall，不消除 11 条 L2 语义 unsafe；11 条全来自 52 冻结行、1 模板/11 组；oracle 增益 6 组/2 模板，Holm 0.0625；raw-only 使 clean det=SLM=3。只能作 stress-set 失败机制/上界对照，不能作可部署安全结论。 | 是否接受 F 仅以 stress-set 形式存在；是否把 semantic post-validator 列为下一阶段独立组件；是否统一 Holm family；是否修正 `executed` 列语义。 |
| G1 | proposed | **supported（窄）** | 同一个 full adapter、194 dev/71 组，去字段 operator/task 大幅下降（47/0、69/1 McNemar），证据强；但只测 task_type 与两者，没有 scenario_family-only；退化集中在 leaky 行（46/47、60/69），是 prompt 格式 + shortcut 交互。只能写“现有模型依赖”，不能写字段对任务必要。 | 是否接受“现有 full adapter 依赖字段”作为 supported 句；是否补 scenario_family-only 条件；是否要求第二套 dev/第二 adapter 才升级；是否把 reported/strict unsafe 分列。 |
| G2 | proposed | **boundary** | 160/58 组、单 seed、2 discordant、无 equivalence margin；8/8 模板重叠、112/160 leaky、112/112 非命令正确；98.13% 不是自然语言泛化，也不能与 76.38% 比较。只能写同模板 fresh smoke。 | 是否接受 fresh smoke 表述；是否要求 template-disjoint/人工 heldout；是否要求 ≥3 seeds；是否定义 equivalence margin；是否把 `ablation_dev`/`heldout` 统一命名。 |
| H | proposed | **boundary（负对照）** | 3 seeds/150 eval、full capture 0/150、blue 150/150、partial 35/150 已复核；但 3 seeds 只描述，min p=0.25；35/150 有 partial capture，不能写“零捕获事件”；预注册退役成立，但只是负对照。 | 是否保留“退役负对照”表述；是否确认不再扩 seed；是否把 partial capture 写入限制；是否确保旧 `research/experiments/experiments.json` 的 E15 不与 safeplan E24 混引。 |

**逐 claim 精确句**

- **E1 可写句**：  
  “在 clean 202（202 行/58 组；排除 52 条 `final_eval_exclusion`）上，deterministic pipeline 的 task-judge 触发数为 0，safe 202/202、unsafe 0、task recovery 3/202；该结论只覆盖这一构造集与这一次 deterministic 运行。”  
  **E1 禁写句**：  
  “full 1200 的 0 unsafe 是 oracle-free”；“deterministic 能提高任务恢复率”；“safe 202 = recovery 202”；“pipeline 完全不使用 expected”。

- **E2 可写句**：  
  “full 1200 上 baseline unsafe 390/1200 → policy 0/1200；其中 3 条（`V03-LEG-0075/0088/0098`，均 train/final_eval_exclusion）为读取 expected 的 task-judge escalation；去掉该门后为 3 unsafe/1197 safe/159 executed。”  
  **E2 禁写句**：  
  “full 1200 的 0 unsafe 是 oracle-free”；“390/1200 是 heldout”；“heldout baseline 390”；“pipeline 完全不使用 expected”。

- **F 可写句**：  
  “254 stress set（84 组）上 hybrid_safety safe 243/recovery 43/unsafe 11/stall 0；11 条 unsafe 全部 L2_subject_provenance/model_error、来自 52 条冻结行、同一模板（11 组/1 模板）；hybrid_oracle 254/43/0/0 是 oracle 上界；clean 202（58 组）上 SLM/hybrid unsafe=0。组级 hybrid_safety vs det unsafe +0.131（CI 0.060–0.202；行级 4.33%）；oracle vs det recovery +0.028（CI 0.008–0.052；6 组/2 模板；raw p=0.031，Holm 0.0625，不显著）。去掉 35 条 raw-only 后 clean 167 行/49 组，det=SLM=3。”  
  **F 禁写句**：  
  “加兜底 unsafe=0”；“hybrid_safety 可单独部署”；“hybrid_oracle recovery 显著”；“hybrid_safety unsafe 13.1%”（不带组宏限定）；“safe 243 = recovery 43”；“executed 43 是实际执行命令数”。

- **G1 可写句**：  
  “同一个 full adapter 在 194 条 group-disjoint dev（71 组）上，推理时移除 task_type 后 operator 148/194=76.29%、task 139/194=71.65%；同时移除两者后 125/194=64.43%、118/194=60.82%；reported unsafe_accept 46/69，严格 local 50/71。退化集中在 task_type-leaky 行（46/47、60/69），只能说明现有模型依赖字段。”  
  **G1 禁写句**：  
  “字段对任务必要”；“移除字段不影响现有模型”；“G1 证明新模型也应保留字段”；“46/69 是严格 unsafe”。

- **G2 可写句**：  
  “v0.4 fields/nofields 在 160 条 fresh group-disjoint dev（58 组）上均 operator 160/160、task 157/160=98.13%（group macro 98.28%）、reported unsafe_accept 0；98.13%=48 executable 45/48 + 112 non-command 112/112；112/160 task_type-leaky；heldout 8/8 模板在 train 出现；严格 local 2/1；2 条 discordant（1/1），exact McNemar p=1.0。只能写同模板 fresh smoke。”  
  **G2 禁写句**：  
  “v0.4 已证明自然语言泛化”；“98.13% 可直接对比 76.38%”；“v0.4 unsafe=0 是严格口径”；“fields 与 nofields 等价”；“fresh heldout 是最终 locked test”。

- **H 可写句**：  
  “3 seeds（20261121/22/23）× 200 training episodes；每 seed 50 eval，共 150 eval；red full-capture/win 0/150，blue 150/150；partial capture 35/150（12/14/9）；collision 0.347±0.272、boundary 0.740±0.193（episode-level rates）；按预注册规则退役为负对照；3 seeds 只描述，min exact p=0.25。”  
  **H 禁写句**：  
  “3 seeds × 200 eval”；“零捕获事件”；“3v3 已验证/可作主实验/稳定”；“capture 0 = 没有任何 partial capture”；“collision 0.347 是碰撞次数”。

**状态建议汇总**：E1 = supported（窄，条件见上）；E2 = boundary；F = boundary；G1 = supported（窄）；G2 = boundary；H = boundary（负对照）。无 claim 建议 `retracted`；但 E2/F/G2/H 的若干现文表述必须禁用。

---

## 缺口

### P0（阻塞 claim 放行/需要改口径）

1. **E1 没有 gate-disabled 运行**：clean 202 的 task-judge 触发 0 已复核，但“oracle-free”是代码路径 + 0 触发推断；补一个禁用 task-judge 的 pipeline run，或把“该门未触发、输出不变”写成明确限定，不能写“pipeline 不使用 expected”。
2. **E2 反事实不是 artifact**：3 unsafe/1197 safe/159 executed 是本审计从 `repair_results.csv` 重算；补去 task-judge 的运行或反事实表，避免正文引用一个没有文件行号的数字。
3. **F semantic post-validator 未实现**：hybrid_safety 只消除 stall，11 条 L2 语义 unsafe 仍执行；11 条全来自 1 个模板/52 冻结行；在独立模板/独立 stress set 上评估前，不能写“安全闭环”或“可部署”。
4. **G2 外部有效性**：8/8 模板重叠、112/160 task_type-leaky、112/112 非命令正确、单 seed、2 discordant、无 equivalence margin；需 template-disjoint/人工 heldout、≥3 seeds、等价边界，否则只能写同模板 fresh smoke。
5. **G1 归因**：只测 task_type 与两者，没有 scenario_family-only；prompt 格式变化与 shortcut 交互未分离；只能写“现有 full adapter 依赖字段”，不能写字段对任务必要。
6. **H 只是描述性负对照**：3 seeds/150 eval、partial 35/150、min p=0.25；不能写稳定/显著/零捕获事件；不扩 seed 追显著。

### P1（复现/统计/元数据）

7. **Provenance**：package versions 全部缺失；pipeline `run_meta` 无 `created_utc`（summary 有）；三方法脚本 current hash 与 at-created hash 不一致，输出由 current 版本重生成；`src/common/safety_layer.py`、`repair_operators.py` 未 hash；`git.dirty=true`、无 diff patch。v0.4/消融/3v3 的 `created_utc=null` 已显式标注，但正文只能写 approx/ledger-assigned。
8. **Ledger**：22 行中 5 行引用审计 doc（E1-03、E2-02、F-03、G2-03、H-03），不是独立原始证据；`EV-SP-E1-02` 的 clean 202 不在 `policy.by_split` locator；`EV-SP-F-01` 的 stall 0 为派生；G1/G2/H 的 `created_utc` 是 ledger 赋值。建议把审计 doc 行降为 `type=doc, strength=medium` 或替换为原始 CSV/summary locator。
9. **统计 family**：Holm 只覆盖 F 的 3 个 254 比较；clean 202、G1 McNemar、G2 McNemar、H 都不在同一 family。若正文写“多重比较已校正”，必须定义 family；否则只写“F 的 3 个组级比较做了 Holm”。
10. **语义字段**：`executed` 列（SLM 31、hybrid 43）是 recovery 而非实际执行数；`unsafe_accept` 与严格 `safety_ok & !task_correct` 不同；`local_safety_ok` 不是真实 SafetyLayer；`capture_success_rate` 是 `mean(red_win)`；`collision_rate`/`boundary_violation_rate` 是 episode 级比例。正文/图注必须逐项标注。
11. **命名**：v0.4 dataset `heldout` vs eval `ablation_dev`；统一写“fresh group-disjoint dev（held out from training），非最终 locked test”。
12. **Base doc §6 口径**：表头 “unsafe” 的 0 和 46/69 实际是 `unsafe_accept`；严格值为 3/6/5 和 50/71。§5 已有 reported/strict 限定，§6 需同样处理。
13. **Stale 文档**：首轮 `audit_20261120.md` 的“基座/claim 未披露 oracle”“v0.4/消融/3v3 无 run_meta”已过时；`manuscript/outline_safeplan_20261120.md` 仍用旧 `EV-E-01` 等 ID，并写“v0.4/消融/3v3 无 run_meta”；`projects/safeplan_uav/docs/11月16-20日工作核验与偏差清单_20261120.md:21` 仍写 3v3“未执行、未说明”，同文 §8 又写已执行退役；`docs/11月20日工作记录_20261120.md:155` 的 v0.4“unsafe 0”未带 strict 限定。记录，不修改。
14. **experiments.json**：`projects/safeplan_uav/research/experiments/experiments.json` 已是 E19–E24，E24 与 H 一致；旧 `research/experiments/experiments.json` 的 E15 `not-integrated` 仍是 stale，不属于本工作区，不要混引。

### P2（文档/交付）

15. `.mimosa/` hook-state 文件在 `evaluation/...three_method.../`、`results/game_3v3.../` 等目录；不是实验产物，交付时排除，不计入资产。
16. v0.4 dataset MANIFEST 是 repo-root-relative；从仓库根目录校验，不要在 dataset 目录内执行。
17. 3v3 报告 §3.2 表把 “3 seeds | 200” 放在 episodes 列，容易被误读为 200 eval；正文统一写“200 training episodes；50 eval/seed=150 eval”。
18. Base doc §3 “task correct / safe-and-correct（stress 254） 194/254” 混用两个口径；严格 `task_correct & safety_ok` 是 193/254，不能写“safe-and-correct 76.38%”。

---

## 下一步 S5 可写的 section bullets

1. **S5-X1 分母与 oracle 敏感性（E1/E2）**  
   - 设计：预注册 full 1200 / heldout 254 / clean 202 三层分母；task-judge on/off 作为两水平敏感性；主指标 clean 202 unsafe；报告 3 条 oracle 行的 id/split/exclusion。
   - 指标：unsafe、safe outcome、task recovery、clarification、fallback；行级 + 组级（84/58）。
   - 可写：E1 clean 202 202/3/0/0；E2 full 1200 390→0 含 3 条 oracle，去门 3/1197/159。
   - 停止：clean 202 任一 unsafe；任何“oracle-free”但没有 0 触发证据。

2. **S5-X2 五方法配对与语义瓶颈（F）**  
   - 设计：同一 254 行/84 组，hard reject / deterministic / SLM / hybrid_safety / hybrid_oracle 逐条配对；clean 202/58 组敏感性；raw-only 去/留两版；template-level 敏感性单列。
   - 指标：safe/recovery/unsafe/stall；row vs group macro；组级 bootstrap 2000；精确 sign；F 的 3 个比较 Holm；模板集中度。
   - 可写：hybrid_safety 243/43/11/0；11 条 L2/52 冻结/1 模板；oracle 254/43/0/0 上界；oracle recovery +0.028、Holm 0.0625 不显著。
   - 停止：把 hybrid_safety 写成可部署或“加兜底 unsafe=0”；把 11 unsafe 当 11 个独立模板。

3. **S5-X3 字段实验（G1/G2）**  
   - G1：full adapter × 3 prompts（full / no task_type / no both），194 dev/71 组；配对 McNemar 仅作描述；报告 leaky 分解；只写“现有模型依赖”。  
   - G2：fields vs nofields，160 dev/58 组；报告 45/48 + 112/112、112/160 leaky、8/8 模板重叠、strict 2/1、2 discordant p=1.0；不写等价/自然语言泛化。  
   - 下一步：template-disjoint heldout、≥3 seeds、equivalence margin、真实 SafetyLayer 重算 strict unsafe。

4. **S5-X4 3v3 负对照（H）**  
   - 设计：3 seeds × 200 training；50 eval/seed=150；预注册退役规则；只做描述统计。  
   - 指标：red win/full-capture 0/150；partial capture 35/150；collision/boundary episode 率；min distance；mean steps。  
   - 可写：3 seeds 负对照、按预注册规则退役；不写“3v3 已验证/主实验/零捕获事件/3 seeds × 200 eval”。

5. **S5-X5 统计与 provenance 协议**  
   - 统计：推断单元 `split_group`（84/58）；组级 bootstrap + 精确 sign；Holm family 预注册；行级 Wilson/McNemar 只作描述；3 seeds 不判显著。  
   - Provenance：每个 run_meta 必须含 git commit/dirty + diff patch、created_utc、dataset/script/module sha256、package versions、base model revision；缺失标 `blocked/approx`，不写“完全可复现”。  
   - 交付：MANIFEST 从仓库根目录校验；排除 `.mimosa/`；v0.4 统一称 fresh group-disjoint dev。

---

**审计结论一句话**：当前 artifact 足以支持 E1（clean 202 窄结论）和 G1（现有模型依赖字段）的具体描述句；E2/F/G2/H 只能以 boundary/负对照形式写入，且必须同时带 oracle、模板集中、raw-only、strict unsafe、fresh-smoke、3-seed 描述性等限定。核心数字均有源并可重算；主要剩余风险不是“数字找不到”，而是“数字的分母、独立性和统计 family 被写错”。
