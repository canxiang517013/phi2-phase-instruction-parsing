# 已核验参考文献清单（2026-11-21；供 S8 全文审稿）

**来源与诚实说明**：当日会话中文献侦察交付的原始 29 篇清单未落盘（会话压缩后
不可复原）。本清单由**磁盘上可核验的来源**重建：`knowledge_base/data/papers.json`
（DOI 已在入库时核验）+ v1 DOCX 原有 9 条（全部带 DOI）+ Crossref REST API
2026-11-21 逐条批量核验（作者/卷期页/年份，`crossref_batch.json` 存档）。
共 **28 条**，处于 AST 方案 §3.4 目标带（28–34）下限；若原 29 篇清单与本池有
出入，提供后可整篇替换或补条。

**核验中的三处勘误（记忆/库值 → Crossref 权威值）**：
1. McNemar 1947 DOI：~~10.1007/BF02295985~~ → **10.1007/BF02295996**（前者实为
   Brogden 1977）；
2. Wilson 分数区间原始文献为 **1927** JASA 22:209–212（非 1928）；
3. AST03/AST04/AST11 的 Crossref 正式卷年为 **2027**（papers.json 记 2026，
   属 online-first 与卷期年差异）；Newcombe 页码实为 **873–890**。

## 正文引用映射（合并稿编号）

### 既有 v1 引用 [1]–[9]（编号不变）
[1] Ahmed et al., IEEE Access 14 (2026) 15226–15240（Phi-2+QLoRA+MPC）
[2] Wang et al.（LMUCS）, AST 177 (2026) 112949
[3] Vemprala et al., IEEE Access 12 (2024) 55682–55696（ChatGPT robotics API）
[4] Chen et al.（TypeFly）, IEEE TMC 24 (2025) 9068–9079
[5] Dettmers et al.（QLoRA）, NeurIPS 36 (2023)
[6] Dettmers & Zettlemoyer（4-bit scaling）, ICML PMLR 202 (2023)
[7] Scholak et al.（PICARD）, EMNLM 2021
[8] Nazzari et al.（TACOS）, Drones 10 (2026) 251
[9] Huang et al.（evidence contracts）, Drones 10 (2026) 708

### 新增（六组映射；全部 Crossref 核验 2026-11-21）

**① LLM–UAV 接口**
[10] Aghaee & Shaker（RB-LLM Control）, AST 168 (2026) 111259 — 10.1016/j.ast.2025.111259
[11] Zeng et al.（LLM-driven hyper-heuristic）, AST 180 (2027) 114077 — 10.1016/j.ast.2026.114077
[12] Zhang et al.（MultiUAV-Plat）, arXiv:2606.31073 (2026)
[13] Yu et al.（MUTP-LLM）, Guid. Navig. Control 5 (2025) 477–489 — 10.1142/S2737480725500347
[14] Wang et al.（Ro-SLM, 端侧 SLM 部署）, Findings of ACL 2026, 34436–34460 — 10.18653/v1/2026.findings-acl.1720

**② 结构化输出与约束解码**（既有 [7] PICARD + [2] LMUCS constrained）

**③ 量化与边缘部署**（既有 [5] QLoRA + [6] 4-bit scaling + 新 [14] Ro-SLM）

**④ 运行时验证与动作准入**
[15] Ferrag et al.（α³-Bench）, IEEE Open J. Intell. Transp. Syst. 7 (2026) 1851–1874 — 10.1109/OJITS.2026.3713296
[16] Yin et al.（SafeAgentBench）, arXiv:2412.13178 (2024)
（既有 [8] TACOS + [9] evidence contracts）

**⑤ 多机协同、仿真与验证**
[17] Ali et al.（策略基准测试）, AST 170 (2026) 111539 — 10.1016/j.ast.2025.111539
[18] Oh & Choi（controller-guided MARL）, AST 180 (2027) 113802 — 10.1016/j.ast.2026.113802
[19] Sheng et al.（韧性重规划）, AST 168 (2026) 110791 — 10.1016/j.ast.2025.110791
[20] Zhang et al.（OAPO）, AST 178 (2026) 113107 — 10.1016/j.ast.2026.113107
[21] Li et al.（轴承容错编队）, AST 168 (2026) 110897 — 10.1016/j.ast.2025.110897
[22] Li et al.（分层协同规划）, AST 180 (2027) 113986 — 10.1016/j.ast.2026.113986
[23] Xiong et al.（异步通信任务分配）, AST 174 (2026) 111760 — 10.1016/j.ast.2026.111760
[24] Jiang et al.（自组织目标围捕）, AST 176 (2026) 112130 — 10.1016/j.ast.2026.112130
[25] Wang et al.（大规模拍卖分配）, AST 149 (2024) 109146 — 10.1016/j.ast.2024.109146

**⑥ 统计方法**
[26] Wilson, JASA 22 (1927) 209–212 — 10.1080/01621459.1927.10502953
[27] McNemar, Psychometrika 12 (1947) 153–157 — 10.1007/BF02295996
[28] Newcombe, Stat. Med. 17 (1998) 873–890 — 10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I

## 未入引文（无 DOI，按项目规则排除）
CAIC、LieQ、Kong2024 笔记、Tang2024 survey（无 DOI）、HiPER（local）——如审稿
需要，先补 DOI 核验再入。
