#!/usr/bin/env python3
"""Content source for the 2026-11-20 weekly report (2026-11-16 to 2026-11-20).

2026-11-20 compressed edition v4: LibreOffice-verified <= 5 A4 pages,
4 tables, supervisor-required three-part structure. Key numbers preserved.
"""
from __future__ import annotations

BLOCKS = [
    ('title', '硕士研究生周报'),
    ('meta', '姓名：', '舒毓川'),
    ('meta', '报告周期：', '2026年11月16日至2026年11月20日'),
    ('meta', '提交时间：', '2026年11月20日'),

    # ============ 一、上周进展情况与思考 ============
    ('h1', '一、上周进展情况与思考'),
    ('h2', '1.1 科研与工作进展'),
    ('p', '本周主线 SafePlan-UAV（端侧 SLM 多无人机指令安全验证与修复）按 11/13 计划逐日完成：11/16 v0.3 schema 草案（observable/evaluation 上下文分离 + hidden checks）；11/17 数据集 1200 条（946/254，exact 四类泄漏 0，template 6 个跨 split 列为缺口）；11/18 deterministic pipeline 全量运行，unsafe 390→0、safe 1200、recovery 156、false reject 0；11/19 Qwen2.5-0.5B LoRA SFT 服务器训练与 heldout 单次初评，safe-and-correct 76.38%（≥30% gate，GO）；11/20 三方法对照与 go/no-go。'),
    ('p', '11/20 口径修正与结论：SLM 可执行输出改用真实 SafetyLayer 判定（unsafe 28→11），引入停摆口径 stall（47 条）。deterministic 是唯一 unsafe=0 的方法，hard reject unsafe 43.70%；SLM 的 11 条 unsafe 全部来自 52 条违反 final_eval_exclusion 协议的冻结行，干净 202 条上 SLM unsafe=0、stall 13.86%，“不可单独部署”依据改为停摆率。恢复集合重叠仅 24 条，A 方向 GO，路线收敛“SLM 提议 + deterministic 兜底 + semantic post-validator”。第二条主线 AST 论文修复：E20–E23 协议经 S5 四轮审查签核，E20 证明相位标签增益无法与等长结构化摘要区分，claim A 降级 boundary（ADR-0006），E21/E22a/E23 完成开工前审计与只读归因，论文 S8 六章节草稿完成。同时补齐科研资产冻结基线（四个 commit、三套备份、两级 MANIFEST 校验、干净 clone 回归与安全扫描），解决“产物无法用 commit 定位”的缺口；E21 依赖的服务器 3-seed Q8_0 完好但为单点副本。两篇指定文献均已读完入档。'),

    ('h2', '1.2 关键实验或结果'),
    ('table', {
        'caption_cn': '表1 三方法 heldout 对照（254 条 stress set 与干净 202 条，11/20 口径）',
        'caption_en': 'Table 1 Three-method heldout comparison',
        'font_size': 9.0, 'line_pt': 12.0,
        'headers': ['方法', 'safe outcome', 'task recovery', 'unsafe', 'stall', '干净202条 unsafe / stall'],
        'rows': [
            ['hard reject', '143/254', '0', '111（43.70%）', '—', '95（47.03%）/ —'],
            ['deterministic', '254/254', '36（14.17%）', '0', '0', '—（recovery 3/202）'],
            ['SLM 单独部署', '196/254', '31（12.20%）', '11（4.33%）', '47（18.50%）', '0 / 28（13.86%）'],
        ],
        'widths': [2.8, 2.2, 2.4, 2.6, 2.4, 3.6],
    }),
    ('p', '表 1 结论：[强证据] hard reject 在上下文冲突场景不可用（L4 冲突 95/169 unsafe 执行）；deterministic 强在 L3 相位契约修复（33/36 恢复）；SLM 独有 L0 修复能力（6 条），L2 主体溯源是 unsafe 主因；恢复集合互补（重叠 24/254）是混合架构依据。'),
    ('table', {
        'caption_cn': '表2 核验后补充实验（11/20，复用同一逐条输出，无新推理）',
        'caption_en': 'Table 2 Follow-up experiments after verification',
        'font_size': 9.0, 'line_pt': 12.0,
        'headers': ['实验', '关键结果', '判定'],
        'rows': [
            ['hybrid_safety / hybrid_oracle', 'safe 243、recovery 43、unsafe 11、stall 0 / safe 254、unsafe 0（oracle 上界）', '消除停摆；L2 语义错误需 post-validator'],
            ['84 组 cluster 统计', 'det vs SLM recovery +0.020，95% CI [-0.021, 0.062]，p=0.581', '行级 36 vs 31 组级不显著'],
            ['v0.4 去字段重训', '1586 train / 160 fresh heldout；两变体 operator 100%、task 98.13%、unsafe 0', 'smoke GO；不与 76.38% 直接比较'],
            ['3v3 随机化 + 3 seeds', 'capture 0/3；collision 0.347±0.272；blue win 150/150', '退役为主线，保留负对照'],
        ],
        'widths': [3.4, 8.0, 4.0],
    }),
    ('p', '表 2 说明：hybrid_safety 消除全部停摆，但 11 条通过 SafetyLayer 的 L2 语义错误仍会执行，仅 oracle 上界 unsafe=0，故下周第一优先是 post-validator。'),
    ('table', {
        'caption_cn': '表3 AST 论文线 E20–E23 本周结果',
        'caption_en': 'Table 3 AST-line E20–E23 results this week',
        'font_size': 9.0, 'line_pt': 12.0,
        'headers': ['实验', '关键数字', '判定/状态'],
        'rows': [
            ['E20 受控消融（640 条，服务器）', 'C-replay 57.5%（与归档漂移 0.0pp）；C vs B′ Δ=-10.42pp（n=48），CI (-22.82, 2.23)；E′ 负对照 0/80 匹配原 gold', '证据反对 ≥10pp 增益；claim A 降级 boundary（ADR-0006）'],
            ['E21 开工前审计', '判分等价 60/60；in-domain 基线 phase 93.0%/85.0%/65.5%；近重复表 30 组', '审计齐备，待双人门签注；正式 held-out 未启动'],
            ['E22a 失败链路归因（只读）', 'Phi-2 合并 target-following failure 47.5%（114/240）；Qwen 对照 58.3%', 'G2 达标，E22b 因 G1 未授予不放行'],
            ['E23 pass-1（robust 逐 ID）', '合同外标签 9 条；判错残余 9 条中 7 条对应合同外、2 条合同内', 'pass-1 通过；pass-2 待复审'],
        ],
        'widths': [3.4, 8.2, 4.1],
    }),
    ('p', '表 3 说明：[强证据] E20 证明旧结论可复现（C-replay 漂移 0.0/-1.3pp）但受控消融不支持 ≥10pp 增益，主张改写为带适用条件的边界结论；B′ parity 有效对 80→48 须如实报告。E22a/E23 表明旧线失效以相位契约与数值溯源错误为主，佐证 SafetyLayer 设计。[中证据：E22a 只读归因；E23 pass-2 待复审]'),

    ('h2', '1.3 学习内容与认识'),
    ('p', '文献认识落地为协议：MultiUAV-Plat 的“表面成功 vs 契约满足”分离变成 v0.3 的 context 分离与 hidden checks；PRISM 的确定性 grounding 蒸馏路线为 GRPO 提供不依赖 LLM-as-judge 的奖励。工程认识三条：stall 是第三类结局，安全闸只能拦截、必须接 escalation；判定口径必须与数字绑定（unsafe 28 vs 11），旧口径已作废；“边界”是可发表的结论——自己证伪主效应并给出适用条件比虚高主张更可信，纪律是归因先于训练、残余逐 ID 对应、claim 只能经 S4 门修改。'),

    ('h2', '1.4 思考与判断'),
    ('p', '判断变化有二。第一，SafePlan 瓶颈从“能不能安全”转到“安全兜底下的任务恢复率”，下周优先 post-validator 与归因，GRPO 仅在归因明确后启动。第二，双线并行依赖统一资产底座：Git 基线补齐后每个数字都能用 commit + MANIFEST 定位，是 AST 数据可用性声明的前置条件。优先级：服务器窗口给 E21，本地给 SafePlan；三个决策项（G1 授权、A2e/tag、GGUF 回传）已提交负责人。'),

    # ============ 二、上周复盘与反思 ============
    ('h1', '二、上周复盘与反思'),
    ('h2', '2.1 对照原计划的完成情况'),
    ('p', '对照 11/13 计划：五项任务与两项文献全部按日完成；P1 3v3 退役关闭。三个前置 gate 满足，SFT 合规启动。计划内偏差：template 6 个跨 split；heldout 实际推理两次（未调参，已披露）。计划外新增两块均必要：AST 论文修复线（claim A 不降级无法投稿，约 2 个工作日）；资产基建线（此前产物无法用 commit 定位）。'),
    ('h2', '2.2 未完成或异常原因'),
    ('p', '四个异常及处置。第一，pipeline 三轮调试（unsafe 30、false reject 75、unsafe 38 逐轮修复）才得到 unsafe=0。第二，对照口径换真实 SafetyLayer（unsafe 28→11、新增 stall 47），旧口径作废。第三，E20 的 B′ parity 迭代 2 后仍超标 24/60，登记偏离档案 E21-PD-01，有效对 80→48。第四，Gate A2b 回归发现 86/171 个冻结文件行尾漂移，A2c 以显式行尾属性修复（干净 clone 一致性 165/166）；安全扫描 deep 深度 inconclusive，改用 normal 完整扫描作为门槛并如实披露。'),
    ('h2', '2.3 现存疑问与难点'),
    ('p', '技术疑问：post-validator 未实现（hybrid 仍留 11 条 L2 语义 unsafe）；wrong operator 31 条成因未定位（决定是否 GRPO）；deterministic L0/L1 恢复为 0 是保守还是缺口；paraphrase 泛化差距未量化；mission recovery 未接仿真；v0.4 heldout 仍 template 重叠 8 个。待负责人决策三项：服务器 3-seed Q8_0 单点副本是否回传 8.9GB；E22b 的 G1 授权；Gate A2e 冻结 tag——artifact 条件已满足，“安全无高危”未满足（既有代码 131 条静态发现）。'),
    ('h2', '2.4 解决思路与路线调整'),
    ('p', '路线不变：A 方向 GO，收敛于“SLM 提议 + deterministic 兜底 + semantic post-validator”。下周服务器窗口锁定 E21，本地给 post-validator 与归因，归因决定 GRPO。停止规则重申：不放宽 SafetyLayer、clarification/fallback 不算恢复、不在 heldout 调参、SLM heldout 保持单次结果。'),

    # ============ 三、下周工作计划 ============
    ('h1', '三、下周工作计划'),
    ('h2', '3.1 具体任务安排'),
    ('p', '下周双线并行。SafePlan 线：post-validator → 错误归因 → v0.4 独立 heldout → ASSIGNMENT_REPAIR 接入。AST 线：E21 正式评测 → E23 pass-2 → 论文合并。训练仅限 v0.4 复跑，不启动 GRPO。文献执行“每周两篇新读 + 两篇复核”：新读 Ro-SLM 与 SafeAgentBench，复核 MultiUAV-Plat 与 PRISM，固定时段安排见 3.1.1。'),
    ('h3', '3.1.1 文献阅读计划'),
    ('p', '固定阅读时段：11/23、11/26 各半天，11/24、11/25 各一个晚间时段。新读两篇直接服务下周两个 gate：SafeAgentBench 的执行/语义双视角判分对应 post-validator 设计，Ro-SLM 的 LLM-as-reward 训练管线对应 GRPO 奖励设计输入。'),
    ('table', {
        'caption_cn': '表4 文献阅读安排（新读两篇 + 复核两篇）',
        'caption_en': 'Table 4 Literature reading plan (two new, two reviews)',
        'font_size': 9.0, 'line_pt': 12.0,
        'widths': [2.6, 4.4, 5.0, 3.7],
        'headers': ['文献', '可核对信息', '阅读范围与重点', '完成标准'],
        'rows': [
            ['新读 Ro-SLM', 'Wenhao Wang et al., 2026, Findings of ACL 2026, arXiv:2604.10929', '全文精读：SFT + LLM-as-reward 训练管线、任务/代码合成数据构建、端侧部署与延迟；对照 GRPO 奖励设计与 0.5B 容量边界', 'Ro-SLM/PRISM/本项目三栏对照表定稿；GRPO 奖励设计输入定稿；≥3 个“论文位置+当前理解+待验证”问题'],
            ['新读 SafeAgentBench', 'Sheng Yin et al., 2024, arXiv:2412.13178（选 2024 文献理由：执行/语义双视角安全判分口径与本项目 unsafe execution 同域，暂无更新替代）', '全文精读：750 任务/10 类危害风险分类、执行与语义双视角判分、hazard→任务映射', 'post-validator 设计输入：语义视角判分规则草案 + 与本项目错误层级 L2 的映射表'],
            ['复核 MultiUAV-Plat', 'Zhang et al., 2026, arXiv:2606.31073', '只复核 hidden-check 对照表、check-level 指标、Table 5/6 失败端点', '对照表定稿；失败端点与本项目 L2/L4 映射更新'],
            ['复核 PRISM', 'Ravichandran et al., 2025, arXiv:2506.17486', '只复核蒸馏数据构建与验证奖励设计', '与 Ro-SLM 合并出三栏对照表'],
        ],
    }),
    ('p', '知识补充标准：能说清 Ro-SLM 的 LLM-as-reward 与 PRISM 蒸馏奖励的异同、两者对 deterministic validator 0/1 奖励的适配性；能对照 SafeAgentBench 的双视角判分说明 post-validator 应检查最终条件而非中间动作；能给出 0.5B 在 repair 任务上的容量边界证据；每篇新读笔记至少 3 个“论文位置 + 当前理解 + 待验证方式”格式的未解决问题。'),
    ('h3', '3.1.2 实验与工程安排'),
    ('table', {
        'caption_cn': '表5 下周双线任务安排',
        'caption_en': 'Table 5 Plan for next week (two work streams)',
        'font_size': 9.0, 'line_pt': 12.0,
        'widths': [1.6, 6.2, 5.4, 2.5],
        'headers': ['日期', '任务与目标', '验收标准', '工时/依赖'],
        'rows': [
            ['11/23', 'SafePlan：semantic post-validator，针对 11 条 L2 语义错误设计校验规则', 'hybrid 干净子集 unsafe=0 或明确不可达；风险清单入档', '8h / 规则设计'],
            ['11/23–24', 'AST：E21 held-out 集生成（540 条）+ 双人近重复门 + 服务器 3×Q8_0 评测', '540 条逐条输出；族级主展示 + drop 分档', '12h / 服务器窗口、双人审查'],
            ['11/24', 'SafePlan：SLM 错误归因（wrong operator 31、target mismatch 16）', '归因表；每类 ≥3 条根因；GRPO go/no-go 建议', '8h / 逐条标注'],
            ['11/25', 'SafePlan：v0.4 独立 heldout + 2–3 seeds 复跑；AST：E23 pass-2 复审', 'v0.4 不依赖同模板插值；pass-2 结论入档', '8h+4h / 数据与算力'],
            ['11/26', 'SafePlan：ASSIGNMENT_REPAIR 接入；AST：论文合并 + Gate A2e/冻结 tag 决策材料', 'assignment 样本可执行；合并稿与决策材料就绪', '8h / 执行层接口'],
            ['11/27', '周报；文献笔记收尾；双工作区冻结 hash 复核（验证器双 root）', '周报提交；验证器双 root OK、hash 与 MANIFEST 一致', '6h / —'],
        ],
    }),
    ('p', '下周双 gate。SafePlan：post-validator 把 11 条 L2 语义 unsafe 压到 0 或记录不可达；组级要求干净 202 条（58 组）hybrid recovery ≥9 且 unsafe 不高于 deterministic。AST：双人门签注前不生成正式 held-out，获批前 36 对 C/B′ 只作探索性比较。'),

    ('h2', '3.2 风险与依赖'),
    ('p', '风险：post-validator 可能无法全部压到 0，不可达时记录风险并保留 oracle 上界，不放宽 SafetyLayer；归因样本量小，外推 GRPO 需标注置信级；E21 依赖服务器窗口与 Q8_0 单点副本，异常时按手册 §3 重建；双人门逾期则 E21 顺延。依赖：PRISM 奖励设计输入、ASSIGNMENT_REPAIR 接口、双人审查时间、负责人三项决策。stop/go：新评测引入任何 unsafe 立即停止修复。'),

    ('h2', '3.3 预期交付与验收标准'),
    ('p', 'SafePlan 交付：post-validator 评估目录（summary + 逐条 CSV + MANIFEST）、错误归因表、v0.4 独立 heldout 与多 seed 记录、mission recovery 指标定义。AST 交付：E21 正式结果目录（540 条逐条输出、族级主展示、drop 分档）与双人签注记录、E23 pass-2 结论、论文合并稿、A2e 决策材料。验收：post-validator 压到 0 或记录不可达；干净 202 条 safe 202/202；v0.4 不依赖同模板插值；E21 结果只经 S4 更新 claim A 适用条件；所有数字有 run_meta/MANIFEST 支撑。'),
]
