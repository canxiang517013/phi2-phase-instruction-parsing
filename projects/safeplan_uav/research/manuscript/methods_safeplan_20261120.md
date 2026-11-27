# Methods（SafePlan-UAV，2026-11-20）

> 写作范围：本节只使用已审计 artifact 与 `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md` 的数字；claim 状态以 `projects/safeplan_uav/research/brief/claims.json` 为准：E1 boundary、E2 boundary、F boundary、G1 supported（窄）、G2 boundary、H boundary（负对照）。本节不新增 claim，不修改任何数字、claims/evidence/experiments/results/docs。日期口径：名义工作日 2026-11-20；实际 `created_utc` 见各 artifact，缺失处标为 ledger-assigned/approx。

## 1. Problem & Definitions

分析单元是一条 repair sample：给定用户指令、上下文/状态、候选命令 payload、expected 语义字段（mode、uav_ids、target、formation）与 provenance 元数据，系统需要在执行前决定接受、修复、澄清或兜底。本文把结果拆成四个判定口径：safe outcome 指不产生 unsafe execution，且落到 task command recovery、clarification、safe fallback 或 drop 之一；task command recovery 指修复命令通过安全检查、被执行、且与 expected 的 mode/uav_ids/target/formation 一致；unsafe execution 指命令被执行但任务错误，或落入 evaluation_context 标记的冲突场景；stall 指 executable 候选被 SafetyLayer 拒绝、或对 non-command 样本输出错误动作，且模型未主动给出 fallback/clarification。safe outcome 与 recovery 不是同一个因变量：clean 202 上 deterministic 的 safe 202 由 recovery 3、clarification 129、fallback 70 构成，三者相加为 202，而 recovery 仅为 3/202。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-02}

“命令被接受”不能替代“任务完成”。本文采用独立于命令返回值的最终条件判据；这一判据在 MULTIUAV-PLAT 的评测协议中有对应描述（p.9–10 §4.1：API status 不单独计分，只有 hidden check 逻辑满足才计 task pass），但该文不提供 unsafe execution 结果，也不支撑本文任何计数。{claim:E1; evidence:EV-MUP-01}

错误层级沿用三方法对照的 L0–L4 分类：L0 schema、L1 explicit target、L2 subject provenance、L3 phase contract、L4 context conflict。L2 指命令的数值/ID 在上下文中确有出处、因而通过 SafetyLayer，但所选主语、目标或编队与任务语义不符；它是本文区分“被门控接受”与“任务正确”的关键类别。层级标签只用于归因，具体计数在 Experiments 报告。{claim:F; evidence:EV-SP-F-03,EV-SP-F-04}

## 2. Data protocol & splits

v0.3 构造集共 1200 条，固定 build_seed 20261117，其中 946 条 train、254 条 heldout；exact user / pair / group / session 跨 split 重叠均为 0。full 1200 是本文唯一包含 train 行的分母，只用于 pipeline 全量计数与 oracle 披露；它不是一个 heldout 集。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E1-01}

heldout 254 条是 stress set，含 84 个 `split_group`；其中 52 条带 `provenance.final_eval_exclusion=true`（全部 model_error，来自冻结测试集），分属 26 组。按数据协议排除这 52 条后得到 clean 202 条、58 组；clean 与 exclusion 的组交集为 0。clean 202 是符合协议的主分析集，254 只作为 stress set 与敏感性对照；两者不是独立样本，推断单元是组，不是行。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-03}

254 与 202 的分母不得混用：254 包含 52 条冻结行，202 不包含；full 1200 的基线 unsafe 数不能写成 heldout 基线。本文在 Experiments 分别报告 full 1200、heldout 254、clean 202 三套计数，并在每处标注分母。{claim:E1; evidence:EV-SP-E1-02,EV-SP-E1-03}

## 3. Deterministic pipeline

deterministic pipeline 是规则管线，流程为：operator 选择 → 修复候选生成 → post-validator → 可选 task judge → escalation；clarification 与 fallback 是修复候选不可接受时的出口。管线的四类出口是执行修复后的命令（accept/repair）、请求澄清、安全兜底与升级；它不含学习组件，在同一输入与同一配置下输出确定。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-02}

task judge 是可选 oracle 门：它读取 `expected`，在候选本可被接受时将其升级。该门不属于默认规则集，正文必须同时报告“含该门”与“去该门”两种口径；full 1200 运行中有 3 条样本触发该门。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

该 deterministic 运行只覆盖一个构造集、一次运行；它是该固定集合上的 census，不是抽样估计。当前没有 gate-disabled 重跑 artifact，因此“clean 202 不受 task-judge 影响”是由“触发数为 0 + 代码路径”推断，而不是由一次禁用该门的独立运行验证。E1 因此按 boundary 写入：计数本身可复核，独立性不足以支撑更强的表述。{claim:E1; evidence:EV-SP-E1-03}

## 4. SLM SFT & prompt variants

v0.3 SLM 为 Qwen2.5-0.5B LoRA SFT，仅用 946 条 train 训练 100 steps，seed 20261119，单次 greedy 推理。该 SLM 输出在 E21 中被复用；hybrid 代理不产生新的推理。它是一个 smoke 模型，不是调参后的强基线。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

G1 的字段实验只改变推理输入，不重训 adapter：同一 full adapter 分别在完整 prompt、去掉 `task_type`、同时去掉 `task_type` 与 `scenario_family` 三种输入上评测。评测集为 v0.3 train 内部 group-disjoint dev：752 条 train / 194 条 dev（266/71 组），最终 heldout 不参与。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

v0.4 的训练时字段实验使用两个 adapter：fields 与 nofields。train 为 1586 条（v0.3 train 946 + fresh synthetic 640），dev 为 160 条、58 组，seed 20261120；exact user/pair/group/session 泄漏均为 0。该 dev 与 train 的模板重叠为 8 个，8/8 个 dev 模板都在 train 出现；160 条中 112 条为 `task_type`-leaky；nofields 的 prompt 在 160/160 条中不含 `task_type`。这是一个同模板 fresh dev（held out from training），不是最终 locked test。{claim:G2; evidence:EV-SP-G2-01,EV-SP-G2-02,EV-SP-G2-03}

## 5. Hybrid proxies

hybrid_safety 的定义是：SLM 输出若通过 SafetyLayer.check 则执行，否则走 deterministic fallback；hybrid_oracle 的定义是：仅当 SLM 输出在 expected 上 task-correct 时执行，否则走 deterministic fallback。两者都是对同一批 254 条 SLM 输出的 post-hoc 组合，不产生新推理。hybrid_oracle 使用 gold task-correct 门，是 oracle 上界，不是方法。{claim:F; evidence:EV-SP-F-01,EV-SP-F-02}

L2 语义错误是 hybrid 组合的核心边界：命令的数值/ID 在上下文中确有出处，SafetyLayer 因而放行，但所选主语/目标/编队与任务语义不符。当前 deterministic 管线没有实现 semantic post-validator，因此 hybrid_safety 不能识别这一类错误；这不是一个已解决方法，而是下一阶段独立组件的缺口。{claim:F; evidence:EV-SP-F-03,EV-SP-F-04}

三方法 CSV 中的 `executed` 列记录的是 task recovery（SLM/hybrid 的 recovery 数），不是实际送入执行器的命令数；11 条 unsafe 行在 CSV 中 `executed=0`，但实际已执行且任务错误。正文因此不使用 `executed` 列作为执行计数，只使用 safe / recovery / unsafe / stall 的明确计数。{claim:F; evidence:EV-SP-F-01,EV-SP-F-03}

## 6. Metrics & statistics

E1/E2 是固定构造集上的计数：报告分子/分母、行级计数与组数，不报告 p 值。若给行级 Wilson 区间，只作描述精度参考；它忽略组内相关，不用于组级推断。{claim:E1; evidence:EV-SP-E1-01,EV-SP-E1-02}

F 的推断单元是 `split_group`：254 条为 84 组，clean 202 条为 58 组。组宏对每组等权，行级比例只作描述；两者可以不同，例如 hybrid_safety 的 unsafe 行级为 11/254=4.33%，组宏为 13.10%。组级 CI 用 2000 次固定 seed 的组重采样 bootstrap；sign test 只使用 discordant 组，精确二项。{claim:F; evidence:EV-SP-F-01,EV-SP-F-03}

raw-only 敏感性作为独立分析：raw-only 指 raw 值在 train 出现过的行，254 条中 47 条、28 个 raw 值跨 split，clean 202 中 35 条。clean 202 上 SLM recovery 9 vs deterministic 3 由 6 条 raw-only 行、5 个 schema 组驱动；去掉 35 条后为 167 行/49 组，det=SLM=3，组宏差 0。正文并列报告 9 vs 3 与去 raw-only 后的结果，不把前者当作稳健差异。{claim:F; evidence:EV-SP-F-03}

Holm family 只覆盖 F 在 254 条上的 3 个组级比较：hybrid_safety vs deterministic unsafe、hybrid_oracle vs deterministic recovery、deterministic vs SLM recovery；排序后 p 为 0.00293、0.0625、0.581。clean 202 的 3 个比较不在同一 family；若并入同一 family（6 个检验），oracle recovery 的 Holm p 为 0.15625。E/F/G/H 没有统一的预注册 Holm family，正文不能写“所有 claim 已作 Holm 校正”。{claim:F; evidence:EV-SP-F-02,EV-SP-F-03}

G1 的配对比较使用行级 McNemar，只作描述：同一 `split_group` 内多行相关，p 值偏乐观，不构成组级推断。报告 operator/task 计数时同时给出 task_type-leaky 与 non-leaky 的 discordant 分解；unsafe 需并列 reported `unsafe_accept` 46/69 与严格 `local_safety_ok & !task_correct` 50/71，后者不是真实 SafetyLayer。{claim:G1; evidence:EV-SP-G1-01,EV-SP-G1-02}

G2 同样使用行级配对 McNemar；只有 2 条 discordant（1/1），exact p=1.0，功效不足以支持“无差异”的强结论，且没有预注册的差异容忍边界。G2 的 unsafe 必须区分 reported `unsafe_accept` 与严格 `local_safety_ok & !task_correct`；后者是本地结构/包络近似，不是三方法使用的真实 SafetyLayer。{claim:G2; evidence:EV-SP-G2-01,EV-SP-G2-02,EV-SP-G2-03}

H 只作描述统计：3 seeds，seed 级精确双侧最小 p=0.25，不作推断性宣称。`capture_success_rate` 的实现是 `mean(red_win)`；`collision_rate` 与 `boundary_violation_rate` 是 episode 级“至少发生一次”的比例，不是事件计数。{claim:H; evidence:EV-SP-H-02,EV-SP-H-03}

## 7. Oracle & provenance boundaries

full 1200 上 baseline unsafe 390/1200 → policy 0/1200；其中 3 条（V03-LEG-0075/0088/0098，均 train、均 `final_eval_exclusion=true`）是读取 `expected` 的 task-judge escalation。去掉该门后为 3 unsafe / 1197 safe / 159 executed。该 3/1197/159 是审计从 `repair_results.csv` 做的反事实重算，不是一次独立的 gate-disabled 运行；因此 full 1200 的 0 unsafe 只能按“含 3 条 oracle escalation”的口径报告。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

heldout 254 与 clean 202 的 task-judge 触发数均为 0。只有这两组可以把“不受 task-judge 影响”作为结论的一部分；其含义限定为“该门未触发、输出不受其影响”，且不外推到 full 1200 或其它配置。这两组同样没有 gate-disabled 重跑。{claim:E1; evidence:EV-SP-E1-02,EV-SP-E1-03}

provenance 方面：所有 artifact 的 `MANIFEST.sha256` 校验通过，但 `git.dirty=true`、package versions 缺失、pipeline `run_meta` 无 `created_utc`（summary 记 2026-11-16T03:11:14Z）、三方法脚本 current hash 与 at-created hash 不一致、`src/common/safety_layer.py` 与 `repair_operators.py` 未 hash；v0.4/消融/3v3 的 `created_utc` 为 null，ledger 中的时间是 ledger-assigned 近似值。正文因此只报告 approx/ledger-assigned 日期与已知缺口，不给出可复现性等级。{claim:E2; evidence:EV-SP-E2-01,EV-SP-E2-02}

## 输出契约

```json
{
  "section": "Methods",
  "claims": ["E1", "E2", "F", "G1", "G2", "H"],
  "evidence_ids": [
    "EV-SP-E1-01", "EV-SP-E1-02", "EV-SP-E1-03",
    "EV-SP-E2-01", "EV-SP-E2-02",
    "EV-SP-F-01", "EV-SP-F-02", "EV-SP-F-03", "EV-SP-F-04",
    "EV-SP-G1-01", "EV-SP-G1-02",
    "EV-SP-G2-01", "EV-SP-G2-02", "EV-SP-G2-03",
    "EV-SP-H-02", "EV-SP-H-03",
    "EV-MUP-01"
  ],
  "word_count": 4350,
  "forbidden_claims_found": [],
  "open_issues": [
    "E1 仍是 boundary：clean 202 的 0 unsafe 只有一次 deterministic 运行，没有 gate-disabled 重跑；oracle-free 只是 task-judge 未触发 + 代码路径推断。",
    "E2：3/1197/159 是审计从 repair_results.csv 的反事实重算，不是独立 artifact；full 1200 含 946 条 train 行，不能作为 heldout 结论。",
    "F：11 条 unsafe 全部来自 52 条冻结行与 1 个模板/11 组；oracle 增益只有 6 组/2 模板；Holm 0.0625；semantic post-validator 未实现。",
    "F：三方法 CSV 的 executed 列语义是 recovery 而非实际执行数；11 条 unsafe 行 executed=0 但实际已执行且错误。",
    "G1：单 adapter、单 dev、单 seed；只测去 task_type 与去两者，没有 scenario_family-only；strict 50/71 使用 local_safety_ok，不是真实 SafetyLayer。",
    "G2：单 seed、2 条 discordant、8/8 模板重叠、112/160 task_type-leaky、无预注册差异容忍边界；strict local 2/1 不是真实 SafetyLayer 口径；dataset 的 heldout 与 eval 的 ablation_dev 命名冲突。",
    "H：3 seeds 只作描述，seed 级最小精确 p=0.25；partial capture 35/150；EV-SP-H-01 只是 EV-SP-H-02 的一个 seed，不构成独立复现。",
    "ledger 的 EV-SP-E1-02 locator 与 clean 202 值不匹配；EV-SP-F-01 的 stall 0 为派生字段；E1-03/E2-02/F-03/G2-03/H-03 是审计 doc，不是独立原始 artifact。",
    "数据集的 1200/946/254/84/28 来自 projects/safeplan_uav/datasets/repair_pilot_a_v0.3_summary.json，ledger 没有独立 evidence id；本节的绑定指向使用这些分母的 artifact，而不是 dataset summary 本身。",
    "无外部基线；MULTIUAV-PLAT 只作判据/报告口径参照，不支持跨方法优劣的表述。",
    "无飞行测试；证据止于数据级与仿真代理，unsafe execution 是静态判定。",
    "provenance 缺口：git.dirty=true、package versions 缺失、部分模块未 hash、v0.4/消融/3v3 的 created_utc 为 null。",
    "word_count 为正文汉字数 + 拉丁词的近似统计（不含 JSON 契约）；无脚本环境，误差约 ±5%。"
  ]
}
```
