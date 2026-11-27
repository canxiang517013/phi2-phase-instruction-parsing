# SafePlan-UAV：Methods + Experiments 写作大纲（2026-11-20）

> 状态：**outline only**。claims E/F/G/H 均为 `proposed`；本文件不写正文、不新增 claim、不改数字、不改 `claims.json` / `evidence_ledger.jsonl` / `experiments.json` / `results/` / `docs/01`，也不做投稿决定。
>
> 数字源：`projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md` + `evaluation/` + `results/`。`docs/01_实验基座_20261027.md` 是 AST 旧线，对 E–H 覆盖为 0，**不得**作为本条线数字源（`audit_20261120.md §缺口 P2-1`）。
>
> 日期口径：`nominal_work_date=2026-11-20`；实际 `created_utc` 见 ledger / `run_meta`。不得把名义日写成实际完成日；v0.4/消融/3v3 无 artifact `created_utc`，只能标 ledger-assigned/approx。
>
> 证据口径：所有 `EV-…` 均来自 `research/evidence/evidence_ledger.jsonl`。`EV-MUP-*` 是 MULTIUAV-PLAT 的判据/机制参照，**不支撑本项目结果**（`research/papers/paper_notes/MULTIUAV-PLAT.md §证据卡摘要`）。

---

## 0. 结构与覆盖检查

- 共 6 个 bullet：Methods 3 个（M1–M3），Experiments 3 个（X1–X3）。
- 每个 bullet 只回答三件事：**要证明什么 / 用什么设计 / 用什么指标**；不写段落、不写结果数字。
- 每个 bullet 绑定 `claim_id` + ledger 中真实存在的 `evidence_id`，并标注 evidence strength 与 boundary。
- 正文写作时每段最多一个 claim；M1/M2/X1 内含两个 claim 的，正文必须拆段，不得混写。

| claim | 绑定 evidence（ledger） | 独立证据数 | 当前可写级别 |
|---|---|---|---:|---|
| E | EV-E-01, EV-E-02, EV-E-03（+ EV-MUP-01 参照） | 3 个 artifact/doc，但 clean 202 头条只有 EV-E-02 一个 artifact | 窄结论（clean 202 oracle-free）+ boundary（full 1200） |
| F | EV-F-01, EV-F-02, EV-F-03（+ EV-MUP-02/04/05 参照） | 3 条，但同属一个 three-method summary/CSV 族 | boundary（stress-set 失败机制） |
| G | EV-G-01, EV-G-02, EV-G-03 | 3 条；G1 与 G2 是两个不同实验 | G1 可写；G2 只能 boundary |
| H | EV-H-01, EV-H-02 | 2 条，但 EV-H-01 是 EV-H-02 的一个 seed，**不独立** | 仅描述性负对照；不做推断 |

---

## 1. Methods outline（3 bullets）

### M1 — deterministic validator + repair pipeline 的判定语义

- **要证明什么**：pipeline 的“修复”不是让模型重写输出，而是确定性门控 + 候选修复 + 显式放弃；`safe outcome` 与 `task command recovery` 是两个不同因变量，不能互相替代。
- **用什么设计**：
  - 写清四类出口：accept / repair / clarify / fallback，以及每类出口的判定条件与“不可执行”条件。
  - 写清 SafetyLayer 的检查维度（按 `src/common/safety_layer.py` 的实际检查项列出，不在正文新增检查项）与 repair operators 的输入输出契约。
  - 写清链路状态/上下文检查对“陈旧指令、断连、过期状态”的处理（以 pipeline 代码契约为准）。
  - 把 task-judge escalation 单独列为**可选 oracle 门**：默认不计入 deployable 配置；正文必须同时给出“含该门 / 去该门”的两种口径。
  - 分母分层声明：full 1200（train+heldout）/ heldout 254（stress set）/ clean 202（排除 `final_eval_exclusion`）。三层不得混用。
- **用什么指标**：`unsafe execution`（定义：SafetyLayer 接受但 task 错误或 context-unsafe）、`safe outcome`、`task command recovery`、`clarification`、`safe fallback`、`stall`；每项给出行级定义与组级聚合规则。
- **claim / evidence**：
  - `E`｜`EV-E-01`（strength=strong；full 1200 baseline/policy 全量）、`EV-E-02`（strength=strong；clean 202 deterministic）、`EV-E-03`（strength=strong；52 条 `final_eval_exclusion` 边界）。
  - `EV-MUP-01`（strength=medium，supports=partial；只作“命令被接受 ≠ 任务完成”的判据参照）。
- **boundary**：full 1200 的 safe/unsafe 结论含读取 `expected` 的 task-judge escalation，**不能写 oracle-free**；只有 heldout 254 / clean 202 的 task-judge 触发数为零，才可写 oracle-free。`safe outcome` 不是 recovery；`EV-MUP-01` 不支撑本文结果。
- **正文段落切分**：Methods §x.1 系统边界与四类出口（claim E）；§x.2 三层分母与 oracle 门披露（claim E）。每段一个 claim。

### M2 — hybrid 组合与 oracle 上界的分离

- **要证明什么**：`hybrid_safety` 是“SLM 提议 + deterministic fallback”的可部署组合；`hybrid_oracle` 是使用 gold task-correct/recovery 门的上界，**不是方法**。二者必须在方法层就分开定义，不能合成一个“hybrid”。
- **用什么设计**：
  - 在同一批 SLM 输出上做 post-hoc 组合，固定 SLM 输出不变，只改变门控与 fallback 规则。
  - 定义错误层级 L1/L2/L3，并明确 `L2_subject_provenance` 是“通过 SafetyLayer、但最终任务语义不满足”的类别。
  - 把 semantic post-validator 写成**未实现的缺口**，不写成已解决方法；oracle 门只用于估计“若语义判定完美”的上界。
  - 对比对象：hard reject / deterministic / SLM-only / hybrid_safety / hybrid_oracle，同一批样本、同一判据。
- **用什么指标**：`safe` / `recovery` / `unsafe` / `stall` 的行级计数与组级 macro；模板集中度（unsafe 与 oracle 增益各落在多少模板）；oracle 与 deployable 的差值单列；`executed` 列语义必须按 `task_recovery` 解释，不能当执行命令数。
- **claim / evidence**：
  - `F`｜`EV-F-01`（strength=strong；hybrid_safety）、`EV-F-02`（strength=medium，supports=partial；hybrid_oracle 上界）、`EV-F-03`（strength=medium；L2 语义 unsafe）。
  - `EV-MUP-04`（strength=medium；verification 只承诺 task-level pass/fail）、`EV-MUP-05`（strength=medium；movement checks 提升但最终条件回退的机制参照）。
- **boundary**：`hybrid_safety` 在 stress set 仍有 L2 语义 unsafe，clean 202 上其 unsafe 与 deterministic 相同；unsafe 全部集中在 52 冻结行与单一模板，oracle 增益组只覆盖少数模板；oracle recovery 的 raw p 通过、Holm 后不通过。不得写“加兜底 unsafe=0”或“hybrid_safety 可单独部署”。
- **正文段落切分**：Methods §x.3 组合策略与错误层级（claim F）；§x.4 oracle 上界与 deployable 边界（claim F）。

### M3 — 字段消融的两套设计：训练时移除 vs 推理时移除

- **要证明什么**：G 是两个可分离命题——**G1**：现有 full 模型在推理时依赖 `task_type` / `scenario_family`；**G2**：训练时移除字段在 fresh 同模板 dev 上“未检测到差异”。G2 不是等价性证明，不能升级为“移除无损失”。
- **用什么设计**：
  - G1：同一个 full adapter，在三种输入上评同一 group-disjoint dev：完整 prompt / 去 `task_type` / 去两者；只改变推理输入，不重训。
  - G2：`fields` 与 `nofields` 两个 adapter，在同一 fresh group-disjoint dev 上配对；预先声明推断边界（单 seed、无 equivalence margin、模板重叠、非最终 locked test）。
  - 两套设计分别对应两个不同数据集与两个不同 seed，不得混为一个“消融”。
- **用什么指标**：operator accuracy、task correct、**严格本地 `safety_ok & !task_correct`**（不得只用 reported `unsafe_accept`）、template overlap、raw-only 重复行数、executable vs non-command 分解、exact McNemar（只作描述）。
- **claim / evidence**：
  - `G`｜`EV-G-03`（strength=strong；推理时移除字段的依赖测试）、`EV-G-01`（strength=medium；nofields）、`EV-G-02`（strength=medium；fields 对照）。
- **boundary**：G1 强、G2 弱；G2 单 seed、discordant 极少、无 equivalence margin；fresh dev 的模板全部在 train 出现，且多数非命令样本由 `task_type` 决定期望动作；`local_safety_ok` 是结构/包络近似，不是三方法的真实 SafetyLayer。task accuracy 只能作“同模板 fresh smoke”，不能写自然语言泛化，也不能与 v0.3 的 heldout 数字直接比较。
- **正文段落切分**：Methods §x.5 G1 依赖测试（claim G）；§x.6 G2 训练时移除与推断边界（claim G）。

---

## 2. Experiments outline（3 bullets）

### X1 — 分母分层、oracle 敏感性与多方法配对（claims E + F）

- **要证明什么**：E/F 的数字只在明确分母与推断单元下成立；同一评测装置同时产生 pipeline 行（E）与多方法行（F），必须按 full 1200 / heldout 254 / clean 202 三层报告，不能把 254 当独立样本、不能把 full 1200 的 0 unsafe 当 oracle-free。
- **用什么设计**：
  - 总体：v0.3 1200 条（946 train / 254 heldout）；heldout 84 组、28 模板；clean 202 为排除 52 条 `final_eval_exclusion`（26 组）后的子集，58 组。
  - 主分析放 clean 202；254 作 stress set；full 1200 只用于 pipeline 全量与 oracle 披露。
  - E 的敏感性：含 task-judge / 去 task-judge 两版对照；heldout/clean 单独报告 task-judge 触发数。
  - F 的配对：hard reject / deterministic / SLM-only / hybrid_safety / hybrid_oracle 在同一批 254 行上逐条配对；clean 202 重复同一套。
  - 统计：推断单元为组（84 / 58），组宏等权；bootstrap CI（2000 次）；精确 sign test 只用 discordant 组；三组比较给 Holm。
  - 敏感性分析：raw-only 跨 split 重复行“去/留”两版；模板级敏感性/置换单列；oracle 与 deployable 分栏。
  - 报告口径：partial / complete failure 分开（参照 `EV-MUP-03` 的 Passed + Total Failed ≠ total 结构）。
- **用什么指标**：safe / recovery / unsafe / stall；组级差 + 95% CI；行级比例只作描述并注明组内相关；oracle 增益的 raw p 与 Holm p 并列。
- **claim / evidence**：
  - `E`｜`EV-E-01`（strong）、`EV-E-02`（strong）、`EV-E-03`（strong）。
  - `F`｜`EV-F-01`（strong）、`EV-F-02`（medium/partial）、`EV-F-03`（medium）。
  - 报告口径参照：`EV-MUP-02`（medium；四层指标区分完全失败/部分完成）、`EV-MUP-03`（strong/partial；binary pass/fail 会漏掉最大中间态）。
- **boundary**：254 是 stress set，不是独立样本；SLM unsafe 全部来自 52 冻结行与单一模板；oracle 增益组只覆盖少数模板；clean 上 SLM vs det 的 recovery 差异由 raw-only 重复行驱动，去掉后组级差异消失（见 §3.2）；无外部基线、无真实飞行。组级 p 值不能按模板数解释。
- **正文段落切分**：Experiments §y.1 setup 与三层分母（claim E）；§y.2 E 的 oracle 敏感性（claim E）；§y.3 F 的五方法配对（claim F）；§y.4 统计与 raw-only/模板敏感性（claim F）。

### X2 — fresh 同模板 dev 的字段实验（claim G）

- **要证明什么**：G1 的推理时依赖效应可重复；G2 只能作为“未检测到差异”的同模板 smoke，并明确它不能支持自然语言泛化或与 v0.3 横比。
- **用什么设计**：
  - G1：194 条 group-disjoint dev（71 组），full adapter × 三种输入（完整 / 去 task_type / 去两者）。
  - G2：160 条 fresh dev（58 组），fields vs nofields 配对；报告 executable 与 non-command 的构成。
  - 泄漏/重复披露：template overlap、`task_type`-leaky 比例、raw-only 重复行（具体计数见 §3.1/§3.2）。
  - 严格口径重算：`safety_ok & !task_correct`；注明 `local_safety_ok` 不是真实 SafetyLayer。
  - 未完成项显式列出：multi-seed、template-disjoint heldout、人工/自然语言 heldout、真实 SafetyLayer 评估。
- **用什么指标**：operator / task；strict local unsafe；template overlap 与 leaky 比例；executable vs non-command 分解；exact McNemar（描述性）；不报单一 task accuracy 头条。
- **claim / evidence**：`G`｜`EV-G-01`（medium）、`EV-G-02`（medium）、`EV-G-03`（strong）。
- **boundary**：单 seed；G2 无 equivalence margin；模板全部重叠；fresh dev 不是最终 locked test（dataset 叫 `heldout`、eval 叫 `ablation_dev`，正文统一称“fresh group-disjoint dev, held out from training”）；不能写“v0.4 已证明自然语言泛化”，不能写“v0.4 unsafe=0 是严格口径”。
- **正文段落切分**：Experiments §y.5 G1；§y.6 G2 与构成分解；§y.7 不能支持的结论（放 Limitations 呼应）。

### X3 — 3v3 负对照（claim H）

- **要证明什么**：在预注册退役规则下，3v3 随机化 3 seeds 不能形成捕获能力，只登记为负对照；不用于方法优势、不写“已验证”。
- **用什么设计**：
  - 3 seeds（20261121/22/23）；每 seed 200 training episodes；50 eval episodes/seed，共 150 eval episodes。
  - 预注册退役规则作为分析前提；只做描述统计，不做 seed 级显著性宣称。
  - 报告 full-capture/red win、partial capture（至少一次 capture 的 episode）、collision、boundary、min distance、mean steps。
  - `capture_success_rate` 注明实现为 `mean(red_win)`，不是 capture event count。
- **用什么指标**：red win/full-capture rate；partial capture episode 比例；collision/boundary episode 率；min distance；跨 seed 的 mean±std（描述性）。
- **claim / evidence**：`H`｜`EV-H-01`（strength=medium；单 seed）、`EV-H-02`（strength=strong；3-seed 汇总 doc，但与 EV-H-01 同族）。
- **boundary**：3 seeds 的 seed 级精确双侧最小 p=0.25，只能描述；`EV-H-01` 是 `EV-H-02` 的一个 seed，不构成两条独立复现 → 按质量门降级为描述性负对照；`experiments.json` E15 仍为 stale `not-integrated`，正文不得引用 E15 作为当前状态；不写“3v3 六机已验证”“可作主实验”。
- **正文段落切分**：Experiments §y.8 负对照设置与退役规则（claim H）；Limitations 对应一条。

---

## 3. claim–evidence gaps

### 3.1 逐 claim 的“能写到哪 / 只能 boundary / 要补什么”

| claim | 现在能写到什么程度 | 只能 boundary 的部分 | 需要补的实验/分析 | 阻塞级别 |
|---|---|---|---|---|
| **E** | clean 202 deterministic：oracle-free 的 safe 202/202、unsafe 0（recovery 3）；heldout 254 的 task-judge 触发为 0 | full 1200 的 390→0 含 3 条读取 `expected` 的 task-judge escalation；去门后至少 3 unsafe/1197 safe/159 executed；`safe outcome` ≠ recovery；clean recovery 仅 3/202 | **P0-E1**：重跑不含 gold task judge 的 pipeline，或在正文完整披露 3 条 oracle 行的分母/位置；clean 202 的 0 unsafe 保留为唯一 oracle-free headline | P0 |
| **F** | stress set 的失败机制：hybrid_safety 有 L2 语义 unsafe；hybrid_oracle 是上界；clean 202 上 SLM/hybrid unsafe=0 | 11 条 unsafe 全属 52 冻结行、1 模板、11 组；oracle recovery +0.028 raw p=0.031、Holm 0.0625、6 组/2 模板；hybrid_safety unsafe +0.131 是组宏（行级 4.33%）；`executed` 列语义错误 | **P0-F1 semantic post-validator**：设计可部署规则识别 `L2_subject_provenance`，在独立模板/独立 stress set 上评估；**P0-F2**：模板级置换/敏感性 + Holm 统一；**P0-F3**：修正 `executed` 语义后重算 | P0 |
| **G** | G1：full adapter 推理时移除字段，operator 显著下降（76.29%/64.43%），p<1e-13，194 dev | G2：160/58 组、单 seed、2 discordant、净差异 0、exact McNemar p=1.0；8/8 模板重叠；112/160 leaky；strict unsafe fields 2/nofields 1；无 equivalence margin | **P0-G1 template-disjoint heldout**：heldout 模板不得出现在 train；**P0-G2 multi-seed**：≥3 seeds 重训 fields/nofields；**P1**：真实 SafetyLayer 重算 strict unsafe；人工/自然语言 heldout | P0/P1 |
| **H** | 3 seeds × 200 training；50 eval/seed=150 eval；red win/full-capture 0/150；blue 150/150；partial capture 35/150；按预注册规则退役 | 3 seeds 只能描述，seed 级最小 p=0.25；EV-H-01 与 EV-H-02 同族，不独立；E15 仍 stale | 无需为负对照补实验；若要恢复为正实验，需重新预注册并做功效分析（当前不推荐） | 非阻塞（保持负对照） |

### 3.2 跨 claim 的共性缺口

- **semantic post-validator（F 的核心缺口）**：当前 `hybrid_safety` 只能把 stall 降为 0，不能识别通过 SafetyLayer 的 L2 语义错误。必须把“可部署语义校验”作为独立方法组件设计并单独评估；在未实现前，F 只能写失败机制，不能写“安全闭环”。
- **raw-only 敏感性（E/F）**：v0.3 heldout 有 47/254 行、28 个 raw 值在 train 出现；clean 202 有 35 行。clean 的 SLM recovery 9 vs det 3 由 6 条 raw-only 行、5 个 schema 组驱动；去掉后 167 行/49 组、det=SLM=3、组级差 0。正文必须把 raw-only 去/留两版并列，不能只报 9 vs 3。
- **template-disjoint heldout（G）**：v0.4 fresh dev 的 8/8 模板都在 train 出现，且 train 含 640 条同模板 fresh 样本；在模板不重叠的 heldout 上重评前，98.13% 不能支持泛化。
- **多 seed（G/H）**：G2 单 seed；H 只有 3 seeds（最小 p=0.25）。G2 需要 ≥3 seeds 才能谈“未检测到差异”；H 保持负对照，不扩 seed 追显著。
- **外部基线**：目前没有可运行的外部方法对照（MULTIUAV-PLAT 只提供判据/报告口径，不提供同任务结果；其代码/benchmark 未在本项目跑通）。因此不得写 SOTA / 优于现有方法；Related Work 只能做机制对比。
- **SITL / 实机**：SafePlan 证据是数据级 + SITL/仿真代理，不是 flight test；不得把 SITL 写成实机飞行，不得把 pilot 写成稳定结果。
- **254 条不是独立样本**：推断单元是 84 组（clean 58 组）；所有主结论必须给组级 CI，行级比例只作描述。
- **元数据与可追溯性**：三方法/pipeline `git.dirty=true`，只 hash 入口脚本，未 hash `src/common/safety_layer.py` / `repair_operators.py`；v0.4/消融/3v3 无 `run_meta`（缺 git/created_utc/脚本 hash）。Methods 的复现段必须如实写这些缺口，不能写“完全可复现”。
- **命名冲突**：v0.4 dataset `heldout` vs eval `ablation_dev`；正文统一写“fresh group-disjoint dev（held out from training），非最终 locked test”，并说明 8/8 模板重叠。

---

## 4. 禁用写法（正文与图注都不得出现）

| 禁用写法 | 必须改成 |
|---|---|
| “full 1200 的 0 unsafe 是 oracle-free” | “full 1200 的 0 unsafe 含 3 条读取 `expected` 的 task-judge escalation；去该门后至少 3 unsafe/1197 safe/159 executed；只有 heldout 254/clean 202 的 task-judge 触发为 0，可写 oracle-free” |
| “hybrid_oracle recovery 显著” | “raw p=0.031，Holm 后 0.0625；6 个 discordant 组/2 个模板；方向为正但很小，不显著” |
| “v0.4 98.13% 是自然语言泛化” | “同模板 fresh dev smoke：48 executable 45/48 + 112 non-command 112/112；8/8 模板重叠；112/160 task_type-leaky；不能与 v0.3 76.38% 直接比较” |
| “3v3 已验证” / “3v3 六机已验证” / “3v3 可作主实验” | “3 seeds 负对照，按预注册规则退役；red win/full-capture 0/150；partial capture 35/150；seed 级精确双侧最小 p=0.25，只描述” |
| “254 条独立样本” | “254 条 = stress set，84 组；主分析 clean 202/58 组；推断单元是组，不是行” |
| “safe outcome = task recovery” | “safe outcome 与 task command recovery 分开报告；clean deterministic safe 202、recovery 3；full 1200 safe 1200、recovery 156” |
| “hybrid_safety 可单独部署 / 加兜底就 unsafe=0” | “hybrid_safety 在 stress set 仍有 L2 语义 unsafe；clean 202 上其 unsafe 与 deterministic 相同；semantic post-validator 未实现” |
| “v0.4 / 消融 unsafe=0 是严格口径” | “reported `unsafe_accept`=0；严格 `local_safety_ok & !task_correct` 非 0（v0.4 fields 2 / nofields 1；消融 3/6/5）；且 local safety 不是真实 SafetyLayer” |
| “3 seeds × 200 集” | “3 seeds × 200 training episodes；50 eval episodes/seed，共 150 eval” |
| “Q4 悬崖 / Q4 稳定伤 z 约 5pp / 3D phase-aware 优于 baseline” | 这些是 A–D 旧线禁用项，SafePlan 正文不引用、不借用其数字（见 `claims.json` forbidden_wording / `research_brief.md §3`） |

> `forbidden_claims_found` 只在“正文已生成文本”上判定；本文件是 outline，上表是**否定清单**，不是对禁用主张的复述。正文生成后必须重新扫描。

---

## 5. 输出契约

```json
{
  "section": "Methods+Experiments",
  "claims": ["E", "F", "G", "H"],
  "evidence_ids": [
    "EV-E-01", "EV-E-02", "EV-E-03",
    "EV-F-01", "EV-F-02", "EV-F-03",
    "EV-G-01", "EV-G-02", "EV-G-03",
    "EV-H-01", "EV-H-02",
    "EV-MUP-01", "EV-MUP-02", "EV-MUP-03", "EV-MUP-04", "EV-MUP-05"
  ],
  "word_count": 0,
  "forbidden_claims_found": [],
  "open_issues": [
    "E: full 1200 的 0 unsafe 依赖 3 条 task-judge oracle 行；只有 heldout 254/clean 202 可写 oracle-free；需重跑无 task judge 版本或完整披露",
    "E/F: clean 202 的 SLM 9 vs det 3 由 6 条 raw-only 行/5 个 schema 组驱动；去 raw-only 后 167 行/49 组、det=SLM=3；必须并列敏感性",
    "F: 11 条 unsafe 全属 52 冻结行/1 模板/11 组；6 个 oracle 增益组仅 2 模板；Holm 后 oracle recovery p=0.0625，不显著",
    "F: semantic post-validator 未实现；hybrid_safety 不能识别通过 SafetyLayer 的 L2 语义错误；需独立设计与评估",
    "G: G2 仅单 seed、2 discordant、无 equivalence margin、8/8 模板重叠、112/160 task_type-leaky；需 template-disjoint heldout 与多 seed",
    "G: reported unsafe_accept=0 不是严格口径；strict local safety_ok & !task_correct 非 0；local safety 不是真实 SafetyLayer",
    "H: EV-H-01 与 EV-H-02 同族，不构成两条独立证据；3 seeds 最小 p=0.25；只能描述性负对照；experiments.json E15 仍 stale",
    "254 是 stress set 不是独立样本；推断单元为 84 组（clean 58 组）",
    "无外部基线；MULTIUAV-PLAT 仅作判据/报告口径参照，不支持 SOTA 或优于现有方法",
    "无实机飞行；SITL/仿真代理不得写成 flight test；pilot 不得写成稳定结果",
    "元数据缺口：git.dirty=true、未 hash safety_layer.py/repair_operators.py；v0.4/消融/3v3 无 run_meta",
    "v0.4 split 命名冲突（dataset heldout vs eval ablation_dev）；正文统一称 fresh group-disjoint dev，非 locked test"
  ]
}
```
