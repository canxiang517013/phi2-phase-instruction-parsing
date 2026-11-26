# 实验协议：E21 独立模板族 held-out 测试集

> 日期：2026-11-19｜版本：**v3（S5 四轮终审通过 2026-11-19；正式 540 条评测待三项前置：近重复双人签注、E21-PD-01 偏离审批、E21-PD-02 回归检查通过）**
> 状态历史：v1→v2（第一轮 R1–R4）→v3（第二轮 R5/R6 修正）→第四轮终审通过（2026-11-19）；
> 本行仅同步状态，历史审查记录见 decisions.md ADR-0008 各轮补充。
> 依赖：E2 归档的服务器 3 seeds × Q8_0 构建（`results/quant_3seeds_server_20261027`）
> 落点：claim A 泛化边界；论文 §5.1 新段 + Limitations + 族 registry 附录；`docs/01` 新增 E21 行
> v1→v2 修订（响应 S5 首轮审查）：
> - **E21-R1**：修正阈值符号错误。显式定义 **drop = in_domain − held_out**；分档改为 drop<0 / 0≤drop<10 / 10≤drop≤30 / drop>30（单位 pp）；分档是报告分层，不是显著性证据。
> - **E21-R2**：Basic 与 Phase **分层报告**，判据与 in-domain 同口径配对，禁止跨口径合成总分；预注册 family×stratum 覆盖矩阵与分母。
> - **E21-R3**：泛化主张定层级——新 Phase 案例加 **C-style / B′ 成对条件**，区分"绝对 out-of-template 性能"与"阶段格式优势的跨模板泛化"。
> - **E21-R4**：健全性检查改为**判分函数等价检查**（对归档逐样本输出重判分，30/30 逐条一致）；增加近重复人工抽查；联合域外归因限制明示。
> v2→v3 修订（响应 S5 第三轮复审）：
> - **E21-R5**：数值零重合改为**配置级禁止**——只禁完整目标坐标组、指令-目标配对、特定任务实体配置的复制；机号、模式枚举、必要常量豁免并登记复用清单；保持骨架零重叠 + 近重复人工审计为核心条件。
> - **E21-R6**：族为依赖单元——主展示 = 每族 C/B′ 配对增益 + 族层汇总；族聚簇 bootstrap 降为探索性区间（小簇数）；exact McNemar 降为忽略族内相关的敏感性分析；3 seeds 逐一报告、不合并自由度；in-domain 与 held-out 分别评估不确定性、不作逐案例配对差。
> - **次要**：族×层整数覆盖矩阵生成前冻结；"新动词不见于训练语料"作为 deliberate OOD 条件明示；B′ parity 剔除口径与 E20 一致（≤10% 上限 + 剔除清单）。

## Claim

- claim_id：**A**（泛化边界）
- 可证伪预测：若相位条件化收益依赖训练模板记忆，则在新句式族上 drop（见 §判定）超过预注册上限（30pp），或 C-style 相对 B′ 的优势在新族上不复现。
- 主指标（预注册，分层）：
  - **Phase 层**：held-out Phase 主判据匹配率（PHASE_TOL + RECONFIGURE 队形）vs in-domain phase_200 同口径；drop_phase = in_domain_phase − held_out_phase；
  - **Basic 层**：held-out Basic exact match（mode/formation/ids/target 全等，与 basic_240 同判据）vs in-domain basic_240；drop_basic 同构；
  - **优势泛化层**：新 Phase 案例上 C-style vs B′ 的配对差。
- 次指标：per-family 匹配率、schema 有效率、字段级分解（mode/ids/target/formation）、验证器 candidate 接受率。

## 独立性定义（先于任何生成固化）

- **模板族定义**：`user` 文本经归一化（数字串→`⟨n⟩`、坐标三元组→`⟨c⟩`、机号→`⟨id⟩`、大小写/空白归一）后的骨架串；骨架串即族 ID；替换坐标/机数**不构成**新族。
- **隔离断言**（生成脚本 selftest，全过才产出数据集）：
  1. held-out 骨架集 ∩ 训练 330 条骨架集（`instruction`+`input` 双字段）= ∅；
  2. 新动词/名词词形不在训练语料整词出现（大小写不敏感，附匹配清单）；
  3. **配置级数值禁止（E21-R5）**：禁完整目标坐标组、指令-目标配对、特定任务实体配置在训练集中复现；机号、模式枚举与必要常量**豁免**——登记允许复用清单与全部新案例来源（随机换数字不构成语言泛化证据）；
  4. 相位标签仅用训练词表 5 标签（ASSEMBLE/HOLD/RECON/RECONFIGURE/OBSTACLE_AVOID）——未见标签行为归 E20/E23；
  5. **近重复人工抽查**（R4）：骨架归一化只识别字面模板——每族抽 2 条与训练集最近邻条目并排人工核对（双人），发现同义替写的近重复 → 该族重写并记录。
- **防迭代纪律**：一次性生成 `e21_v1`；发现 bug → 修复出 `e21_v2` 并**废弃 v1 全部评测**；禁止按 held-out 表现修改数据、提示或训练策略。

## 设计

### 条件与规模（R2/R3 修订）

- 8–10 个新族；每族 Phase 案例 6–8 个、Basic 案例 6–8 个（合计 Phase 60 + Basic 60）；**族×层整数覆盖矩阵在生成前冻结**（族名 × Phase 数 × Basic 数逐格登记，含机数/队形/相位分布）。
- **Phase 案例双条件渲染**：每个 held-out Phase 案例同时生成 C-style（相位标签格式，同训练格式）与 B′（等长非相位状态行，token parity 规则同 E20：全 prompt |Δtokens|≤2、确定性修复、预注册别名表；剔除率上限 10% 与剔除清单口径同 E20）。
- 生成矩阵：60 Phase × {C-style, B′} + 60 Basic = **180 条/seed × 3 seeds = 540 条**。
- 覆盖矩阵（生成前登记）：机数 {2,3,5,6}（4 为训练主导值，作对照保留少量）、队形 line/diamond/wedge、相位 5 标签均衡、坐标全新。
- 模型：服务器 3 训练 seed × Q8_0（E2 归档 GGUF）；Q6_K 第二轮可选项，开工前一次决定。

### 统计与判定（E21-R6 修订）

- **drop 公式**：drop = in_domain − held_out（逐层）。
- **分档（报告分层，非显著性证据）**：
  - **drop < 0**：held-out 不低于 in-domain——只说明该层未退化，**不能**推出"所有新模板泛化良好"；
  - **0 ≤ drop < 10pp**：正面写入 §5.1（附 CI）；
  - **10 ≤ drop ≤ 30pp**：如实报告 + Limitations 强化；
  - **drop > 30pp**：claim A 加"收益限于训练模板族"边界（并入 ADR-0006）。
- **族为依赖单元（主展示）**：每族 C-style/B′ 配对增益 + 族层汇总；族聚簇 bootstrap（有放回抽族）**仅作小簇数下的探索性区间**；exact McNemar **降为敏感性分析**（忽略族内相关时使用，不作主推断）；3 seeds **逐一报告**，不合并自由度（decision_rules §3）。
- **in-domain 与 held-out 是不同案例集**：两层分别评估不确定性（各层 Wilson CI），**不作逐案例配对差**。
- **优势泛化层**：新族上 C-style vs B′ 以族级增益为主展示；若优势不复现而绝对性能尚可，claim 措辞限定为 **"phase-tag 条件下的 out-of-template 性能"**，不写"收益泛化"。
- **deliberate OOD 明示**：新动词/名词刻意不见于训练语料——其效应是 OOD 词汇效应与模板句式效应的联合，论文不得把 OOD 词汇效果表述为纯模板句式效果。

### 健全性检查（R4 修订：判分函数等价）

- 取 30 条**有归档逐样本输出**的 in-domain 条目，用当前 harness 对**归档输出文本**重新判分：要求 **30/30 逐条一致**（判分是确定性的）；
- 附配置一致性清单（ctx/cap/temp/模板拼装/量化文件哈希）逐项核对；
- 不再要求"重跑生成后分差 ≤2pp"（抽样误差不可对齐）；如额外做了重生成对齐，数值差异只作诊断记录，不作为失败判据。

## 数据与复现

- 生成脚本：`src/evaluation/gen_e21_holdout.py`（复用 gen_testset 的 INSTRUCTION / PHASE_TOL / 相位目标映射；自带 5 项断言 + 覆盖矩阵打印 + B′ parity selftest）；生成 seed 固化登记。
- 模型/环境：同 E2 归档（RTX 4090、PyTorch 2.5.1 + CUDA 12.1、llama.cpp、llama-cpp-python 0.3.36；ctx 512 / cap 70 / temp 0.1；推理 seed 固定记录）。
- 结果路径：`evaluation/results_e21/`（逐样本输出 + per-family × per-stratum 汇总）。
- 产出文件：族 registry `evaluation/e21_family_registry.md`、数据集 `evaluation/testsets/holdout_e21_v1.jsonl`、近重复抽查记录、MANIFEST（archivist）。
- 工时：1.5–2 天（族设计与生成 0.5、评测 0.5、分析 0.5–1）。

## 预期与风险

- 预期方向：drop 为正（训练模板有限是已知事实）；优势泛化层预期减弱但方向保留。
- 混杂因子（R4 明示）：新族同时改变动词/语序/机数/坐标——**联合域外测试**，本实验不拆分单因素；如需单因素归因另立协议。
- 风险：近重复漏检 → 双人抽查缓解；B′ parity 在新族上构造失败 → 确定性修复规则同 E20。

## Gate

- [x] 主指标预注册（分层 drop + 优势泛化层）
- [x] 样本量说明（n=60/层时 Wilson CI 约 ±11–12pp @p≈0.5；族级聚类另计；n=60 配对 McNemar 功效有限已声明）
- [x] 负对照（判分函数等价 30/30 + 配置清单）
- [x] 人工确认（S5）——2026-11-19 第四轮复审：科学设计通过。族注册/近重复双人核查/配置隔离 selftest 先于生成；冻结后不得按结果修改数据；drop 正负号按协议口径
