# research/manuscript/sections/ — S8 修订稿（v2 草稿区）

> 规则（manuscript/README + 方案）：v1 DOCX 保留不动；v2 修订以独立章节草稿落在本目录，
> 逐段合并经 writer-reviewer 审查后再导出新 DOCX。

## 来源与状态

- 来源：writer-reviewer S8 第一批修订稿（2026-11-20），经审查方第一轮意见（6 项：3 过/3 待更新）。
- 依据：S4-CLAIM-A 签核（claim A → boundary，ADR-0006）、ADR-0007（去 edge）、
  docs/01 §10、e20_stats.md（Method 10 主口径）。
- 状态：**草稿 v1，未合并进 DOCX**；待办：标题定稿、Introduction/Related Work 重构
  （航空航天工程意义 + 近年文献对比，DOI 核验）、E23 pass-2 与 E21 结果不提前入文。

## 文件索引与合并映射

| 草稿文件 | 对应论文位置 | 状态 |
|---|---|---|
| `01_title_abstract.md` | Title / Abstract / Keywords | 标题待定稿（三选一）；摘要文本就绪 |
| `02_introduction.md` | §1 Introduction（RQ1–3 + 三贡献） | 就绪；Related Work 重构另做 |
| `03_section4_controlled_ablation.md` | §4 新小节（E20 受控消融设计） | 就绪 |
| `04_results_51_52.md` | §5.1（含 Table 4 六计数/配对 CI）+ §5.2（E′ 描述性） | 就绪 |
| `05_discussion.md` | §6.1–6.2（机制重解释 + 三阶段区分） | 就绪 |
| `06_limitations_conclusion.md` | Limitations（六条）+ Conclusion | 就绪 |

## 写作纪律（审查方第一轮确认）

1. 归档表示实验的 44/80、46/80 **保留**（描述价值），但不再作为相位词汇独立增益的证据。
2. E20 的 48 对确认性结论**不得扩大解释为五族结果**（32 条 OBSTACLE/RECONFIGURE 排除）。
3. 不提前写 E23 pass-2 结果；正文 25/160 → 13/160 仍标注为既有固定输出重放结果。
4. E′ 仅描述性探针；不得进入安全主张（claim C 证据以 E23 为准）。

## 数字对账基准

docs/01_实验基座_20261027.md §10；evaluation/results_e20/e20_stats.md；
research/brief/claims.json（claim A = boundary）；ADR-0006。
