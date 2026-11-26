# 实验协议：E20 受控消融（C-replay / B′ 等长非相位 / D′ 同义扰动 / E′ 反事实相位探针）

> 日期：2026-11-19｜版本：**v3（revised，待 S5 复审）**
> 依赖：无新训练；复用归档 v5 Q6_K、Q8_0 GGUF 构建
> 落点：claim A 首要 gating 实验；论文表 4 + 图 3、§5.1/§6.1；`docs/01` 新增 E20 行
> v1→v2 修订（响应 S5 首轮审查）：
> - **E20-R1**：E′ 重定义为 counterfactual phase-sensitivity probe（三结果记数），废除"E′ 不降 → 判泄漏/作废"逻辑；泄漏改由 4 项技术检查承担。
> - **E20-R2**：新增 **C-replay**（同环境/同模型哈希/同 prompt/同固定推理 seed 重放归档 C，80×2 条）作为成对主比较基准；归档 C 只作历史参照。
> - **E20-R3**：tokenizer parity 硬约束（全 prompt、生成前冻结 |Δtokens|≤2、确定性修复规则）；RECON/RECONFIGURE 全字段边界匹配。
> - **E20-R4**：B′ 标签语义再定性（in-vocabulary phase-format advantage 口径）；预注册 Δ_min=10pp 与"显著正优势/无足够优势证据/证据不确定"三分支；C-np 改为从各案例原标签剥离 payload。
> v2→v3 修订（响应 S5 第三轮复审）：
> - **E20-R5**：gold 断言改 provenance 口径——只禁止注入 expected 的**独立答案容器**（评分标注/参考输出 JSON/gold_only 字段/隐藏真值）；合法 operator 指令与 phase payload 出现目标/机号/队形是研究对象本身，不禁止值相等；新增 provenance 对照表；评分独立性改用 gold-only 字段随机打乱检查。
> - **E20-R6**：E′ 退出推断性比较——confirmatory 限定为 C-replay vs B′（第一）与 C-replay vs D′（第二，Holm 双检验族）；E′ 只报描述性比例与逐案例转移，不以"准确率变差"作有效性检验。
> - **E20-R7**：主构建预选 **Q8_0**（Q6_K 为重复验证）；互斥三分支按主比较 Δ 的 95% CI 相对 Δ_min=10pp 划定（下界≥10 / 上界<10 / 其余），消除 v2 分支重叠与"CI 含 0=等效"误读。
> - **执行检查**：C-np 冻结**停用**（2026-11-19 一次决定）；token-parity 剔除率上限 10%（超限重设计别名表，计一次 iteration），剔除清单附分相位分布。

## Claim

- claim_id：**A**（falsifier 的直接检验）
- 可证伪预测（v2）：在与 C 的 payload/槽位顺序完全一致、且全 prompt token 差 ≤2（冻结口径）的非相位短状态（B′）上，C-replay 相对 B′ 的主判据匹配率优势达到预注册最小有意义效应（Δ_min = 10pp）。若未达分支 1，claim A 按 §判定分支处理。
- 主指标（预注册）：主判据匹配率——target 相位容差（PHASE_TOL）+ RECONFIGURE 队形；逐条沿用 causal_240 的 `expected`/`subject`/`judge` 字段，判分管线零改动。
- 次指标：复合判据、schema 有效率、验证器 candidate 接受率、（E′ 专属）match_original_gold / match_injected_payload / rejected_by_validator 三记数。

## 现有数据事实（协议依据）

- 干预集 `evaluation/testsets/causal_240.jsonl`：80 态势（5 相位 × 16）× 3 条件；相位标签在 `system` 字段，格式 `Phase: ASSEMBLE@(9,4). Parse the user natural language command into a structured JSON for UAV DMPC.`；G4 的 `user` 为中性指令。
- payload 三态等价（gen_causal.py）：ASSEMBLE `rendezvous at (x,y)` / `rendezvous=(x,y)` / `ASSEMBLE@(x,y)`；HOLD 含 z；OBSTACLE_AVOID `@left@n`；RECONFIGURE payload = 队形名。
- **G3（KV 对照）是填充词冗余设计**（`spacing=8m` 重复），非干净等长对照；本实验不以 G3 为基准，论文中 C vs B′ 与归档 C vs G3 分开解读。
- 训练词表（v5，330 条，标签在 `instruction` 字段）：ASSEMBLE / HOLD / RECON / RECONFIGURE / OBSTACLE_AVOID；robust_160 含词表外标签 PATROL(5)/ATTACK(2)/ESCORT(2)。
- **归档格式实验未固定推理采样 seed**（稿件 §4.2 已声明）——这是 R2 要求 C-replay 的原因。

## 设计

### 条件表（80 案例复用）

| 条件 | `system` 构造 | `user` | 用途 | 状态 |
|---|---|---|---|---|
| A prose | 中性 INSTRUCTION | G2 散文 | 历史参照，**不进新配对检验** | 归档 |
| **C-replay** | 与归档 C **逐字节相同**（直接读冻结 causal_240 的 system/user） | 同归档 | 成对主比较基准（R2） | **新生成** |
| **B′ parity-state** | `<中性状态行> <payload>. Parse…`：`Rendezvous: (9,4).` / `Hold point: (9,4,8).` / `Recon zone: (3,3).` / `Lateral: left 15.` / `Formation: diamond.` | 同 C | 主对照 | **新生成** |
| **D′ synonym-tag** | `Phase: <SYN>@<payload>. Parse…`，SYN 为训练未见同义大写词（候选：ASSEMBLE→CONVENE、HOLD→MAINTAIN、RECON→SCOUT、RECONFIGURE→REFORM、OBSTACLE_AVOID→DEVIATE；脚本对训练语料**全字段边界**整词断言，命中即换预注册备选并登记） | 同 C | 词汇记忆检验 | **新生成** |
| **E′ counterfactual probe** | 同 C 但 payload 替换为该相位合法域内、≠原值（坐标错距 ≥3 格；RECONFIGURE 队形 ≠ 原队形） | 同 C | 相位字段敏感度探针（R1 重定义） | **新生成** |
| C-np | 各案例**原标签剥离 payload**（`Phase: ASSEMBLE.` / `Phase: HOLD.` / `Phase: RECONFIGURE.`…），非统一写法 | 同 C | 泄漏/记忆探针——**已冻结停用**（2026-11-19 一次决定；评分独立性由技术检查 3 承担） | 不生成 |

### E′ 反事实探针：定义与解释边界（R1）

- 逐条记录三结果：**match_original_gold** / **match_injected_payload** / **rejected_by_validator**。
- **解释边界**：多数案例的 `user` 是中性指令（如 *UAV 1 and 2, tighten up.*），原 gold 的目标只来自原相位标签；payload 被替换后原目标不可推导。因此**跟随注入 payload ≠ 语义错误，不跟随 ≠ 评测器泄漏**。E′ 测量的是模型对相位字段的敏感度，**不支持任何安全性结论**。
- 安全性主张的前提（本语料不满足，明示）：存在独立权威任务状态与用户约束之间的冲突优先级定义。错误/未知相位的安全行为结论只能来自 robust_160 中有归档参考行为的条目与 E23 的验证器层分析。
- E′ 行在 E23 中**不进入正确性四格**（无权威 gold），单列为 sensitivity 行。

### 泄漏与独立性技术检查（强制；E20-R5 修订口径）

1. **禁止注入独立答案容器**：生成脚本断言 prompt（system+user）不含 `expected` 的**独立答案容器**——评分标注、参考输出 JSON、gold_only 字段、任何未获输入许可的隐藏真值。**合法 operator 指令与 phase payload 中出现目标坐标、机号、队形是研究对象本身，不禁止值相等**（C 组的 `ASSEMBLE@(9,4)` 正是模型应读取的信息，与 expected 值重合是设计使然）；
2. **provenance 对照表**：逐字段登记 expected 各分量的输入来源（坐标 ← phase payload；机号 ← user；mode/formation ← user + phase 映射），随数据集归档；
3. **评分独立性**：gold_only 字段（不可见真值副本）随机打乱后重判分，主指标结果必须不变（判分只读 expected 关联行，不读 prompt 文本）；
4. **判分隔离与盲评**：judge 仅从冻结数据集读 expected；条件标签在打分完成后 join；汇总先产出不含条件名的表，人工核对后再 join；
5. **ID 独立性**：判分按数据集行序，样本 ID 与判分逻辑无关联路径。

### Tokenizer parity（R3，生成前冻结）

- **口径**：对送入模型的**最终完整 prompt 字符串**（含 chat 模板拼装结果）做 llama.cpp tokenize，逐条记录 token 数；
- **约束**：逐条 |tokens(B′) − tokens(C-replay)| ≤ 2（同构建同模板下 C 相同，即约束 B′ 与 C 的差）；
- **违反时的确定性修复**：从预注册别名表调整中性标签拼写（如 `Rendezvous:` ↔ `Rendezvous pt:`），修复后仍超差 → 该条移出主配对并全量公开剔除清单（附分相位分布）；**剔除率上限 10%**——超限说明 parity 方案有系统缺陷，重设计别名表后重新生成（计一次 iteration）；**禁止按模型输出挑选样本**；
- **标签边界**：phase 标签解析用 `@` 分割 + 全词精确等值（防 RECON/RECONFIGURE 前缀陷阱），不依赖正则备选顺序。

### 词表审计（step 0）

产出 label × 语料覆盖矩阵（train 330 / phase_200 / robust_160 / causal_240），备选匹配按长度降序并做全词边界；矩阵入 `evaluation/e20_label_audit.md`；D′ 同义词附"训练集零出现"断言记录。

### 判定分支（E20-R6/R7 修订，预注册）

- **主构建 = Q8_0**（confirmatory）；Q6_K = 重复验证，结果全文报告但不单独触发 claim 变更。
- confirmatory 比较集合：主构建上 C-replay vs B′（第一）与 C-replay vs D′（第二）——exact McNemar + Newcombe 95% CI，Holm 校正，family = {B′, D′}。**E′ 不进入任何推断性比较**（无权威 gold），只报 match_original_gold / match_injected_payload / validator_reject 的描述性比例与逐案例转移。
- **Δ = C-replay − B′ 的配对差**；Δ_min = 10pp（理由：本项目闭环接受率差异与量化配对差在 2–15pp 量级，10pp 高于量化噪声尺度）。互斥三分支（按主构建 Δ 的 95% CI 相对 Δ_min 划定）：
  1. **强优势证据**：CI 下界 ≥ +10pp → claim A 保持 supported，边界注明口径 = **in-vocabulary phase-format advantage**（B′ 标签携带任务语义，本实验不主张"词汇无关的阶段机制"）；
  2. **证据反对 ≥10pp 优势**：CI 上界 < +10pp → claim A 降级 boundary（收益归因收缩为"短输入 + payload 显式性"，§6.1 改写）——**不是等效性证明**（decision_rules §3：不显著不写等价）；
  3. **不确定**：其余情形（CI 跨越 Δ_min）→ claim 状态不变，标注复验需求。
- 不以"CI 含 0"或 p>0.05 单独判定等效或优势；D′ 崩塌只作词汇敏感性叙述，**D′/E′ 结果不用于改动 claim A 的主判据**。
- 功效声明：n=80/对时检出 10pp 的功效有限（discordant 率低时 <50%）；落入分支 2/3 如实措辞，不追加样本（无停止规则的加样被禁止）。
- **无论正负结果全部归档。**

### seed / n / 统计

- 生成矩阵：80 × {C-replay, B′, D′, E′} × 2 构建 = **640 条**（C-np 已冻结停用）。
- 推理：ctx 512 / cap 70 / temp 0.1；**推理 seed 固定并预注册**（新值，登记于 run 记录），逐条落盘 [待核：开工前从 results_v2 配置回读确认环境参数]。
- 统计：confirmatory = 主构建 Q8_0 上 C-replay vs B′ 与 C-replay vs D′（exact McNemar + Newcombe 95% CI，Holm 校正，family={B′, D′}）；Q6_K 全部对照作重复验证报告（不合并自由度、不单独判定）；E′ 描述性汇总；triplet 聚簇 bootstrap 作敏感性。
- **C-replay 与归档 C 的一致性检查**：差异 >10pp（任一构建）→ 先调查（采样条件、环境漂移）并归档结论；未解释前不产出 B′/D′ 的成对结论。

### 停止规则

- 判定分支 1–3 即全部可能结局，不因结果追加构建/训练 seed/新条件（C-np 已停用，不生成）；
- 泄漏技术检查任一失败 → 修复管线后重开（限 1 次 iteration）；
- C-replay 与归档差异无法解释 → 暂停，升级为独立调查项。

## 数据与复现

- 数据版本：causal_240.jsonl 冻结哈希引用 + 新文件 `evaluation/testsets/e20_conditions.jsonl`（生成脚本 `src/evaluation/gen_e20_conditions.py`，自带 parity/泄漏/词表三类 selftest）
- 模型/量化：归档 v5 Q6_K、Q8_0 GGUF，路径与 SHA256 从 `evaluation/results_v2_run1_seednone/` 引用
- 环境：推理配置同归档 [待核：回读确认]；tokenizer 计数用同一 llama.cpp 构建
- 命令：`python src/evaluation/gen_e20_conditions.py --selftest` → 归档评测入口批量推理 → 判分复用 PHASE_TOL judge
- 结果路径：`evaluation/results_e20/`（逐样本 JSONL 含条件名、token 数、推理 seed）
- MANIFEST：SHA256 清单（archivist）

## 预期与风险

- 预期方向：C-replay > B′ 达 Δ_min → 分支 1；**分支 2/3 同样是可发表的机制发现**（收益归因收缩为"短输入 + payload 显式性"）。
- 混杂因子：B′ 标签携带任务语义（R4 已声明）；D′ 崩塌可能是未见 token 分布效应，与 G5（随机标签跟随 21/30, 19/30, 12/30）联合解读。
- 工时：数据构造+审计 0.5 天、生成 0.5–1 天（640 条）、分析 0.5 天。

## Gate

- [x] 主指标预注册（本文件，含 Δ_min 与三分支）
- [x] 样本量/功效说明（含功效限制声明）
- [x] 负对照 → 泄漏技术检查 5 项（强制）；C-np 已停用，不生成
- [x] 人工确认（S5）——2026-11-19 第四轮复审：科学设计通过。启动前冻结 seed、模型哈希、parity 别名表并执行 selftest；confirmatory 主构建 Q8_0，Newcombe 区间与 Holm p 值分别正确标注；S4 仍另行审批
