# 关键数字的独立复核（2026-11-26）

> 性质：一次**只读的独立复算**，由只读子代理执行；没有运行仓库里的任何脚本，结束时工作树干净。
> 复算对象：两条线的数字唯一源（`docs/01_实验基座_20261027.md`、`docs/SafePlan_实验基座_20261120.md`）里的关键数字，以及冻结后文档里引用的数字。
> 判定只有四种：**一致** / **不一致** / **口径不同** / **无法复算**。
> 其中不一致清单的第 2、3 条（G5、G6 的样本量与"100% 捏造"）另经第二次核对原始文件确认。
> 怎么用：写进论文之前，先查这张表里对应的那一行。"口径不同"的数字必须带着限定写；"不一致"的以原始产物为准；"无法复算"的不能写成已验证。
> 表内的 `ROOT` 指仓库根。

## 复算方式

- 全程只读：`python -I -X utf8 -` 加 heredoc（标准库与 numpy），没有执行仓库任何脚本。
- 组级检验：按 `split_group` 算宏平均，精确符号检验（二项），精确符号翻转置换（2^k 全枚举），组级 bootstrap（20000 次、5 个 seed，区间完全相同）。
- 3D（n=10）：精确配对置换，2^10=1024 全枚举，不依赖随机数。
- Newcombe Method 10 与 Method 8 按公式自行实现；E20 的配对 bootstrap（10 万次、seed 20261120）复现到两位小数。
- E20、E21 用自写的判分器对原始输出重判：E21 的 360 行与冻结的 `primary_ok` 360/360 一致，E20 的匹配数与产物逐格一致。

## 一、大表

### SafePlan 线

| # | 数字（文档原表述） | 文档出处 | 原始产物 | 复算值 | 判定 |
|---|---|---|---|---|---|
| S1 | 总条数 1200 | SafePlan 基座:14 | `datasets/repair_pilot_a_v0.3.jsonl` | 1200 行，`repair_id` 唯一 | 一致 |
| S2 | train / heldout 946 / 254 | :15 | 同上；`repair_pilot_a_v0.3_summary.json` | 946 / 254 | 一致 |
| S3 | heldout 唯一 normalized user 156 | :16 | 同上 | 156 | 一致 |
| S4 | heldout 84 组；clean 58 组 | :17、:85 | 同上 | 84（train 337，合计 421）；58 | 一致 |
| S5 | heldout 模板 28；模板跨划分 6 | :18、:20 | 同上 | 28（train 13），重叠 6 | 一致 |
| S6 | exact user / pair / group / session 0/0/0/0 | :19 | 同上 | 0/0/0/0；另有 raw-only 重复 28 个 raw 值、47 行 | 一致 |
| S7 | `final_eval_exclusion` 52（全 model_error）；clean 202 | :21、:73 | 同上 | heldout 52（L3 36 + L2 16，26 组，2 模板）；train 另有 63 条 | 一致 |
| S8 | baseline unsafe 390 → policy 0 | :29 | `evaluation/repair_pilot_a_v0.3_pipeline_20261118/baseline.csv`、`repair_results.csv` | 390/390 执行 → 0；heldout 111；clean 95 | 一致 |
| S9 | safe 0→1200；recovery 156；false reject 0；clarification 687；fallback 357 | :30–34 | 同上 | 1200；156；0；687；357；clar+fallback+executed=1200 | 一致 |
| S10 | task-judge 3 条 V03-LEG-0075/0088/0098，均 train/excluded | :37 | 同上 | 3 条，全 train、全 exclusion、同一模板；heldout 触发 0 | 一致 |
| S11 | 去掉该门后 3 unsafe / 1197 safe / 159 executed | :37 | 无 | 156+3=159 的算术自洽；仓库没有 gate-disabled 运行产物 | 无法复算 |
| S12 | latency 0.0013 ms 只计 `apply_repair` | :38 | 同目录 `summary.json` | 0.0013095（baseline 0.0248） | 一致 |
| S13 | SFT：train 946、100 步、seed 20261119；parse 252/254；operator 212/254 | :46–49 | `results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl`；`logs/training_config.json` | 946；100；20261119；252；212 | 一致 |
| S14 | task correct 194/254 = 76.38% | :50 | 同上 | task_correct 194；"正确且安全"193；11/20 真实 SafetyLayer 口径为 189 | 口径不同 |
| S15 | clean 202 task correct 167/202 = 82.67%；strict unsafe accept 52（原记 36） | :51–52 | 同上 | 167；52（原字段 36） | 一致 |
| S16 | `evaluations=1` 硬编码、实际生成两次 | :54 | 无 | 过程事实，无产物 | 无法复算 |
| S17 | 压力集：hard reject 143/0/111 | :67 | `evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/hard_reject.csv` | 143/0/111（clar 0，fallback 143） | 一致 |
| S18 | deterministic 254/36/0/0 | :68 | 同目录 `deterministic.csv` | 254/36/0/0（131/87） | 一致 |
| S19 | SLM 196/31/11/47 | :69 | `slm.csv` | 196/31/11/47（120/30） | 一致 |
| S20 | hybrid_safety 243/43/11/0 | :70 | `hybrid_safety.csv` | 243/43/11/0（130/70） | 一致 |
| S21 | hybrid_oracle 254/43/0/0 | :71 | `hybrid_oracle.csv` | 254/43/0/0（130/81） | 一致 |
| S22 | clean：hard reject 107/0/95 | :77 | 同上五个 csv | 107/0/95 | 一致 |
| S23 | clean：deterministic 202/3/0/0 | :78 | 同上 | 202/3/0/0（129/70） | 一致 |
| S24 | clean：SLM 174/9/0/28 | :79 | 同上 | 174/9/0/28（117/30） | 一致 |
| S25 | clean：hybrid 202/9/0/0 | :80–81 | 同上 | 202/9/0/0（129/64） | 一致 |
| S26 | det−SLM recovery +0.020，CI [−0.021, 0.062]，p=0.581 | :86 | 同上加 v0.3 数据集 | +0.02004；[−0.0210, 0.0625]；p=0.58105（8 正 / 5 负） | 一致 |
| S27 | hybrid_safety−det unsafe +0.131，CI [0.060, 0.202]，p=0.00098 | :87 | 同上 | +0.130952；[0.0595, 0.2024]；p=0.000977（11/0） | 一致 |
| S28 | hybrid_oracle−det recovery +0.028，CI [0.008, 0.052]，p=0.031 | :88 | 同上 | +0.027778；[0.0079, 0.0516]；p=0.03125（6/0） | 一致 |
| S29 | clean det−SLM recovery −0.034，CI [−0.069, −0.006]，p=0.0625 | :89 | 同上 | −0.03448；[−0.0690, −0.0057]；p=0.0625（0 正 / 5 负） | 一致 |
| S30 | raw-only：clean 167 行 / 49 组，det=SLM=3 | :90 | 同上 | raw-only clean 35 行；SLM 的 9 条里 6 条是 raw-only；去掉后 det=SLM=3 | 一致 |
| S31 | Holm 后 0.0625 | :91 | 同上 | Holm（3 个检验）：0.03125×2 | 一致 |
| S32 | Holm 0.15625 | `research_safeplan/analysis/audit_20261120_rerun.md:130` | 同上 | Holm（254 与 clean 共 6 个检验合并）：0.03125×5 | 一致（仅限 6 检验的 family） |
| S33 | 11 条 SLM unsafe 全部 L2/model_error、来自 52 条冻结行、同一模板，11 组 / 1 模板 | :92 | `slm.csv` 加数据集 | 11/11 成立；该模板 heldout 共 16 行，SLM 在其上 unsafe 11、recovery 0、safe 0 | 一致 |
| S34 | 行级 4.33% | :92 | 同上 | 11/254 | 一致 |
| S35 | v0.4 train 1586；heldout 160（58 组）；泄漏 0/0/0/0；模板重叠 8 | :102–105 | `datasets/repair_pilot_a_v0.4.jsonl` | 1586（含 v0.3 train 946）；160/58；0；8 个模板全部出现在 train | 一致 |
| S36 | fields 与 nofields：operator 100%、task 98.13%、unsafe 0；discordant 2 条 1/1，p=1.0 | :106–108 | `results/qwen_v04_20261120/{fields,nofields}/eval.jsonl` | 160/160；157/160；p=1.0 | 一致（unsafe 是 reported 口径） |
| S37 | 构成 45/48 + 112/112；112/160 leaky；严格 2/1 | :110 | 同上 | 45/48；112/112；112；2/1 | 一致 |
| S38 | 消融 dev 752/194（266/71），exact user 0，模板重叠 9 | :134 | `results/qwen_ablation_prompt_fields_20261120/full/eval.jsonl` 等 | 一致；重训变体对比 p=0.625/1.0 | 一致 |
| S39 | full 100%/95.88%；no_task_type 100%/94.85%；no_both 100%/95.88% | :122–124 | 同上 `no_task_type/eval.jsonl`、`no_task_no_scenario/eval.jsonl` | 194/186、194/184、194/186 | 一致 |
| S40 | 去掉 task_type：76.29% / 71.65% / unsafe 46 | :131 | 同上 `full_on_no_task_type.jsonl` | 148/194；139/194；unsafe_accept 46（严格 50） | 一致（unsafe 是 reported 口径） |
| S41 | 去掉两者：64.43% / 60.82% / 69 | :132 | 同上 `full_on_no_task_no_scenario.jsonl` | 125/194；118/194；69（严格 71） | 一致（同上） |
| S42 | McNemar 47/0 与 69/1 | `audit_20261120_rerun.md:90` | 同上 | task：47/0（p=1.4e-14）、69/1（p=1.2e-19）；operator 是 46/0、69/0 | 一致 |
| S43 | 3v3：capture 0.00×3；collision 0.18/0.66/0.20；boundary 0.52/0.82/0.88 | :144–146 | `results/game_3v3_randomized_3seeds_20261120/seed_*/eval_final/eval_episodes.csv` | 一致 | 一致 |
| S44 | min distance 5.12 / 2.50 / 4.36，均值 3.99±1.35 | :144–147 | 同上 | 数值等于"每集最小机间距离"的均值；三个 seed 真正的最小值是 0.08 / 0.01 / 0.13 m | 口径不同 |
| S45 | collision 0.347±0.272；boundary 0.740±0.193 | :147 | 同上 | 一致（样本标准差） | 一致 |
| S46 | full-capture 0/150；blue 150/150；partial 35/150；eval 50/seed | :149 | 同上；同目录 `train_history.csv` | 0；150；35（12/14/9）；训练 200 集 × 3 | 一致 |
| S47 | seed 级精确双侧最小 p=0.25 | :149 | — | 3/3 同向：2×(1/2)³ | 一致 |
| S48 | "`experiments.json` E15 仍写 not-integrated" | :149 | `research/experiments/experiments.json:19` | E15 现为 retired-negative-control | 不一致（陈述已过时） |
| S49 | disjoint 150 条 / 22 模板（66/60/24）；L2 16 / L4 134；gold 94/40/16；exclusion 16 | v0.4 复跑:17–19 | `datasets/qwen05b_v04_sft_20261125/dev_v04_disjoint_fields.jsonl`；v0.3 数据集 | 一致 | 一致 |
| S50 | disjoint task：fields 58.7/48.7/64.7，57.3±6.6；nofields 74.7/63.3/77.3，71.8±6.1；unsafe_accept 48/60/40、27/43/21 | v0.4 复跑:35–42 | `results/qwen_v04_seeds_20261125/eval_disjoint_*.jsonl` | 一致（总体标准差 6.60 / 6.07） | 一致（旧口径，已有勘误） |
| S51 | clean-134：fields 53.0–72.4%，nofields 70.9–86.6% | :44 | 同上 | 一致 | 一致 |
| S52 | 统一口径 fields 57.1%±8.4pp、nofields 71.8%±7.4pp | 审核报告:16、:119 | `evaluation/audit_week_20261125/rejudge_summary.json` | 57.11/8.44；71.78/7.43（样本标准差） | 一致 |
| S53 | 真实 unsafe：fields 8/3/2，nofields 1/3/3（语义合计 13） | 审核报告:120 | 同上 | 一致；合计 20/13 | 一致 |
| S54 | 排除 L2 的 16 条：65.67% / 81.34% | 审核报告:130 | 同上 | 88/134；109/134 | 一致 |
| S55 | 无 PV 243/43/11；PV-1..4 253/43/1；PV-1..5 与定版 254/43/0 | 审核报告:58–60、:104 | `rejudge_summary.json`；`pv6_label_only_summary.json` | 一致 | 一致 |
| S56 | PV 触发 11 次；PV-1×7 / PV-3×7 / PV-4×7 | 后置校验:44；勘误:81 | `evaluation/repair_pilot_a_v0.3_postvalidator_20261123/postvalidator.csv` | 11；7/7/7；未触发的 243 行与冻结的 hybrid_safety 逐行相同 | 一致 |
| S57 | "样本外正确恢复误杀 0/233" | 审核报告:106 | `pv6_label_only_summary.json` | v0.4 恢复合计 202，加 v0.3 的 31 才是 233；即含 31 条非样本外 | 口径不同 |
| S58 | PV-5 样本外误杀 4、拦截 20 | 审核报告:78 | `rejudge_summary.json` | 3+1；20 | 一致 |
| S59 | "仅标签不同"14 条：CLAMP 4 / DROP 4 / PHASE_REPAIR 4 / HOIST 1 / HOPE_REPAIR 1；v0.4 残留 8 行、5 个组合 | 审核报告:86、:108 | `results/audit_week_20261125/v04_on_v03heldout254/*.jsonl`；`pv6_label_only_summary.json` | 13+1=14，分布一致；8 行、5 个（adapter × 样本）组合 | 一致 |
| S60 | "v0.3 模型在其中 77 条澄清正确，只有 17 条错" | 审核报告:164 | `heldout_initial_eval.jsonl`；`expD_rcA_summary.json` | 75 正确 / 19 未正确（17 条 RC-A 加 2 条解析失败）；产物自身也记 75/19 | **不一致** |
| S61 | 实验 D 表（clean-202 task、RC-A、RC-T2、unsafe、PV 拦截） | 审核报告:151–157 | `evaluation/audit_week_20261125/expD_rcA_summary.json` | 六行全部一致 | 一致 |
| S62 | RC-A 17 / RC-B 7 / RC-T2 16 / RC-E 6 / RC-C 1；17/17 模板不在 train；15/16 在 train | 归因:17–21、:27、:31 | `evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/attribution.csv` | 一致 | 一致（结论已被勘误撤回，计数仍对） |
| S63 | RC-A+RC-B = 24/47 = 0.511 | 归因:39 | 同上 | 24/47 | 一致（判定已作废） |
| S64 | assignment v1：28 接受 / 4 拒绝 | 接入:40–43 | `evaluation/repair_pilot_a_v0.3_assignment_capability_20261126/capability_demo.csv` | 28 / 4 | 一致（历史记录，结论已反转） |
| S65 | assignment v2：0/155 可执行，155/155 与 gold 一致 | 接入勘误:72 | `evaluation/audit_week_20261125/assignment_repair_v2/assignment_repair_v2.csv` | 一致；无完全重复条目 | 一致 |
| S66 | gold 可执行性：L0 36/39、L1 0/75（z30/x36/y9）、L2 91/0、L3 132/42 | L0L1 设计:26–29 | `evaluation/audit_l0l1_design_basis_20261125/gold_executability.csv` | 一致 | 一致 |
| S67 | "39 + 36 + 42 = 117 条，其中 101 条在 train" | L0L1 设计:36 | 同上 | 被拒 gold 共 156（39+75+42），train 132 / heldout 24；"unverified-ids"一类是 81（39+42），train 72 | **不一致** |
| S68 | 恢复上限 stress 61 / clean 9 / frozen 52；都未够到 18 | L0L1 设计:113–120 | `evaluation/audit_l0l1_design_basis_20261125/heldout_winnability_rows.csv` | 一致 | 一致 |
| S69 | L0 结局 DROP 25 + HOLD 50；L1 HOLD 75；意外路由 51（heldout 11） | L0L1 设计:51、:84、:99 | 同上 `selector_routes.csv`；`repair_results.csv` | 一致 | 一致 |

### AST 线

| # | 数字（文档原表述） | 文档出处 | 原始产物 | 复算值 | 判定 |
|---|---|---|---|---|---|
| A1 | G1 basic 100% | `docs/01`:110 | `evaluation/results_v2/v5-Q6_K_basic_results.jsonl`、`v5-Q8_0_basic_results.jsonl` | 240/240 | 一致 |
| A2 | G2 0/80 | :111 | `evaluation/results_v2_run1_seednone/v5-Q6_K_causal_results.jsonl`、`v5-Q8_0_causal_results.jsonl` | 0/80；0/80 | 一致 |
| A3 | G3 8.8–12.5%（Q8 8.8 / Q6 12.5） | :112 | 同上 | 7/80；10/80 | 一致 |
| A4 | G4 55.0%（Q8 57.5） | :113 | 同上 | 44/80；46/80 | 一致 |
| A5 | G5 "n=160"，63–70% 被跟随（Q4 40%） | :114 | `evaluation/results_v2_run1_seednone/v5-*_robust_results.jsonl`；`evaluation/results_v2/v5-*_robust_results.jsonl` | random-phase 子集只有 30 行；63.3/63.3/70.0（Q5 56.7）、Q4 40.0 是 run1 的值；固定 seed 的 results_v2 是 53.3/60.0/56.7/50.0、Q4 33.3 | **不一致**（n 错；数值来自未固定 seed 的 run1） |
| A6 | G6 "n=160"，100% 捏造，0 graceful | :115 | 同上 | bad-phase 子集 25 行；只有 Q4_K_M 是 25/25；Q6_K 是 23 条捏造加 2 条 graceful，Q8 24+1，FP16 23+2，Q5 21+4 | **不一致**（只对 Q4_K_M 成立） |
| A7 | G7：G2 0→57%、G3 15%、G4 48% | :116 | `evaluation/results_v2_run1_seednone/v6lc-Q6_K_causal_results.jsonl` | 46/80；12/80；38/80 | 一致 |
| A8 | G7 basic 100→82.9%（p<0.0001） | :116 | `evaluation/results_v2_run1_seednone/v6lc-Q6_K_basic_results.jsonl` | 199/240；McNemar 41/0，p=9.1e-13 | 一致 |
| A9 | G7 phase 54→49.5%（不显著） | :116 | `…/v6lc-Q6_K_phase_results.jsonl`；`…/v5-Q6_K_phase_results.jsonl` | 99/200；基线 54.0% 是 run1 的 108/200（p=0.281）；固定 seed 基线是 52.5%（p=0.497） | 口径不同 |
| A10 | §4.1 basic / phase / robust 五档 | :94–98 | `evaluation/results_v2/v5-*_{basic,phase,robust}_results.jsonl` | 全部一致 | 一致 |
| A11 | §4.1 非法动作% 15.6 / 15.6 / 15.0 / 14.4 / 13.1 | :94–98 | 同上加 run1 的 robust 结果 | results_v2：15.0 / 15.6 / 14.4 / 14.4 / 13.1；文档值等于 run1 | **不一致**（FP16、Q6_K 两格与表声明的来源不符） |
| A12 | Q4 对 Q8 的 phase：McNemar p<0.0001 | :100 | `evaluation/results_v2/v5-Q4_K_M_phase_results.jsonl` | 5/38，p=2.5e-7 | 一致 |
| A13 | 逐轴 x 99.0/97.5，y 97.0/97.0，z 42.0/60.5 | :102 | 同上 | 一致 | 一致 |
| A14 | 服务器 Q4−Q8：−1.0 / −1.5 / +2.0，均值 −0.17±1.89，0/3 显著 | :104 | `results/quant_3seeds_server_20261027/results_v2/*.jsonl` | 一致；p=0.500 / 0.453 / 0.388 | 一致 |
| A15 | basic 最低 97.9% | :104 | 同上 | 一致（seed 20261028 的 Q5） | 一致 |
| A16 | tz 差均值 −1.7pp | :104 | 同上 | 逐字段分母：−1.0 / −4.1 / 0.0；统一分母 200：−1.0 / −4.5 / 0.0，均值 −1.8 | 一致（分母口径） |
| A17 | Q8 phase 68.0–93.0%；FP16 67.0–93.0% | :104 | 同上 | 一致 | 一致 |
| A18 | 复量化 Q8 58.5 / Q4 52.5，Δ −6.0，p=0.043 | :104 | `evaluation/results_v2/v5ctrl-*_phase_results.jsonl` | 117/200；105/200；McNemar 21/9，p=0.0428 | 一致 |
| A19 | 本地新 seed −2.0 / −3.5pp；本地 Q8 54.5–75.0% | :104、:228 | `evaluation/results_v2/v5_s2026102{7,28}-*_phase_results.jsonl` | 一致 | 一致 |
| A20 | "39 组 × 600 条" | :51 | `results/quant_3seeds_server_20261027/results_v2/` | 39 个评测组；实际生成 7800 条，不是 39×600 | 口径不同（表述不成立） |
| A21 | 3D 10-seed 表（五方法 mean±sd） | :137–141 | `results/3d_paper_10seeds/01_汇总/per_seed_metrics.csv` | 全部一致 | 一致 |
| A22 | 5 方法全部 100% 成功、0 碰撞 | :230 | 同上 | 50/50；0 | 一致 |
| A23 | phase−baseline：编队 −0.247（p=0.063）、跟随 −0.058（0.198）、首次 −5.0（0.931） | :143 | 同上；`results/3d_paper_10seeds/analysis/pairwise_tests.csv` | 一致；精确置换 0.0625 / 0.195 / 0.930 | 一致 |
| A24 | phase 对 uniform p=0.94 | :143 | 同上 | 0.933 | 一致 |
| A25 | phase 对 rule p=0.69 | :143 | 同上 | 产物的置换 p 是 0.718；0.69 是配对 t 检验（0.695），产物里没有这一列 | **不一致** |
| A26 | 80 项 Holm 0 显著 | :143 | 同上 | 80 行；最小 p_holm 0.172；raw p<0.05 有 5 项 | 一致 |
| A27 | 四臂 A 1.388，late 2/51 | :149 | `results/3d_fix_arms_20261024/armA/per_seed_metrics.csv`；`armA/runs/*/results.json.gz` | 1.388；2/51 | 一致 |
| A28 | 四臂 B 1.246 / 1.534，0/24 | :150 | `…/armB/per_seed_metrics.csv`；`armB/runs/*/results.json.gz` | 一致（该臂没有 analysis 目录，从运行日志重数） | 一致 |
| A29 | 四臂 C 33.3（成功率 0%）/ 64.4，0/14 | :151 | `…/armC/per_seed_metrics.csv` | 33.31；跟随 64.39 是 tau=2.0 baseline 的值，arm C 自身是 76.97 | **不一致** |
| A30 | 四臂 D 60.5 / 97.5，5/17 | :152 | `…/armD/per_seed_metrics.csv` | 一致 | 一致 |
| A31 | Arm E 2.416 对 1.613，p_holm=0.0044，2.554，82/82 | :153；`experiments.json:15` | `results/3d_round2_20261024/04_分析汇总/preregistered_two_metrics.md`；`pairwise_tests.csv` | 0.0044 是 2 指标 family；8 指标 family 是 0.0176；10/10 同向 | 口径不同（与勘误的 canonical 0.0176 不同步） |
| A32 | F 1.109±0.097 / 1.569，24/24 | :154 | `results/3d_round3_20261027/armF/per_seed_metrics.csv` | 一致 | 一致 |
| A33 | G 2.816±1.704 / 3.056，4/25 | :155 | `…/armG/per_seed_metrics.csv` | 一致 | 一致 |
| A34 | F10 1.249±0.281 对 1.613，Δ −0.364，p_holm 0.210，1.562，81/81 | :156 | `results/3d_f10seeds_20261027/analysis_armF_10seeds/per_seed_extended.csv` | 一致；精确置换 0.107 | 一致 |
| A35 | F10 逐种子 6/10、4/10；跟随 9/10；dz 0.583；80% 功效约 25 seeds | :158 | 同上 | 一致；功效模拟 n=25 得 0.80 | 一致 |
| A36 | C9：p_raw 0.1052 对 0.1046 | :192 | 同上 `pairwise_tests.csv` | 0.1052；0.1046 不在仓库 | 一致（0.1052） |
| A37 | tau=2.0："C/D 3 seeds FULL=0、ACQ 可达 100%"；probe400/600、speed 0.5/0.7 | :164 | `…/armC/runs/*/results.json.gz`、`…/armD/runs/*/results.json.gz` | C 成立（滚动 100 集最高 100%）；D 不成立（最高 4% / 92% / 4%，终值 0）；probe 与 speed 各项成立 | **不一致**（D 部分） |
| A38 | B1：basic 0/240、phase 0/200、非空 100%、schema-like 0/440、1.35 s | :169 | `evaluation/results_ollama/qwen25_zero_shot.jsonl` | 一致；1345.5 ms | 一致 |
| A39 | B2：EM 85.49 / CA 91.34 / 0.2706 s；before 6.37 / 38.72 | :170 | `evaluation/lmucs_native_accuracy.txt` | 85.4868 / 91.3421 / 0.2706；6.3684 / 38.7237 | 一致（只有汇总表，无法逐条重数） |
| A40 | B2：P3 EM 62.70%；prompt 泄漏 5626/7600；纯答案 CA 88.87% | :170 | 无 | 原始逐条文件不在仓库 | 无法复算 |
| A41 | B1b：Q8 phase 35.5% / basic 1.7%；Q4 21.5% / 16.2% | :171 | `evaluation/results_v2/qwen05b-v5-LoRA-Q{8,4}_*.jsonl` | 一致；Q4−Q8 = −14.0pp，p=8.4e-6 | 一致（单 seed） |
| A42 | adapted：basic 85.4%、phase 0%、schema 100%；target 151/200 与 45/200 | :172 | `evaluation/lmucs_adapted/full440_robust160_v2_20261104/results.jsonl` | 205/240；0/200；440/440；151；45 | 一致 |
| A43 | v6.3：485 条、400 步、loss 0.61→0.30、5.0 GB | :176 | `datasets/dataset_v6_3.jsonl` | 485 行；`adapters/dmpc_v6_3` 下没有训练日志 | 部分无法复算 |
| A44 | D4：basic 100/100/100；phase 100/100/73.0；200 次 12.8 min | :177 | `results/d4_gate_20261026.log` | 一致；373+393 s | 一致 |
| A45 | v6.1：Q4 41.5→64.5；"90/91 失败为 mode 错误" | :178 | `evaluation/results_v2/v6-Q4_K_M_phase_results.jsonl` | 129/200；90/91 是 basic_240 上的失败且属 FP16，Q4 是 86/91；Q4 的 phase 失败 71 条里没有 mode 错误 | 口径不同 |
| A46 | P0-1：7/10 一致；3 个 seed（999/31415/789）成功率 0–56% | :122 | `phase-aware-repro/results/per_seed_metrics.csv` | 0 / 0 / 56；40 run 加 3 诊断 = 43 | 一致 |
| A47 | P0-1：困难 seed 上 phase_aware 0→86% | :122 | 同上 | seed 999 是 0→86（789 是 56→40，31415 是 0→0） | 一致 |
| A48 | 相位白名单拒绝率 72% | 复现文档 | `phase-aware-repro/results/phase_aware_seed*/llm_calls.jsonl` | 619/862 = 71.8% | 一致 |
| A49 | 生效参数更新 188 对 195 | 复现文档 | 同上 | 188；195 是论文值 | 一致 |
| A50 | 危险指令拦截 100%；basic 误拦 0/240 | :126 | — | 需要运行 SafetyLayer | 无法复算 |
| A51 | robust：旧安全层接受 43 / 残余 25；修复后 31 / 13 | :127 | `evaluation/results_e23/pass1_id_verification.md` | 本身无法复算；更晚的产物用当前 SafetyLayer 重放同一批输出，结果是接受 27、接受且判错 9（合同外标签 7 加长上下文 2） | 口径不同（13/160 相对当前代码已过时） |
| A52 | PhaseLink 五场景 pilot 全过 | :128 | `evaluation/P1_comm/pilot_metrics.json` | 5 场景违规 0；stale-replay 拒收 30 | 一致 |
| A53 | P0-4 桥接 7 集加 2 集 | :129 | `results/sim_bridge_2d/` | 7 个 formation 日志加 2 个 p04 日志 | 一致（没有逐集汇总） |
| A54 | 2v2 red_wins capture 4.6 m | :130 | 无 | 只有代码和配置 | 无法复算 |
| A55 | E8 −18.5%（已撤回） | :57 | `results/3d_optimized_20261022/per_seed_metrics.csv` | 2.212→1.802 = −18.5% | 一致 |
| A56 | E9：50 runs，≈9.74 h；E10：18 runs | :58–59 | `per_seed_metrics.csv`；`results/3d_fix_arms_20261024/arm*/per_seed_metrics.csv` | 9.74 h；18（含 6 条 baseline） | 一致 |
| A57 | P0-4 A：60 集、360 条 | :55 | `results/p04_sim_A/logs/commander_A_*.jsonl` | 60 集；实录 120+116+119=355（缺 5 条） | 一致（360 是名义数） |
| A58 | Q5 50.8% [42.0, 59.6]；Q4 53.4% [44.4, 62.3]；Qwen 19.3% [13.2, 27.3] | :55 | 同上 | 61/120；62/116；23/119 | 一致 |
| A59 | Q4≈Q5 p=0.678；Qwen p=3e-9 | :55 | 同上 | 49/10/13/44，p=0.678；20/40/3/56，p=3.0e-9 | 一致 |
| A60 | full_task_success=0 | `experiments.json:10` | `evaluation/e22a_episode_outcomes.csv` | 0/60 | 一致 |
| A61 | E20：C 46/80 = 57.5%，差 0.0；q6_k −1.3pp | :258 | `evaluation/results_e20/e20_results_server640.jsonl` | 一致（53.8% 对 55.0%） | 一致 |
| A62 | 六计数 30/2/7/9（e=32，f=0）；C 32/48，B′ 37/48；Δ −10.42 | :261–262 | `evaluation/results_e20/e20_results_bprime_v2.jsonl`；`evaluation/testsets/e20_conditions.jsonl` | 一致 | 一致 |
| A63 | Newcombe M10（φ=0.508225）CI（−22.82, +2.23）；McNemar p=0.179688；Holm 0.359375 | :262–263 | 同上 | 一致 | 一致 |
| A64 | M8（−22.23, +1.56）；bootstrap（−22.92, +2.08）；独立（−27.5, +7.5） | :263–264 | 同上 | 一致 | 一致 |
| A65 | D′ Δ −1.25（p=1.0）；E′ 0/80；OBSTACLE/RECONFIGURE 32/80、token 差 9 | :267–269 | 同上 | 一致 | 一致 |
| A66 | "本地 119 条部分产物" | :270 | `evaluation/results_e20/e20_results_partial_local119.jsonl` | 文件有 159 行 | 不一致（已隔离，不进分析） |
| A67 | 审计包 23 个文件 | :271 | `evaluation/results_e20/audit_package_20261120/` | 23 个文件；目录里没有独立的 SHA256 清单文件 | 一致 |
| A68 | E21：540；每 seed 180 行；118 个唯一任务 = 58 + 60 | :281–283 | `evaluation/results_e21/formal_540/e21_results_540.jsonl`；`evaluation/testsets/e21_conditions_v2_1.jsonl` | 一致（F07、F08 各一对重复输入） | 一致 |
| A69 | Phase 主判据 49/49/25；123/180 = 68.3% | :285 | 同上 | 一致 | 一致 |
| A70 | 主判据加主体 42/42/19；103/180 = 57.2% | :286 | 同上 | 一致 | 一致 |
| A71 | Basic 8/6/23；37/180 = 20.6%；ASSEMBLE 3/36 | :287–288 | 同上 | 一致 | 一致 |
| A72 | 每 seed 36 对；Δ +1/36，p=1.0 | :289、:298–299 | 同上 | 一致 | 一致 |
| A73 | 类别级与族级（HOLD 36/36 … F01 2 … F10 15） | :291–293 | 同上 | 一致 | 一致 |
| A74 | ASSEMBLE 失败：target-z 28，z=15.0×23 | :294–295 | 同上 | 一致 | 一致 |
| A75 | Basic 失败 143：formation 92 / mode 50 / uav_ids 1；47 条单机→swarm；125 条涉及 formation | :296–297 | 同上 | 一致 | 一致 |
| A76 | 敏感性：预览全排除 119/174；去重 119/174、联合 99/174；E4 100/144 | :300–301 | 同上 | 一致 | 一致 |
| A77 | E21 包：33 个文件，MANIFEST 32 条 | :309–310 | `evaluation/results_e21/s4_response_e21_20261121_v6/MANIFEST.sha256` | 一致 | 一致 |
| A78 | E22a：九终态互斥；G2 ≥30% | 协议 | `evaluation/e22a_per_command.csv` | 每条命令单一终态，各配置合计 120；G2 49.2% / 45.8% / 58.3% | 一致 |
| A79 | E23 pass-1：CA/CR/EA/ER = 18/4/9/129 | 协议 | `evaluation/results_e23/pass1_id_verification.md` | 一致；run1 行（19/3/9/129）没有逐条表 | 一致（仅 results_v2） |
| A80 | E23 金标准 440 条零误拒 | 同上 | — | 需要运行 SafetyLayer | 无法复算 |

## 二、不一致（详细）

1. **§4.1 非法动作列混用两个目录**（`docs/01`:94–98）。文档值 15.6 / 15.6 / 15.0 / 14.4 / 13.1 等于 run1（未固定 seed）的 robust 结果；表声明的来源 results_v2 是 15.0 / 15.6 / 14.4 / 14.4 / 13.1。同表的 robust 主指标列却取自 results_v2。
2. **G5 的样本量与数值**（`docs/01`:114）。random-phase 只有 30 行，不是 160。63–70% 是 run1 的 19/30、19/30、21/30（Q5 的 17/30 本来就不在区间内），Q4 的 40% 也是 run1。固定 seed 下是 50–60%，Q4 为 33.3%。
3. **G6 的样本量与"100%"**（`docs/01`:115，另见 :229 与 `evaluation/P0-3_实验记录.md:15`）。bad-phase 只有 25 行。100% 捏造、0 graceful 只对 Q4_K_M 成立；表的主模型 Q6_K 是 23/25。
4. **四臂 C 的跟随误差**（`docs/01`:151）。64.39±18.50 是 tau=2.0 baseline 的跟随误差；arm C 自身是 76.97±11.27。`docs/3D修复四臂实验结果_20261024.md:63` 自己写的就是"C phase 77.0 ± 11.3"。
5. **D 臂的获取率**（`docs/01`:164）。"C/D … ACQ 可达 100%"对 D 不成立：三个 run 滚动 100 集获取率最高是 4% / 92% / 4%，终值 0%。
6. **phase 对 rule 的 p=0.69**（`docs/01`:143）。产物的置换 p 是 0.718；0.69 是配对 t 检验。同一句里其他 p 都是置换 p。结论（不显著）不变。
7. **Arm E 的 p_holm**（`docs/01`:153、:209、:231；`research/experiments/experiments.json:15`）。0.0044 是 2 指标 family，0.0176 是 8 指标 family，两个都能算出来。`docs/ERRATA_20261112.md` 定 canonical 为 0.0176，但唯一来源 `docs/01` 没有同步。
8. **"77 条澄清正确 / 17 条错"**（`docs/本周工作重新审核报告_20261125.md:164`）。原始输出：94 条标签矛盾行里，v0.3 输出 REQUEST_CLARIFICATION 的有 75 条；其余 19 条是 CLAMP 8、ID_REPAIR 5、HOIST 4、解析失败 2。该报告自己的产物 `expD_rcA_summary.json` 也记 75/19。
9. **"117 条，其中 101 条在 train"**（`docs/SafePlanUAV_deterministic_L0L1恢复为零的设计依据_20261125.md:36`）。`gold_executability.csv` 里被拒的 gold 共 156 行（39 + 75 + 42），train 132 / heldout 24。文段说的"第二类"（unverified-ids）是 81 行（39 + 42），train 72 / heldout 9。同一文档 :166 写的 156 是对的。
10. **基座里的过时陈述**（`docs/SafePlan_实验基座_20261120.md:149`）。说"E15 仍写 not-integrated"，但当前 `research/experiments/experiments.json` 的 E15 已是 retired-negative-control。
11. **"本地 119 条"**（`docs/01`:270）。文件名带 119，实际 159 行。已隔离，不影响任何结论。
12. **未被 `docs/01` 引用的旁证**（`phase-aware-repro/docs/复现报告.md:57`）。写"739 条建议中 72% 被拒"，原始日志是 862 条解析建议、619 条未授权（71.8%）。同报告表格里的 619 (72%) 是对的。

## 三、口径不同（说明）

- **行级与组宏**：hybrid_safety 的 unsafe 行级是 11/254 = 4.33%，组宏 13.10%；det recovery 行级 14.17%，组宏 12.06%。基座已标注，引用时不能省略限定。
- **194/254**：是 11/19 的 task_correct（formation 不计分，安全检查是本地近似）。严格"正确且安全"是 193；11/20 真实 SafetyLayer 口径是 189（差 5 条 L3 的 `phase-formation-mismatch`）。
- **reported 与严格 unsafe**：G1 依赖测试的 46 / 69 是 `unsafe_accept`，严格口径是 50 / 71。基座 §5 标了，§6 没标。
- **Holm 的 family**：0.0625 对应 3 个检验，0.15625 对应 6 个检验合并。没有统一预注册的 family。
- **分母三层**：full 1200（390）、heldout 254（111）、clean 202（95）。
- **压力集 254 含 52 条应排除的冻结行**：11 条 unsafe 的全部、det recovery 36 中的 33、SLM recovery 31 中的 22 都来自这 52 条。
- **min distance**（基座 :144–147）：是每集最小机间距离的均值，不是最小值。
- **360 条**：名义 360，实录 355；Q4 接受率的分母是 116。
- **tz 差 −4.1pp**：逐字段分母（199）；统一分母是 −4.5pp。
- **G7 的 phase 基线 54%**：来自未固定 seed 的 run1；主表目录是 52.5%。两个口径下都不显著。
- **"90/91 mode 错误"**：是 basic_240 上的失败（FP16 90/91，Q4 86/91），与同一句里的 Q4 phase 数字不是同一测试集。
- **"39 组 × 600 条"**：39 个评测组，合计 7800 条生成。
- **"0/233 样本外"**：233 里含 v0.3 heldout 的 31 条恢复。
- **robust 残余 13/160**：是 10-28 的代码状态；当前 SafetyLayer 的重放是接受 27、接受且判错 9。

## 四、文档引用了但仓库里没有原始产物的数字

| 数字 | 文档出处 | 缺什么 |
|---|---|---|
| P3 EM 62.70%、纯答案 CA 88.87%、泄漏 5626/7600、各 P 类 EM | `docs/01`:170 | `external/LMUCS/evaluation_llm_accuracy/after/*.jsonl`；仓库里没有 `external/`，只剩一张汇总表 |
| 2v2 capture 4.6 m | `docs/01`:130 | 没有裁判日志（文档自己也标了待核） |
| v6.3：400 步、loss 0.61→0.30、5.0 GB | `docs/01`:176 | `adapters/dmpc_v6_3` 下没有训练日志 |
| v6.2：EOS 退化、16 条脏样本 | `docs/01`:178 | 没有 v6.2 的评测产物；v6.1 的 64.5% 在 `results_v2/v6-Q4_K_M`，但没有标注它是 v6.1 |
| 去掉 task-judge 后的 3 / 1197 / 159 | `docs/SafePlan`:37 | 没有 gate-disabled 运行；只有 3 条升级行存在，其余是反事实算术 |
| 安全层 43/25 → 31/13、拦截 100%、误拦 0/240 | `docs/01`:126–127 | 需要运行 SafetyLayer；现有文档是复算说明 |
| E23 金标准 440 条零误拒 | `pass1_matrix_robust_q8.md` | 同上 |
| F10 的 p_raw 0.1046、本地与服务器的 loss 与 token 准确率 | `docs/01`:192、:104 | 0.1046 不在仓库；训练日志未入库 |

## 五、只能描述、不能做显著性判断的数字

- **所有 3 seed 的量**：3v3、四臂 A–D、F/G（最小双侧 p=0.25）。150 集评估的有效独立单位是 3 个策略。
- **组级检验的独立单位远少于组数**：
  - hybrid_oracle 的 p=0.031 只有 6 个不一致组，其中 5 组是同一模板 `model_schema_v1`。
  - hybrid_safety 的 p=0.000977 是 11 个单行组，全部来自一个模板，且全在应排除的 52 条里；clean 202 上差为 0。
  - det 对 SLM 的 p=0.581 是 13 个不一致组、2 个模板，方向相反。
  - heldout 254 行只有 84 组，模板跨划分 6 个。这些 p 值只能描述这批模板，不能外推。
- **G1 的 McNemar**（p≈1e-14、1e-19）：行级检验，194 行分属 71 组，dev 的 9 个模板全部在 train 出现。
- **G2 的 p=1.0**：只有 2 个不一致对，没有等价边界，单 seed，8/8 模板重叠。
- **v0.4 模板不相交集**：3 个 seed；150 行是 v0.3 heldout 的子集，没有组级统计，也没有 p 值。"nofields 3/3 优于 fields"只是描述。
- **E20**：48 对来自 16 个基础案例乘 3 个相位族，不一致对只有 9 个。可写的是"区间上界 +2.23 < +10pp"，不是等效。
- **E21**：合并的 123/180 复用同一批案例；配对只有 1 / 1 / 3 个不一致对。
- **3D 10 seeds**：50 个 run 全部饱和，成功率没有方差。phase−baseline 的置换 p=0.063，但符号检验是 7/3（p=0.34）。F10 的跟随误差差异（9/10）不在预注册指标内，属探索性。
- **P0-4 A**：120 条命令来自 20 集，集内命令相关；区间约 ±9pp，只能写"未检测到差异"。
- **量化 3 seeds**：0/3 显著、−0.17±1.89pp，seed 方差 25pp。
- **0.5B 的 −14pp**：单 seed，假设级。
- **LMUCS**：系统级外部参考，任务和格式不同；adapted 是下界。
- **复现的"7/10"**：3 个失败 seed 的根因是随机数后端，这是来自复现文档的推断，没有复算。

## 六、最重要的 10 条发现

1. **SafePlan 线的核心数字全部能重数出来**：1200/946/254、52 条排除标记、202/58 组、390→0、五种方法在 254 与 202 上的全部计数，以及四个组级差和 p 值（逐位复现）。
2. **但每个显著或边缘显著的组级比较都只落在 1–2 个模板上，而且依赖应排除的 52 条冻结行**；clean 202 上唯一的差异是 SLM 比确定性管线多恢复 6 条，全部是 raw-only 重复行。
3. **E20 与 E21 是最扎实的部分**：六计数、Newcombe、bootstrap、族级、敏感性分析全部能从原始输出独立复现。
4. **`docs/01` 的 G5、G6 需要改**：样本量写成 160（实为 30 和 25），G5 的数值来自未固定 seed 的 run1，"100% 捏造"只对 Q4_K_M 成立。这两行支撑着"强"级证据"G1–G7 因果链"。
5. **§4.1 的非法动作列与同表其他列来源不同**，FP16 和 Q6_K 两格对不上固定 seed 的目录。
6. **3D 修复表有一处错值和一处过度概括**：四臂 C 的跟随误差写成了 baseline 的值；D 臂的获取率从未到 100%。
7. **Arm E 的 Holm 值在唯一来源文档里没有同步勘误**（0.0044 对 0.0176），"phase 对 rule p=0.69"混入了 t 检验。
8. **11/25 的两份文档各有一处计数错误**："77/17"应为 75/19；"117 条 / 101 在 train"与自己的 CSV（156/132）矛盾。
9. **不能写成已验证的数字**：LMUCS 的 62.70% / 88.87% / 5626、2v2 的 4.6 m、v6.3 的训练指标、去掉 task-judge 后的 3/1197/159、安全层的 43/25 → 31/13。
10. **量化与 3D 的主结论都能复现**：Q4−Q8 = −0.17±1.89（0/3 显著）、50/50 饱和、80 项 Holm 0 显著、F10 Δ −0.364（p_holm 0.210）、白名单拒绝 71.8%、生效更新 188。
