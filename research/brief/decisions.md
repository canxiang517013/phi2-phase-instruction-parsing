# 决策日志（ADR）

> 每次 claim 状态变更、口径变更、实验停止、换刊、归档删除候选，追加一条。格式：日期 / 状态 / 背景 / 决定 / 证据 / 影响。

## ADR-0001：撤回“Q4 悬崖”作为一般性质

- 日期：2026-10-28
- 状态：accepted
- 背景：旧 `phi2-v5-q4_k_m.gguf`（2026-09-06）Q4 phase 41.5% vs Q8 58.0%，−16.5pp，曾被当作 B 的核心证据。
- 决定：撤回“Q4 悬崖”；B 改为“2.7B 上 Q4−Q8 = −0.17±1.89pp，0/3 显著；旧产物不可复现”。
- 证据：`evaluation/quant_replication_20261028.md`；`evaluation/quant_3seeds_server_20261027.md`；同 adapter 复量化 −6.0pp；服务器 3 seeds 39/39。
- 影响：旧 41.5% 只作负结果/附注；删除“Q4 只做 basic”“Q4 稳定伤 z 约 5pp”表述。

## ADR-0002：撤回 3D 3-seed −18.5% 优势

- 日期：2026-10-24
- 状态：accepted
- 背景：3D 优化版 3 seeds 报 −18.5%，准备作主结果。
- 决定：撤回；10 seeds/方法复跑，3D 只作边界。
- 证据：baseline 2.212 m 处于 120 个三种子子集 98.3 分位；10-seed 编队 −0.247 m、p=0.063；80 项 Holm 0 显著；F10 p_holm=0.210。
- 影响：D 不写主贡献；旧 README 加撤回横幅。

## ADR-0003：P0-4 从 9 集 pilot 升级为 60 集实验 A

- 日期：2026-10-29
- 状态：accepted
- 背景：9 集（2 条手写指令/集）MAPPO 近确定性，3 次重复无独立方差；任务指标反向。
- 决定：20 集×6 指令×3 模型，命令级接受率为主指标，配对 McNemar；影子检查。
- 证据：`evaluation/p04_sim_A_results.md`；`results/p04_sim_A/`。
- 影响：Q5 50.8% vs Q4 53.4%（p=0.678）；Qwen 19.3%（p=3e-9）；9 集只作 pilot。

## ADR-0004：RECONFIGURE 0% 定为契约缺口，不是模型失败

- 日期：2026-10-29
- 状态：accepted
- 背景：三类模型 RECONFIGURE 均 0/19–20。
- 决定：不写“模型不会 RECONFIGURE”；写“安全层 x 轴契约缺常量，phase 串无坐标”。
- 证据：拒绝原因 `unverified-number[x]:±15`；`src/common/safety_layer.py`、`phase_rules.py`；影子检查。
- 影响：修 `PHASE_DERIVED_CONSTANTS` 或 phase 携带坐标后重跑；当前列 Limitations。

## ADR-0005：固化科研 agent 包（本目录）

- 日期：2026-11-16
- 状态：accepted
- 背景：项目进入收口，文献/证据/claim/实验/写作分散在 docs、results、Zotero、knowledge_base。
- 决定：采用“orchestrator + 5 窄 agent + artifact”模式；`research/` 作为唯一工作区；`knowledge_base` 作为展示层。
- 证据：`research/README.md`、`.zcode/agents/*.md`、`scripts/validate_research_artifacts.py`。
- 影响：所有科研任务先读 `research/brief/claims.json`；新结果先入 ledger，再进正文。

## ADR-0007：D5 与执行顺序决策——标题去 edge、CPU 只作对照、Zenodo 非权重路线、E20/E21/E23 先行

- 日期：2026-11-19
- 状态：accepted
- 背景：`docs/AST修改完善方案_20261119.md` 的 D5、数据可用性、执行顺序为待决项；负责人 2026-11-19 给出四项决策与三条审查条件（E20 须控制信息量/显式程度/token 预算；E21 须定义独立样本并防按表现迭代；E23 未知阶段须三层分离，不得把 HOLD 字段等同安全降级）。
- 决定：
  1. **D5**：暂按无 Jetson 设备规划，标题去掉 "edge"（改 quantized compact language model），摘要同步；CPU-only x86 结果只作推理性能对照（*CPU-only x86 host reference*），不得写成机载/端侧部署验证；日后获得边缘设备并完成 E24 路线 a，可经新 ADR 恢复。
  2. **数据可用性**：计划经 Zenodo 公开非权重材料（冻结测试集、逐样本输出、配置哈希、统计脚本、必要日志）；**DOI 在 deposit 实际创建后回填，当前不宣称数据已公开**；权重与敏感材料单独说明访问条件。
  3. **执行顺序**：E20、E21、E23 先行（低计算成本，判定核心方法贡献是否成立），E22b（v7 训练 + 4090）需项目负责人单独授权并满足协议三重门控（G1 授权 / G2 E22a 失败确证 / G3 接口成立）；失败完整记录。
  4. **审查条件落实**：E20/E21/E23 协议按三条条件升级；E20 为 claim A 首要 gating 实验；协议冻结于 `research/experiments/protocol_E20_ablation.md`、`protocol_E21_holdout_families.md`、`protocol_E22_sitl_failure_chain.md`、`protocol_E23_validator_matrix.md`，待 S5 签字。
- 证据：`docs/AST修改完善方案_20261119.md`（2026-11-19 修订版）；四份 protocol 文件。
- 影响：论文标题/摘要按 compact 口径改写；E24 从"端侧基准"降为"CPU 推理对照"；claim A/B/C 状态变更仍待实验结果走 S4 gate（ADR-0006 预留）。**后续实验执行权限以 ADR-0008 及最新 S5 决议为准；本记录中的任何"冻结/决定"字样不构成实验放行或训练授权。**

## ADR-0008：S5 首轮科学设计审查——E20/E21 需修订复审、E22a/E23 有条件放行、E22b 暂不放行

- 日期：2026-11-19
- 状态：accepted
- 背景：负责人对 protocol_E20/E21/E22/E23 v1 做方法学审查。阻断项包括：E′ 负对照逻辑不成立（原 gold 在 payload 替换后不可推导）、E21 drop 阈值符号错误、E22 五类划分不完备且不互斥、E23 白名单来源应为接口合同而非训练词表、E20 归档 C 未固定推理 seed 不能与固定 seed 新条件配对等。
- 决定：
  1. 四份协议全部修订为 **v2**（文件内含逐 R-ID 响应的修订记录），状态 revised，待 S5 复审；
  2. 放行范围：E22a/E23 的**只读**日志盘点与历史混淆矩阵可先行；E20/E21 的正式批量生成、E22b 全部工作、E23 规则代码修改均未放行；
  3. **本次审查不授予训练授权**；E22b 的 G1 仍需负责人单独书面给出；
  4. E22b 成功判据以 `protocol_E22_sitl_failure_chain.md` v2 为唯一冻结源，计划文档同步；
  5. claim 状态一律不变（A/B/C 维持原状态，S4 gate 未触发）。
- 证据：四份 protocol v2 的修订记录节；`docs/AST修改完善方案_20261119.md` 同步修订。
- 影响：后续 D6 定位决策改用 ADR-0009；E21 的 drop 符号与 E23 的 candidate/fallback 分离措辞为论文写作的前置约束。
- 第二轮复审补充（2026-11-19）：E22 v2 文件级复审——E22a 有条件通过（只读盘点继续，正式归因前按终态九分类与 G2 新口径复核），E22b 暂不通过（终态分类不全 / G2 混入非目标错误 / RECON 阈值数学不一致），协议修订为 **v3**；ADR-0007 增补执行权限衔接句。E20/E21/E23 v2 与总方案本轮未送达审查方，保持**待核**状态；此前许可的只读工作继续有效。
- 第三轮复审补充（2026-11-19）：E20/E21/E22/E23 文件级复审——E20 需小修（R5 gold 断言与研究对象矛盾 / R6 E′ 退出推断性比较 / R7 主构建预选与互斥分支），E21 有条件通过（R5 配置级数值禁止 / R6 族单元统计），E22a 只读盘点通过（合成判例验收后正式归因），E22b 暂不通过（R4 预注册 confirmatory 组合 Q5_K_M × v7 首 seed），E23 pass-1 通过（R6 合同白名单统一 / R7 fallback_returned / R8 gold 独立冻结后 pass-2 待复审）；总方案须**覆盖**旧口径而非追加说明。协议相应修订为 E20 v3 / E21 v3 / E22 v3.1 / E23 v3；G1 训练授权仍未授予；claim 状态一律未变。注：ADR-0007 衔接句已落盘，随下一轮材料一并送达。
- 第四轮复审补充（2026-11-19，S5 最终门禁）：**E20 v3 / E21 v3 / E22a v3.1 科学设计通过，E22b v3.1 方法设计通过但执行未授权（G1 未授予），E23 v3 pass-1 通过、pass-2 附三处勘误放行**（勘误已于当日落盘：放行范围句、fallback_returned 证据边界、合同白名单负对照措辞）。执行权限：准许 E20/E21 正式评测（启动前冻结 seed/模型哈希/别名表并过 selftest）、E22a 验收后正式归因、E23 pass-1 及勘误后 pass-2；不授权 E22b 训练/导出/闭环重跑，不授权自行修改 claim 状态或投稿正文（S4/S8 另行门禁）。各协议 Gate 已按签核落账；四轮审查历史记录保持原样不改写。
- **E21-PD-01 登记（2026-11-20，数字更正 + 阶段裁决）**：60 条 B-prime 全量预检——原始超差 24/60（F07/F08 RECONFIGURE + F09/F10 OBSTACLE 各 12，按族恒定 |Δ|=4–5 与 10，8 措辞变体零命中；初报"30/60"与"F09/F10 12 条"分别为转写错误与截断误读，均以 24/60 为准），排除率 40% 超 10% 上限。**阶段裁决（S4 预审 2026-11-20）**：四层族结构原则通过；PD-01 受限探索性处理原则通过——60 条全部参与 C-style 绝对泛化分析、60 basic 保留、36 对（F01–F06，parity-valid）在获批前仅作受限探索性比较、不享有确认性地位、不得据此得出五相位词汇优势/等效结论；24/60 不得追溯改写协议上限。**待决**：PD-01 正式批准仍需近重复双人门通过 + 预审包文件级核验。同构建 in-domain 基线（PD-02 附加要求）已执行：phase 93.0/85.0/65.5%、basic 240/240 ×3（旧 E2 186/175/136 历史参照分列；判定翻转 2 条 P-026/P-029 如实登记）。
- **E21-PD-02 登记（2026-11-20）**：E2 服务器 3×Q8_0 GGUF 已于 11-19 因磁盘 99% 被清理（GGUF_CLEANUP_20261119.md；v1/v2 逐字节相同，merged safetensors 与工具链保留）。E21 使用**从保留 merged 权重再生成的 3×Q8_0**（保留的 llama-quantize 同构建；新 SHA256 已冻结于 run_config；无法与已删原档做字节比对，如实登记）。regen 脚本与日志：e21_run_20261120/regen_q8_e21.sh、regen.log。
- **E21-PD-03 登记（2026-11-20，v1→v2 预正式数据修复，S4 复核方 remedy 授权）**：v1 覆盖审计发现实际机数仅 2/3/4（违反预注册 {2,3,5,6}）且 F04 "Pairs" 存在机号歧义、F10 "steer" 存在命名替换嫌疑——发生在任何正式评测消费之前（v1 仅 9 条机制冒烟，已归档不销毁）。修复：机数轮换 {2,3,5,6}+4 机对照≤1/族（RECONFIGURE 契约 4 机豁免登记）；F04 组名词改 Cohort of UAV（显式消歧）；F10 动词 steer→veer；RECONFIGURE 队形含预注册 diamond OOD 子集（4 例披露）。v1 数据集与冒烟产物归档（results_v1_archived/、e21_conditions_v1.jsonl 保留）；e21_v2 一次性重生成（gen seed 同 20261120）；近重复审查表 v1.2 重出（34 组含 10 Basic），**v1 的 S4 预审裁决不迁移、需在 v2 上重新双人工审查**。coverage 交叉表：e21_coverage_matrix.md。**v2 全量 parity 预检完成**：24/60 排除（F07–F10 各 6，按族恒定 |Δ|=4–5 与 10，变体零命中——与 v1 同构），parity-valid B′ 配对 36 对；表：preaudit/pd01_parity_table_v2.md。**同构建 in-domain 基线完成**：phase 93.0/85.0/65.5%、basic 100%×3（indomain_baseline/，drop 基线臂）。
- **E21 v2.1 契约修正（2026-11-20，响应 S4 文件级复核 G-A/G-C/G-D）**：① G-A——RECONFIGURE gold uav_ids 从随机 4 机子集修正为**契约集体 [1,2,3,4]**（phase_200 先例：21 例集体约定；v2 的 [3,4,5,6] 等子集不可从话语推导，属不可评分设计缺陷）；修复后抽查（F07-P01，seed 20261120）输出与 gold 完全一致、primary_ok=True。② G-C——basic gold formation 从 None 修正为 **"free"**（basic_240 240 条全约定 free；None 会使 exact 判据全军覆没）。③ G-D——diamond 经合同枚举核验为**合同外队形**（basic_240 枚举 free/line/triangle/grid/wedge/circle、RECONF 训练枚举 column/circle/grid/wedge/line 均无 diamond），从 OOD 子集移除，改用合同内枚举轮换；reconfigure 契约常量 [15,15,8] 的合同依据（gen_testset.phase_target 冻结实现）已登记。④ 审查表定名 v1.2.1（30 组 = 每族 2 Phase + 1 Basic；表头"34 组"为虚记已修正）；registry hierarchy note 改 paired exploratory（R6）。登记 E21-PD-04（v2→v2.1 gold 契约修正，均在正式评测前）。
- **E20 D′ 补注（2026-11-20）**：SCOUT 在训练语料中以小写动词形式出现 9 次（"scout ahead" 等，RECON 语义关联），D′ 词形关联污染对 RECON 族不可排除；EV-A-06 解读需带此注记（ASSEMBLE/HOLD/RECONFIGURE/OBSTACLE 四族同义词为干净未见词形）。
- 第二阶段执行与 S4-CLAIM-A 暂缓（2026-11-20）：E20 正式 640 条在服务器完成（迁移原因：本地笔记本关机；本地 119 条部分产物隔离废弃，run_config 记录运行时切换；双端模型 SHA256 一致）。**E20-PD-01 登记**：persistent tokenizer-parity exclusion——B-prime 排除 32/80（OBSTACLE 16 + RECONFIGURE 16，迭代 1 别名表 + 迭代 2 八变体均未达 |Δ|≤2，结构性分词差），confirmatory 仅覆盖 ASSEMBLE/HOLD/RECON（48 对），档案 evaluation/results_e20/e20_parity_dossier.md。**统计口径修正**：初报 Δ=−19.6pp 为分母错配（C 全 80 对 B′ 48 子集），修正后配对子集口径 Δ=(2−7)/48=−10.42pp（步长 2.083×5），McNemar p=0.1797；三区间方法上界均 < +10pp，branch 2 稳健成立——配对协方差 Newcombe (−22.2,+1.6，主口径，φ=0.5608)、边际 square-and-add (−27.5,+7.5，保守敏感性)、配对自助法百分位 (−22.9,+2.1，100k/seed 20261120)。S4 复核方独立区间 (−22.82,+2.23) 与自助法在蒙特卡洛误差内一致。

## ADR-0006：Claim A 降级为 boundary——E20 受控消融结果

- 日期：2026-11-20
- 状态：accepted（S4-CLAIM-A 签核）
- 决策对象：Claim A（supported → boundary）
- 证据来源：E20 controlled ablation，Q8_0 confirmatory comparison（n=48 parity-valid 配对）
- 依据协议：protocol_E20_ablation.md v3

1. 背景：E20 检验 phase-specific compact representation 相对 token-matched neutral state representation
   是否有独立优势。固定模型构建、推理 seed（20261120）与 C-replay 基线；OBSTACLE_AVOID 与
   RECONFIGURE 两族存在结构性 tokenizer parity 差异，经一次预注册别名表重设计后仍不满足
   逐条 token 差约束，按 PD-01 档案披露并排除出主配对。主比较仅覆盖 ASSEMBLE、HOLD、RECON。
2. 正式统计结果：列联表 a=30 / b=2 / c=7 / d=9（n=48）；边际 C 32/48=66.67%、B′ 37/48=77.08%；
   Δ(C−B′)=(2−7)/48=−10.42pp；Newcombe (1998) Method 10（连续性修正
   φ_cc = max(ad−bc−n/2,0)/sqrt((a+b)(c+d)(a+c)(b+d)) = 0.508225；raw φ=0.560800）
   95% CI = [−22.82, +2.23]pp；exact McNemar p=0.179688；Holm p=0.359375。
   敏感性：Method 8（未修正 φ）(−22.23,+1.56)、paired bootstrap percentile (−22.92,+2.08)、
   独立样本 square-and-add (−27.5,+7.5)——不替代主分析。
3. 预注册判定：Δ_min=+10pp；CI 上界 +2.23 < +10pp → branch 2 成立
   （Evidence against a ≥10 percentage-point advantage of phase-specific tags over
   token-matched neutral task-state prompts）。不构成等效性证明。
4. Claim A 状态变更：supported → boundary。新定位：紧凑、显式的任务状态表示在固定种子重放中
   取得可观察的目标匹配表现（57.5%），但受控实验未能证明相位词表相对 token-matched 中性状态
   存在 ≥10pp 的独立优势；论文不再将相位词汇独立增益作为已证实机制；工程价值保留；
   相对长上下文的因果优势不得仅由本次非确认性历史参照推断。
5. 适用范围与限制：①主结论仅覆盖 ASSEMBLE/HOLD/RECON 三 parity-valid 族；②OBSTACLE/RECONFIGURE
   32/80 排除（E20-PD-01）；③C-replay 全量 57.5% 为描述性，不得与 37/48 跨分母比较；
   ④Q6_K 仅重复验证；⑤D′ 不构成等效性证明；⑥E′ 仅为反事实探针，不用于 claim C 安全论证；
   ⑦claim C 安全证据以 E23 独立冻结参考真值的验证器矩阵为准。
6. 后续管理动作：claims.json（已更新）、stats/输出/PD-01 档案保留、ledger 已登记
   （EV-A-05/06/07、EV-C-05/06）、docs/01 已记录 E20 及适用边界、论文 S8 修订
   （摘要/机制段/§5.1 六计数与配对 CI/Limitations）、标题去留 S8 复评；
   Claim B/C 状态不因本 ADR 自动变化。本决议不授权 E22b 训练、模型导出或 SITL 闭环重跑。

## 标题定稿补充（2026-11-20，挂接 ADR-0007）

- 作者确认采用新标题 **Mission-state representation and command validation for quantized
  language-model UAV interfaces in multi-UAV simulation**——不再含 Phase-conditioned 与 edge，
  与 claim A boundary（ADR-0006）口径一致；E21/E23 后续结果不触发标题回退。
- v1 DOCX 保留不动；新标题生效于 S8 合并后的 v2 稿（`research/manuscript/sections/01_title_abstract.md`）。
- 注：本文件经多轮追加后 ADR-0006 段落与部分执行 bullet 存在顺序粘连，内容完整；
  排版整理移交 archivist，不改变任何决策事实。

## E21-DEV-01 执行偏离登记（2026-11-21）

- **偏离内容**：E21 正式 540 条评测（2026-11-20 服务器运行）启动前，v1.2.1 近重复审查表
  （30 组）的双人签注门未关闭。经 2026-11-21 文件审计核实：`evaluation/e21_neardup_audit.md`
  第 248–249 行签注行为空白模板（无姓名、无日期），该文件从未提交 git，不存在任何
  事后可追溯的签注时间戳。
- **运行授权实际来源**：作者本人 2026-11-20 的 E21-RUN-GO 指令（会话记录），为单一授权源；
  双签门在当时被误判为"待审查方侧流程"，未阻断运行。此判断属执行方失误，如实登记。
- **处置**：①本偏离于 2026-11-21 登记在案，不追溯日期；②双签仍为通过近重复门的必要条件，
  待两位真实审查人完成逐组签注（AI 辅助复核与审查方意见均不替代签名）；③请求 S4 对 E21
  正式结果进行独立的事后有效性审查；④审查方正式签发的 S4-E21-RESULT 裁决前，E21 结果
  不写入论文正文。
- **关联**：E21-PD-04（v2→v2.1 gold 契约修正登记，2026-11-20，均在正式评测前）为本方
  偏离申报；审查方的 PD-04 正式批准文件尚未签发，同样不追溯日期。

## E21-DEV-02 执行偏离登记（2026-11-21，结果查看后披露）

- **偏离内容**：v2.1 冻结 conditions 的 RECONFIGURE 相位层存在两组完全相同输入
  （system+user+Gold 全等）：F07 组 E21-F07-P01＝E21-F07-P06、F08 组
  E21-F08-P01＝E21-F08-P06（话语分别为 "Brigade, reshape into line formation." /
  "Fleet, reorganize as line array."，Gold 均为 [1,2,3,4]/line/[15,15,8]）；B′ 相应
  两组同样重复；basic 60 行无重复。每 seed 60 条 C-style 仅 58 条唯一输入，
  偏离「每族 6 个独立案例」设计。审查方于 2026-11-21 第二轮原件审计独立发现，
  本方随后对账确认（V1 唯一性检查只覆盖 (seed,id)，未覆盖输入唯一性，属检查设计缺口）。
- **根因**：v2.0→v2.1 移除合同外队形 diamond 时，RECONFIGURE_FORMS 回填为
  [line, wedge, grid, column, circle, line]——line 出现两次；RECONFIGURE ids/target
  为契约常量，队形相同即整条输入全等。
- **处置**：①结果已查看后登记，不追溯日期；②保留原始 540 行，不替换/删除冻结数据；
  ③stats_e21_summary.md §6c 追加去重敏感性（每组保首条：47/58、47/58、25/58，
  合并 119/174=68.39%；去重联合 99/174）与组合稳健性（预览全排除 F07-P01+P06：
  119/174；再消除 F08 重复：117/171=68.42%）；④F07-P01 预览的「输入内容完全排除」
  必须包含 F07-P06，§5 已加相互作用说明；⑤方向与类别失效结论在全部口径下不变，
  但原始每族 6 案例位不声称 6 个独立实验任务（F07/F08 各 5 个唯一）。
- **关联登记**：registry 勘误以 v1.1 + 独立勘误补遗归档（diamond_ood_subset 旧值作废、
  53 骨架为 v1 旧文案、formations_reconfigure line 重复）；cmd_subject 集体词表
  （All units/Everyone/Squad/Team）不含 Brigade/Fleet——RECONFIGURE gold [1,2,3,4]
  依据为冻结核约常量（PD-04 G-A）而非词表匹配，词义合同可追溯性待审查方语义裁决。

## E21-DEV-01 补充与表述修正；E5 登记（2026-11-21，v2 回件包复核后）

- **DEV-01 补充陈述**：作者声明线下真人双签已完成、未电子化留存。按 S4 复核意见，
  `audit_e21_signoff_timeline.md` v1 中「双签从未发生」表述**撤回**，改为证据中性
  表述：「截至归档电子包无可核验双签证据；据作者补充陈述，真人双签已在线下完成，
  实际时间与逐组记录待核验」（修订版 `audit_e21_signoff_timeline_v2.md`，原文件与
  哈希保留）。DEV-01 偏离本身不变：运行前无可审核签注记录文件的事实不变，不追认
  运行前签署。补证走三路径之一/组合：原件数字化 / retrospective attestation（真实
  当前日期）/ 如实归档交独立负责人裁定。
- **E5 登记（registry 案例独立性）**：`hierarchy.case`「120 个独立任务案例」改为
  「120 设计槽位；118 唯一任务（58 Phase + 60 Basic）；每 seed 180 渲染行；
  三 seed 540 推理记录」。以 `e21_family_registry_v1_2.json`（supersedes v1.1）+
  `e21_registry_errata_e5_20261121.md` 归档；原文件与哈希链不动。数字经独立复核
  （60 槽位→58 唯一 Phase、60→60 Basic、合计 118）。
- **E4 合同注记**：`e4_collective_vocabulary_contract_note.md` 归档 RECONFIGURE
  集体词的版本化合同来源（契约常量 + phase_200 先例 + cmd_subject 前缀清单）与
  解释范围约束；Brigade/Fleet 词汇层效力待审查方语义裁决。
- **论文证据边界（拟议口径，本方采纳为工作约束）**：Phase primary 123/180（描述性，
  含 ASSEMBLE 3/36）；Basic 37/180；primary+subject 联合 103/180（不称完整命令
  exact-match）；36 对配对仅受限探索性（C−B′ 均 +1/36，不证零效应/等效）；三 seed
  不合并为独立自由度；报告 F07-P01 预览、DEV-01/02、diamond 覆盖偏离与集体词合同
  不确定性；不宣称任务/飞行安全；正式程序性决议前不写入 AST §5.1 与 claim ledger。

## S4 v3 技术验收与门禁状态（2026-11-21，v4 回件包响应）

- **审查方裁决**：S4-STAT-RECALC PASS；S4-E21-TECHNICAL-EVIDENCE PASS（含 E5，
  E4 按合同假设限定）；E5 元数据与计算口径验收 PASS；E4 来源/限制披露 PASS、
  词义合法性待独立语义裁决（最低要求：有权审查人以真实日期说明冻结输入的任务
  上下文、判断依据、是否接触性能；无运行前约定则 F07/F08 只作合同假设依赖的
  事后限定分析）；双签措辞修订 PASS、实证留存待原件或两份真实日期 retrospective
  attestation；S4-E21-RESULT 论文证据放行维持 HOLD。
- **v4 新增（本方响应）**：①README 第 23 行历史表述勘误
  （readme_errata_dualsig_20261121.md；v4 README 对应行改中性表述，v1–v3 包与
  哈希不倒填）；②E4 稳健性子集入档：剔除 F07/F08 后 C-style primary
  **100/144 = 69.44%**（事后子集，不替换 123/180 主结果；36 对配对全部在
  F01–F06，不受 E4 影响）——stats §6c + verify 自动检查（v4 包内实跑 ALL PASS）。
- **冻结数据状态**：540 条不重跑、不替换；conditions/results 哈希与登记一致
  （055fcfa2… / e006ca58…）。
- **待程序性关闭（非技术）**：E4 语义裁决、双签实证留存、DEV-01 有权事后裁定、
  PD-04 有权批准文件。任何情况下论文必须报告全部限定口径；Claim A 不升格；无
  飞行安全主张。

## PD-04 正式批准与 DEV-01 事后准许（登记日期 2026-11-21）

- **E21-PD-04 正式批准**：接受 diamond 合同外覆盖偏离、v2→v2.1 第二次修复及
  F07-P01 提前预览的披露与处置（审查方裁决，2026-11-21）。
- **E21-DEV-01 事后准许**：允许保留已完成的 540 条评测作为**受限研究证据**，
  不要求因此重新运行。
- **效力边界（如实保留）**：DEV-01 事后准许**不等于追认运行前程序已完备**；正式
  档案继续保留当时授权记录不足、线下双签尚未电子化留存的事实，不倒填签署日期。
  若后续正式批准文件采用其他真实签署日期，以文件为准。
- **更新后 S4 门禁**：S4-STAT-RECALC PASS；S4-E21-TECHNICAL-EVIDENCE PASS；
  DEV-02 技术处置 PASS；Registry E1–E5 PASS；PD-04 正式审批批准；DEV-01 事后
  有效性裁决准许；**剩余两项**——E4 Brigade/Fleet 集体词义待独立语义裁决、
  两位真人线下审查记录待补充可追溯材料（归档或事后事实确认）。
- **论文证据边界不变**：Phase primary 123/180（68.3%）；primary+subject 103/180
  （57.2%）；Basic 37/180（20.6%）；ASSEMBLE 3/36（8.3%）；36 对 C/B′ 仅受限
  探索性；DEV-02 去重 119/174（68.39%）；E4 剔除 F07/F08 稳健性 100/144
  （69.44%）；Claim A 保持 boundary；无飞行安全主张。
- **关闭后动作**：两项完成后签发 S4-E21-RESULT-PASS → 更新 docs/01 §11、
  ledger EV-A-08+、按受限证据口径推进 AST §5.1（本执行方在 gate 签发前不写入）。

## E4 裁决通过与双签留档文书备齐（2026-11-21，按作者指示转录）

- **E4 裁决通过（作者确认）**：Brigade/Fleet 在冻结任务上下文中指代当前活动四机
  全集 [1,2,3,4]，接受为**合同约定的集体别名**；F07/F08 Gold 在该解释范围内有效。
  强制附注：此为**任务上下文语义约定**，非 `cmd_subject` 词表显式支持的行为。
  数字化转录版 `evaluation/e4_semantic_adjudication_record_signed.md`（裁决人：
  作者；裁决日期 2026-11-21；**如实声明在接触模型性能结果后作出**，效力限于合同
  解释层语义确认，不改变冻结数据/判分/统计）；线下签字原件由作者留存。
- **双签留档（路径 2 文书备齐）**：`evaluation/attestation_reviewer1_20261121.md`
  与 `attestation_reviewer2_20261121.md` 两份 retrospective attestation 文本已按
  真实当前日期（2026-11-21）编制；**未代签**——事实栏（实际审查日期、逐组结论、
  独立性、是否在查看结果前完成）由两位审查人本人核对/修正并签名生效，不确定项
  按规则标「不确定」。
- **登记性质**：本节记录的是作者确认与文书备齐状态；E4 关闭以本转录 + 作者线下
  签字原件为准，双签关闭以两份 attestation 经审查人本人签署回传为准。两者齐备并
  随 v5 包归档后，提请审查方签发 S4-E21-RESULT-PASS。

## 签署完成登记（2026-11-21，作者确认）

- 作者确认「已完成签署」：①E4 语义裁决记录纸质原件已由作者（有权裁决人）签署
  留存；②两份 retrospective attestation 已由审查人 1、审查人 2 分别以真实当前
  日期 2026-11-21 签署（签署件由作者留存，身份项目内部可核对、脱敏登记）。
- 数字化留档版本哈希（SHA256-16）：E4 `d12c274cfc1593a8`、审查人 1
  `d241359148a0e4df`、审查人 2 `452a311b9fb3ec62`；签署回执
  `evaluation/signing_confirmation_20261121.md` 随 v6 包归档。纸质原件与数字化
  版如有出入以原件为准。
- **门禁状态**：E4 词义裁决、双签留档两项在档案层面关闭；S4 门禁八项全部处置
  完毕。提请审查方核验 v6 包并签发 S4-E21-RESULT-PASS（程序性职权在审查方）。
  签发后即按既定限定口径执行 docs/01 §11、ledger EV-A-08+、S8 §5.1；
  DEV-01「运行前无可审核签注记录」的事实登记永久保留，不因签署完成而改写。

## S4-E21-RESULT-PASS 终局裁决（2026-11-21）与放行执行

- **裁决**：S4-E21-RESULT-PASS——通过，限于**已披露偏离的描述性与探索性研究证据**。
  五项技术复核全部 PASS（540 冻结评测与官方判分复现、统计重算与字段级诊断、
  DEV-02 接受、PD-04/DEV-01 按既定批准执行、E4 接受已披露的任务上下文解释并注明
  事后裁决属性；真人双人审查接受项目方确认，不再阻断）。
- **效力边界**：不将事后批准改写为运行前批准；DEV-01/02、F07-P01 预览、E4 语义
  解释的时间线继续如实披露。E21 不再进行重复门禁审查（除非出现新的实质性数据
  完整性问题）。E22b 的 G1 授权仍为独立事项，不受本次放行影响。
- **论文冻结证据表**：Phase primary 123/180（68.3%）；primary+subject 103/180
  （57.2%）；Basic 37/180（20.6%）；ASSEMBLE 3/36（8.3%）；36 对 C/B′ 仅探索性
  （三 seed 均 +1/36，p=1.0）；去重敏感性 119/174（68.39%）；E4 剔除 F07/F08
  稳健性 100/144（69.44%）。跨 seed 汇总均为描述性统计；不得将 primary 解释为
  完整命令正确率；不得将配对结果解释为相位标签独立优势已证实；不主张飞行安全
  验证。
- **放行执行（本节即执行记录）**：①docs/01 §11 登记；②claims.json Claim A
  追加 EV-A-08（E21 held-out 十族证据；状态保持 boundary，last_review 2026-11-21）；
  ③S8 手稿 §5.3（Results held-out 小节）+ Discussion §6.3 + Limitations 追加项。
