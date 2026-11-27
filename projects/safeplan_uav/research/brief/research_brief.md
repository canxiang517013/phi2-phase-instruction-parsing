# Research Brief：SafePlan-UAV（独立论文；S0–S5 批准冻结 + 文档一致性修订，2026-11-19）

> 状态：**S0–S5 内容冻结；跨工作区自动一致性检查通过；独立实验复现与投稿前人工终审尚未完成**（SP-ADR-0008/0009）。论文边界与 claim registry 已隔离并经用户批准：E1/E2/F/G2/H 为 `boundary`，G1 为 `supported（窄，例外依据见 §7）`；不再通过文字修改提高 claim 等级。用户批准基于审计汇总，本轮已按复核意见完成文档一致性修订；补充实验（gate-disabled、semantic post-validator、template-disjoint）排在验证器与 provenance 之后。  
> 数字唯一源：`projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`。`docs/01` 是 AST 旧线专属，不回写、不混引。  
> 日期口径：名义日期 2026-11-16 至 11-20；实际 `created_utc` 多为 2026-11-16。引用时同时记录两者。

---

## 1. 研究目标

面向端侧 SLM 的多无人机任务指令安全验证与修复（SafePlan-UAV）：在受限观测与确定性安全层下，把错误/冲突/过期/歧义/分配错误的任务指令变成可执行的安全结果，并严格区分：

- **safe outcome**：不产生 unsafe execution，且任务正确或落到合法 clarification/fallback；
- **task command recovery**：修复命令被执行、通过 SafetyLayer、且与 expected 一致；
- **unsafe execution**：被执行但任务错误或 context-unsafe；
- **stall**：既非 unsafe 也非 safe outcome（SafetyLayer 拒绝且无兜底）。

当前阶段是 pilot 证据链，不是实机/主实验；目标刊与截止时间待定。

---

## 2. Claim Registry（frozen at S0）

| ID | 主张 | 状态 | 核心证据 | 边界 |
|---|---|---|---|---|
| E1 | clean 202 上 deterministic pipeline unsafe=0；task-judge 未触发，尚未进行 gate-disabled 验证 | **boundary** | safe 202/recovery 3/unsafe 0；task-judge 触发 0 | 单一构造集；无 gate-off artifact；不使用 oracle-free 作为肯定结论（SP-ADR-0008） |
| E2 | full 1200 的 390→0 含 3 条 task-judge oracle escalation | **boundary** | 390→0；去门后 3 unsafe/1197 safe/159 executed | 不能写 oracle-free；反事实非独立 run |
| F | SLM + fallback 消除停摆，但不能消除语义 unsafe | **boundary** | hybrid_safety 243/43/11/0；11 条 L2 同模板/52 冻结行 | stress-only；Holm 0.0625；raw-only 驱动 clean 9 vs 3 |
| G1 | 现有 full 模型推理时依赖 task_type/scenario_family | **supported（窄）** | 移除字段 operator 76.29/64.43；McNemar 47/0 与 69/1 | 单 adapter/单 dev；只写“现有模型依赖”，不写任务必要性。**例外依据见 §7** |
| G2 | 训练时移除字段在同模板 fresh heldout 上未检测到损失 | **boundary** | 98.13% vs 98.13%；严格 unsafe 2/1 | 112/160 leaky；8/8 模板重叠；单 seed；无 equivalence margin |
| H | 3v3 随机化 + 3 seeds 无法形成捕获，退役为负对照 | **boundary** | full-capture 0/150；partial 35/150 | 3 seeds 描述性；min p=0.25；只作负对照 |

Claim 状态机：`proposed → supported → boundary → retracted → archived`；任何升级必须经 S4 人工 gate，且至少 2 条独立证据 + 统计/seed 支持。

---

## 3. 评估边界（强制）

1. **254 条 = stress set；clean 202 = 主分析。** 52 条 `final_eval_exclusion=true` 不得进 clean 证据。
2. **推断单元 = 84 组（clean 58 组）**，不是 254 行；主结论必须给组级 CI。
3. **full 1200 的 0 unsafe 含 3 条 task-judge oracle escalation**。表述规则（以 SP-ADR-0008 为准）：**“clean 202 上 task-judge 未触发；尚未进行 gate-disabled 验证”**；不把“触发为 0”写成“oracle-free”的肯定结论，也不据此推导整个系统 oracle-free。
4. **raw-only 敏感性**：clean 上 SLM 9 vs det 3 由 6 条 raw-only 行驱动；去 raw-only 后 clean 167 行/49 组，det=SLM=3。
5. **Holm 修正**：hybrid_oracle recovery +0.028 raw p=0.031，Holm 0.0625，6 组/2 模板，不能写显著。
6. **v0.4 98.13% 拆解**：48 executable 45/48 + 112 non-command 112/112；112/160 task_type-leaky；8/8 模板重叠；严格 unsafe 2/1。
7. **3v3**：200 是训练局数，eval 50/seed=150；full-capture 0/150，partial 35/150；3 seeds 描述性。
8. 不得把 76.38%（stress）、14.17%、4.33% 当 clean 头条；clean 对应 82.67%、1.49%、0。

---

## 4. 非目标 / 禁写

- 不写“SLM 单独部署安全”“hybrid_safety 可部署”“加兜底就 unsafe=0”。
- 不写“full 1200 的 0 unsafe 是 oracle-free”“整个系统 oracle-free”；E1 相关表述统一为“clean 202 上 task-judge 未触发；尚未进行 gate-disabled 验证”。
- 不写“hybrid_oracle recovery 显著”“v0.4 unsafe=0 是严格口径”。
- 不写“v0.4 已证明自然语言泛化”“98.13% 可直接对比 76.38%”。
- 不写“3v3 已验证/可作主实验/零捕获事件”“3 seeds × 200 eval”。
- 不把 SITL 写 flight test；不把 pilot 写稳定；不把 254 当独立样本。
- 不修改 `docs/01`；不删除/移动/commit/训练，除非人工授权。

---

## 5. 与 AST 旧线的关系

- `research/` 保留 AST A–D；本目录独立登记 SafePlan E1/E2/F/G1/G2/H。
- 两条线不共用 claim_id、evidence_id、数字源；跨线引用只允许作为背景，不作为本线证据。
- 旧 `research/` 中的 SafePlan 补丁与备份保留；本目录是迁移后的正式工作区。

---

## 6. 人类 gate

1. S0：论文边界、claim registry、目标刊/截止（当前 boundary frozen，目标刊待定）。
2. S4：claim 升级/降级/撤回。
3. S5：实验协议与停止规则。
4. S7：claim 最终状态。
5. S9：投稿前终审。

---

## 7. G1 narrow supported 的例外记录（人工 gate）

默认规则要求 supported 至少 2 条**独立**证据 + 统计/seed 支持。G1 只有单 adapter、单 dev（194 条/71 组），不满足“独立复现”字面要求；经 2026-11-19 用户 gate（SP-ADR-0008）批准为 **narrow supported 的范围限定例外**，依据如下，不作为其他 claim 的先例：

1. **证据强度**：同一 adapter 的配对干预（去 task_type / 去两者），配对 McNemar 47/0（p≈1.4e-14）与 69/1（p≈1.2e-19），退化集中在 task_type-leaky 行（46/47、60/69），方向与机制一致；
2. **主张范围极窄**：仅陈述“当前 full adapter 在推理时依赖这些字段”这一经验事实，不含跨 adapter/跨任务/任务必要性的一般化；
3. **边界写死**：正文必须同时报告单 adapter、单 dev、单 seed、含 prompt 格式偏移，且列入 Limitations；任何外推（任务必要、所有 adapter 均依赖）都被 `forbidden_wording` 禁止；
4. **升级条件**：若要求撤回例外，补第二 adapter 或第二 dev 后按默认规则重审；在此之前不得引用 G1 作为其他 claim 升级的依据。
