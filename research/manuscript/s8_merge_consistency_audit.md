# S8 合并稿一致性审计与投稿前检查（2026-11-21；同日追加 Related Work 六组重构记录见第八节）

对象：`research/manuscript/S8_merged_draft_v2.md`（303 行 / 约 6,235 词；由
`assemble_s8_merged.py` 从 `_extract_v1/v1_fulltext.md`（pandoc 3.13 提取 v1 DOCX）
+ `sections/` 修订片段拼接生成；**v1 DOCX 未动**）。

## 一、合并映射（已执行）

| 论文章节 | 来源 | 状态 |
|---|---|---|
| Title / Abstract / Keywords | 01（标题 ADR-0007 定稿） | ✅ 摘要新增 E21 一句（Results 支持） |
| 1. Introduction | 02 + v1 文献定位段（保留 [1][2] 引用） | ✅ |
| 2. Related work | v1 原文 | ⚠️ 待 S8 第二批扩充（29 篇已核验文献未入） |
| 3. System | v1 原文（Fig. 1） | ✅ |
| 4. Evaluation design 4.1–4.3 + **4.4** | v1 + 03（4.X→4.4） | ✅ |
| 5.1 Representation + E20（Table 1） | 04 前半 | ✅ |
| 5.2 Quantization（Table 2, Fig. 2） | v1 原文 | ✅ |
| 5.3 Validator replay + SITL（Table 3） | v1 原文 | ✅ |
| 5.4 E′ 探针（描述性） | 04 中段 | ✅ |
| **5.5 Held-out（E21）** | 04 末段 | ✅ |
| 6.1 / 6.2（含 v1 3D 段=Claim D 载体）/ **6.3**（E21）/ 6.4（v1，补 E21 衔接句） | 05 + v1 | ✅ |
| 7. Limitations（8 项）/ 8. Conclusion | 06 | ✅ |
| Data availability（+E21 产物句）/ AI declaration / References | v1 | ⚠️ AI declaration 仍写 "OpenAI Codex"，与实际工具不符，需作者更新 |

表号按出现顺序 1/2/3 连续（E20 配对=1、量化矩阵=2、SITL=3）；Fig. 1/2 沿用。

## 二、E21 固定表述边界核验（审查方表格逐项）

| 证据 | 允许的结论 | 合并稿落点 | 判定 |
|---|---|---|---|
| Phase primary 123/180 | 主判据正确率，≠完整命令 | §5.5 "does not constrain the command subject"；§4.2 定义一致 | ✅ |
| primary+subject 103/180 | 联合满足，≠全字段 exact-match | §5.5 "does not constitute complete-command exact matching"（formation 未约束已声明） | ✅ |
| Basic 37/180 | 联合域外观察性下降 | §5.5（对照 in-domain 100% 仅作事实陈述，未算联合 drop） | ✅ |
| ASSEMBLE 3/36 | 类别失效；高度污染仅机制假设 | §5.5 + §6.3（"do not by themselves establish cross-phase representational contamination"） | ✅ |
| 36 对 C/B′ | 受限探索性 | §5.5 "This analysis is exploratory…too small to establish the absence"；§6.3 同口径 | ✅ |
| 119/174 与 100/144 | 事后稳健性，不替换主结果 | §5.5 敏感性段（"post hoc … descriptive robustness checks"） | ✅ |

## 三、Claim A–D 与 claims.json 一致性

- **A（boundary，EV-A-08）**：无"独立增益已证实"类措辞；boundary 支撑句在摘要与
  §6.1/6.3；EV-A-08 仅承载 §5.5/§6.3 的描述性/探索性结论 ✅
- **B（supported）**：§5.2 数字与 claims.json 一致（−0.17 ± 1.89 pp、3 seeds、
  0/3 显著）；旧 16.5pp 悬崖仅作不可复现记录（"An earlier archived export…"），无
  cliff 主张复活 ✅
- **C（supported）**：§5.3/6.2 限语料内验证器证据（25/160→13/160）；全文无
  "flight safety validated" 类表述；SITL 明确 0/60 ✅
- **D（boundary）**：3D 段保留于 §6.2，措辞 "saturated evaluation endpoint…limits
  extrapolation" ✅

## 四、术语区分与披露位置

- "命令解析正确性"（primary/联合/exact 三口径）与"飞行安全"严格分层 ✅
- 偏离披露：§5.5 末段（post hoc 授权）+ §7 Limitations 第七/八项 + §6.4 衔接句 ✅
- 冻结数字 14 项抽查全在稿；表号/表引一致 ✅

## 五、合并中修订的遗留内容（透明登记）

v1 §5.1 中**未进入合并稿**的内容（修订片段按审查方第一轮批准的映射整体替换
v1 5.1）：tag-substitution 结果（21/30、19/30、12/30 跟随替换相位；invalid tag
捏造 23–25/25）与 v6lc 单次试验段。二者属描述性证据；如审稿人需要，建议作为
supplementary material 恢复，不回填正文主线。

## 六、投稿前剩余清单（按优先级；2026-11-21 第二次更新）

1. ~~**Related Work 扩充**~~ ✅ **已完成（见第八节）**：§2 重构为六组（2.1–2.6），
   参考文献扩至 28 条（v1 9 条 + 新 19 条），全部经 Crossref 2026-11-21 核验；
   清单与勘误见 `references_verified_list_20261121.md`。正文引用=条目 28/28。
2. **AI declaration 更新**（P0）：v1 文本写 "OpenAI Codex"，与实际使用工具不符，
   需作者按真实流程改写（ Elsevier 规则要求如实声明）。
3. **图表实体**（P1）：Fig. 1/2 目前为 DOCX 内嵌图（pandoc 提取为 media 引用）；
   导出新 DOCX 时需重排，并核对 Table 1–3 保留 Wilson CI/SD 完整性。
4. **AST 投稿材料**（P1）：Highlights（3–5 条，含 E21 类别失效与 boundary 口径）、
   cover letter（限制性证据表述）、author contributions/funding（约束卡 [待确认]
   项：署名顺序、基金）。
5. **E23 pass-2**（P2）：unknown-phase 规则 + 双版本重放完成后回填 §5.3/6.2
   （25→13/160 现为固定输出重放口径，正文已如实标注）。
6. **方法可复现性声明**（P2）：已含环境/seed/哈希要点（§4.2/4.3）；建议投稿前
   汇总为独立 Reproducibility checklist（AST 无强制模板，作为补充材料）。

## 七、结论

合并稿结构与冻结证据一致；E21 表述边界、Claim A–D、术语分层、偏离披露全部
落位。~~剩余为 Related Work 扩充、AI declaration 更新与投稿配套材料三项~~
Related Work 已完成；剩余 AI declaration 更新与投稿配套材料两项，均在作者/写作
侧，不涉及任何冻结数据变更。

## 八、Related Work 六组重构记录（2026-11-21，S8-ACADEMIC-REVIEW 第一批）

- **文献来源（诚实披露）**：当日会话文献侦察的原始 29 篇清单未落盘（会话压缩后
  不可复原）。本池由磁盘可核验来源重建：`knowledge_base/data/papers.json`
  （入库时已核 DOI）+ v1 引文 9 条 + **Crossref REST API 2026-11-21 批量核验**
  （15 条 DOI 的作者/卷期页/年份 + 3 条方法学经典逐条核验；`crossref_batch.json`
  存档）。清单文档：`references_verified_list_20261121.md`（含三处勘误：McNemar
  DOI 应为 10.1007/BF02295996；Wilson 原文为 1927 JASA 22:209–212；AST03/04/11
  正式卷年 2027；Newcombe 页码 873–890）。
- **最终规模**：28 条参考文献（v1 9 + 新 19），处于 AST 方案 §3.4 目标带
  28–34 下限；正文引用与条目 28/28 一致。
- **六组结构**（每组按「已有方法→已解决→尚未覆盖的证据边界→本文位置」）：
  §2.1 LLM–UAV 接口（[1]–[4],[10]–[14]）；§2.2 结构化输出与约束解码（[7],[2]，
  合法性 ≠ 语义正确）；§2.3 量化与边缘部署（[5],[6],[14]，种子内配对与产物溯源）；
  §2.4 运行时验证与动作准入（[8],[9],[15],[16]，重放审计与准入≠完成）；
  §2.5 多机协同/仿真/验证（[17]–[25]，**明确不主张飞控贡献**，定位为语言-命令
  接口层）；§2.6 统计方法（[26]–[28]，跨 seed 仅描述性）。
- **同轮联动修订**：摘要 E21 句改为类别分裂具体表述（near-ceiling vs 3/36 +
  系统性高度偏差）；§6.3 增加 E20+E21「jointly bound the claim」句（共同界定
  Claim A，不证等效）；§1 增加工程意义句（语言-命令管线哪些环节可信/成本/独立
  保证）。合并稿终验 ALL PASS（361 行 / 约 7,409 词）。
