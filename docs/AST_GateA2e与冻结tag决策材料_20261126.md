# Gate A2e / 冻结 tag / GGUF 回传 决策材料包（2026-11-26）

> 呈报对象：项目负责人（Gate A2e 决策人）。  
> 性质：决策材料汇总，**不含任何未经授权的执行**（未打 tag、未回传 GGUF、未启动 S6 评测）。

---

## 1. 冻结基线现状（artifact readiness）

| 项 | 状态 | 证据 |
|---|---|---|
| Git 冻结基线 | 4 个 commit：`3996ce5`（规则）→ `ba0df7e`（S0–S5 基线，163 文件）→ `b345b0b`（checkout 一致性 + 两级 MANIFEST）→ `8ca2a71`（最小依赖归档） | git log；无 amend/reset/rebase |
| 无夹具干净 clone | repository 模式：10 清单 171 条，99 条跟踪条目全匹配、72 个声明外部资产 EXTERNAL_MISSING、**0 未声明缺失**；agents=6、papers.json 27 篇可解析 | Gate A2d 报告 |
| 恢复外部资产后 full 模式 | **171/171** 匹配，0 错误 | 同上 |
| 双工作区回归 | SafePlan full/repository OK、AST full/repository OK | 11/23–24 记录 |
| 备份 | D:/F: 全量双副本（257 文件/215.7MB，逐文件校验）+ F: 最小依赖（7 文件） | Gate A2c/d 报告 |
| 行尾策略 | SafePlan 166 文件显式属性（145 `-text` + 20 `eol=crlf` + 1 混合行尾例外） | `.gitattributes` @ b345b0b |

## 2. 安全扫描状态（如实披露）

- **normal 深度：完整**（completeness=complete，gaps 空）：131 条静态发现（105 high / 26 low），**全部位于既有代码**（llama.cpp 78、src 32、scripts 12、evaluation 6、projects/safeplan_uav/research/_tmp 2、knowledge_base/notebooks 1）；Gate A2d 新归档 7 文件 **0 条**。
- **deep 深度：inconclusive**（completeness=partial），仅作补充，不作为 PASS。
- Git pre-commit hook 自身报 `scanner_enobufs`——若 A2e 要求 hook 内嵌扫描通过，则该项仍 BLOCKED。

## 3. 已知例外与残留风险

| 项 | 状态 |
|---|---|
| 混合行尾文档 1 个 | 内容等价、逐字节不可复现，已登记 |
| AST adapter README 2 个 | 主工作区有未提交内容改动（AST 批次，非 SafePlan） |
| `knowledge_base/MANIFEST.sha256` 过期 | 未提交未修改；papers.json 已入库（8ca2a71） |
| `knowledge_base` 其余 36 文件 | 未入库（验证器不依赖，非必要依赖） |
| E21 双人门 | **已完成（2026-11-21 更正）**：审查人 1/2 以真实日期签署留档（哈希登记），S4-E21-RESULT-PASS 终局裁决签发；540 条冻结评测完成，论文冻结证据表见 decisions.md 尾节。注：本材料 11/26 初版曾写"E21 BLOCKED"，系核查不完整（只查近重复表 mtime，未查 `s4_response_e21_20261121_v6` 包），11/27 收官复核更正 |
| E23 pass-2 | gold 冻结已完成（`gold_freeze_20261125/`），规则实现与双版本重放待排期 |
| claims↔ledger 一致性 | **11/27 已修复**：验证器发现 claim A 引用 EV-A-08 而 ledger 缺行（放行执行步骤②遗留）；已按 S4-E21-RESULT-PASS 既定放行指令补录 ledger 行，AST root 验证器恢复全绿 |

## 4. GGUF 回传决策单（E21 依赖的单点风险）

E21 正式评测依赖服务器 3-seed Q8_0 GGUF（含 s20261029 的 adapter/merged，**仅服务器单点**；本地 F: 只有 20261027/28 两个 seed 的主机端预检构建，非同一构建）。

| 选项 | 内容 | 体积 | 代价/风险 |
|---|---|---|---|
| A（建议） | 回传 3×Q8_0 到 `F:\phi2_artifacts\gguf\` 并登记 SHA-256 | ≈8.9GB | 消除 E21 单点风险；耗时约十几分钟 |
| B | 回传全部 15 个 GGUF（fp16/Q8/Q6/Q5/Q4 × 3 seeds） | ≈42GB | 最完整，但 F: 空间占用大 |
| C | 不回传，维持服务器单点 + 重建预案（P0 手册 §3：adapter+基座重建） | 0 | 服务器清理/故障时 E21 需先重建 |

**建议 A**：E21 短期内是唯一消费者，Q8_0 是 protocol 指定构建；B 仅在负责人希望全面离线归档时选择。**未经批准不执行**。

## 5. 冻结 tag 建议

- **artifact freeze 条件：已满足**（干净 clone 自包含、full 171/171、双 root 无回归、负例全过、依赖已归档）。
- **security-clean 条件：未满足**（131 条既有发现 + deep inconclusive + hook 未出结论）。
- **建议**：若打 tag，采用 `safeplan-freeze-20261120`（或负责人指定名），tag message 附带已知发现清单（§2/§3）与"不含安全认证"声明；E21 双人门、E23 pass-2、GGUF 回传可作为 tag 后的 follow-up，不阻塞 artifact tag 本身。
- **备选**：若 A2e 要求 security-clean 为 tag 前置，则需先完成 131 条发现的分类处置（vendor llama.cpp 占 78 条，建议先做扫描范围裁定/豁免清单），预计额外 1–2 天。

## 6. 待负责人逐项勾选

1. Gate A2e：冻结 tag 是否创建？（是-附已知发现声明 / 否-先安全处置）
2. GGUF 回传：A / B / C？（建议 A）
3. E21 双人门：已于 2026-11-21 双签并获 S4-E21-RESULT-PASS，**无待决事项**（本项原写“两位审查人签注时间？”，已过时；后续 v0.5 评测如需签注再议）；
4. E23 pass-2 规则实现：是否排期 11/27？
5. 混合行尾文档与 2 个 AST README：维持现状（建议）或另行处置？
