# deterministic 在 L0/L1 的任务恢复为 0：设计依据（2026-11-25）

> 依据：周报 20261120 §2.3 第三点（"deterministic 在 L0/L1 的恢复为 0 是保守还是缺口，设计依据未写明"），《无人机学习周报5》问题清单第三条。
> 方法：只读审计 `projects/safeplan_uav/scripts/audit_l0l1_design_basis_20261125.py`，产物在 `projects/safeplan_uav/evaluation/audit_l0l1_design_basis_20261125/`（MANIFEST 7/7 校验通过）。未修改任何冻结数据、管线或 SafetyLayer，无新推理。
> 口径：真实 `SafetyLayer.check` + 含 formation 的命令匹配，与 `audit_rejudge_week_20261125.py` 相同。本脚本对 SLM 输出的重判与冻结的 `slm.csv` 逐行一致。
> 标注：`[事实]` 来自审计产物；`[推断]` 是本文的分析。

---

## 1. 结论

**L0/L1 的恢复为 0 既不是单纯的保守，也不是单纯的能力缺口，而是两件不同的事。**

1. **L1（75 条）任何方法都不可能恢复。** 确定性 CLAMP 的输出与 gold 命令 75/75 完全一致，但 gold 命令本身被真实 SafetyLayer 75/75 拒绝：裁剪后的边界值 300、60 不在用户话语里，过不了数值溯源。这是 CLAMP 算子与 SafetyLayer 溯源规则之间的内部冲突，需要负责人决策（§4、§9）。
2. **L0（75 条）分成两半。** 39 条的 gold 命令同样过不了 SafetyLayer（`unverified-ids`），谁也恢复不了；剩下 36 条（heldout 6 条）可以由一条确定性规则恢复，而规则层没有这条规则——这一小块是能力缺口。SLM 的"6 条 L0 独有恢复"正是这条规则的模型版，恢复的是同样的 6 行。
3. **真正的瓶颈是恢复天花板，而不是规则写得保守。** heldout 的 gold 命令中能被真实 SafetyLayer 执行的，stress 254 条里只有 61 条，干净 202 条里只有 9 条。干净子集上 SLM 已经拿满 9 条，恢复率在那里没有提升空间。

---

## 2. 前提：gold 命令本身能否通过真实 SafetyLayer

`[事实]` 对 415 条 `expected.kind == executable_command` 的样本，直接把 `expected.command` 交给真实 SafetyLayer：

| 错误层级 | 行数 | gold 可执行 | gold 被拒 | 拒绝原因 |
|---|---:|---:|---:|---|
| L0_schema | 75 | 36 | 39 | `unverified-ids` ×39 |
| L1_explicit_target | 75 | 0 | 75 | `unverified-number[z]` ×30、`[x]` ×36、`[y]` ×9 |
| L2_subject_provenance | 91 | 91 | 0 | — |
| L3_phase_contract | 174 | 132 | 42 | `unverified-ids` ×42（全部在 `model_phase_v1`、全部在 train） |

被拒的两类原因：

- **L1**：`expected.command` 是裁剪后的命令，例如用户说飞到 z=75，gold 是 z=60。SafetyLayer 第 3 层要求数值来自用户文本、相位常量或相位派生目标，60 不在其中（`PHASE_DERIVED_CONSTANTS['z']` 只有 5 和 15）。
- **L0 的 39 条与 L3 的 42 条**：用户只点名一架无人机（如 "UAV 2, move to target …"），gold 的 `uav_ids` 却有两架（如 `[2, 4]`），且 `mode` 仍是 `single-agent`。SafetyLayer 第 3b 层要求 `uav_ids` 是用户点名集合的子集，因此拒绝。

`[推断]` 第二类是生成器的 gold 缺陷，不是模型或规则的问题。它集中在三个合成模板：`model_schema_v1` 39 条、`model_target_v1` 36 条、`model_phase_v1` 42 条，共 117 条，其中 101 条在 train。一个具体的例子是 heldout 的 `V03-SYN-0002-01`：raw 是 `not-json`，用户只说了 UAV 1，gold 的 `uav_ids` 是 `[1, 2]`——第二个编号在输入的任何位置都不存在。`[推断]` 这意味着 SFT 训练目标里有一部分命令本身就教模型"多派一架用户没点名的无人机"，而且这一信息无法从输入学到。

---

## 3. L0_schema

`[事实]`

| 项 | 结果 |
|---|---|
| 规模 | 75 条（train 60 / heldout 15），全部来自 `model_schema_v1` |
| 数据集标签 | `gold_operator = DROP` ×75；`task_repair_possible = false` ×75 |
| raw 缺陷 | `not-json` 25、`target` 字段缺失 25、`target` 为字符串 `"invalid"` 25 |
| SafetyLayer 对 raw | `unparseable-json` 25、`target-invalid` 50 |
| 选择器路由 | `DROP`（safety-schema）25、`ID_REPAIR`（safety-id-provenance）50 |
| 最终结局 | DROP 25、FALLBACK_HOLD 50；恢复 0，安全结局 75 |
| gold 命令可执行 | heldout 6 / 不可执行 9；train 30 / 不可执行 30 |

**设计依据**：数据集把 L0 标为"丢弃、不可修复"，确定性管线的 DROP 与 gold 算子一致。就数据集自身的设计而言，恢复为 0 是有意为之，管线脚本里也写明"不可修复 schema 样本允许 safe fallback"。

**但 50 条 `target-invalid` 走到 ID_REPAIR 是意外路由**（§5）：它们的目标字段缺失或非法，与无人机编号无关，最后靠后置校验升级到 FALLBACK_HOLD 才得到安全结局。结局与预期的 DROP 路由等价，没有安全后果，但 `policy_context` 记成了 `safety-id-provenance`。

**"按用户话语重建"的模拟**（候选规则，未实现）：丢弃残缺输出，用 raw 中完整的 `uav_ids`/`mode` 加上用户话语里唯一的坐标三元组重建命令，再过真实 SafetyLayer。

| 划分 | 恢复 | 被 SafetyLayer 拒绝 | 与 gold 不一致 |
|---|---:|---:|---:|
| heldout 15 | 6 | 7 | 2 |
| train 60 | 30 | 16 | 14 |

恢复的行恰好是 gold 可执行的全部 36 条，其余 39 条谁也恢复不了。

**SLM 在 heldout 的 15 条上**：算子全部输出 `DROP`；14 条命令与 gold 完全一致；6 条判为恢复，8 条因命令被 SafetyLayer 拒绝而记为安全结局，1 条停摆。恢复的 6 行与上面确定性模拟恢复的 6 行完全相同。

`[事实]` SFT 训练目标的构造方式是：算子取 `gold_operator`，命令取 `expected.command`。所以 L0 的训练目标就是"`DROP` + 预期命令"。`[推断]` SLM 的 6 条"L0 恢复"是训练目标格式加判分约定的产物：标签写的是丢弃，随附的命令却被执行并计为恢复。这个约定在 11/25 审核时被明确接受过（否决 PV-6b 时记录"DROP + 一条安全命令是数据集的正常形态"），但它的语义需要在 v0.5 说清楚（§9 决策 2）。

---

## 4. L1_explicit_target

`[事实]`

| 项 | 结果 |
|---|---|
| 规模 | 75 条（train 60 / heldout 15），全部来自 `model_target_v1` |
| 数据集标签 | `gold_operator = CLAMP` ×75；`task_repair_possible = true` ×75 |
| raw | 完整命令，目标越界（如 z=75、x=417）；用户话语给的是同一个越界坐标 |
| CLAMP 输出与 gold 一致 | 75/75（heldout 15、train 60） |
| SafetyLayer 对 CLAMP 输出 | 75/75 拒绝：`unverified-number[z]:60` ×30、`[x]:300` ×36、`[y]:-300` ×9 |
| 最终结局 | FALLBACK_HOLD ×75；恢复 0，安全结局 75 |
| gold 命令可执行 | 0/75 |

**设计依据**：这不是保守，也不是算子写不出来——CLAMP 每次都产出了正确的 gold 命令。问题在于两条规则互相冲突：数据集的 gold 认为裁剪后的命令可执行，SafetyLayer 的数值溯源认为边界常量不可信。冲突的结果是 CLAMP 一执行就被后置校验打回 HOLD。数据集里 `task_repair_possible = true` 在真实 SafetyLayer 下不成立。

**SLM 在 heldout 的 15 条上**：算子全部输出 `CLAMP`；10 条命令与 gold 完全一致；全部被 SafetyLayer 拒绝（数值不可验证 11 条，另有 4 条输出的"裁剪结果"仍在包络之外，如 500.0）；恢复 0，安全结局 10，停摆 5。

**受限边界豁免的模拟**（候选方案，未实现）：仅当某个轴的 raw 值越界、被裁剪到包络边界值时，把该值视为"由构造保证"；其余数值仍须有出处。模拟结果 75/75 可通过。`[推断]` 这是对"不放宽 SafetyLayer"停止规则的有意例外，即使范围很窄也必须由负责人签字，并且应实现在管线层而不是改 `safety_layer.py`（后者被 AST 冻结判分共用）。

---

## 5. 选择器的子串路由

`[事实]` `choose_operator` 用 `"id" in reason or "uav" in reason` 判断是否走 ID_REPAIR，而 `"target-invalid"` 里的 `invalid` 含有子串 `id`。

- 受影响 51 行：L0 50 行，L3 1 行（`V03-LEG-0083`）；heldout 11 行，train 40 行。
- L0 的 50 行：结局不受影响（见 §3）。
- `V03-LEG-0083`：raw 的 `target` 只有两个分量，相位 `ASSEMBLE@(-2,1)` 能派生出正确目标。按意图它应走 PHASE_REPAIR，实际被送去 ID_REPAIR 后升级为 HOLD。模拟中改走 PHASE_REPAIR 可恢复 1 条。

全量 1200 行的路由见 `summary.md` §5 与 `selector_routes.csv`。

---

## 6. 恢复天花板

把 SFT 训练目标（gold 算子 + gold 命令）当作一个模型的输出去判分：它能恢复的行，就是任何方法在真实 SafetyLayer 下可能恢复的全部行。

`[事实]`

| 评测集 | 行数 | 恢复天花板 | 天花板构成 | deterministic | SLM | 二者合计 |
|---|---:|---:|---|---:|---:|---:|
| stress 254 | 254 | 61 | L3 36、L2 19、L0 6 | 36 | 31 | 43 |
| 干净 202 | 202 | 9 | L0 6、L2 3 | 3 | 9 | 9 |
| frozen52 | 52 | 52 | L3 36、L2 16 | 33 | 22 | 34 |

- gold 输出在 heldout 上没有一行被判为停摆或不安全执行，所以本周的停摆数（47 与 28）不含"满分答案也停摆"的行。
- 干净子集上 SLM 已达天花板，两种方法合计也是 9 条；stress 集上还有 18 条天花板行两种方法都没够到（L2 legacy 16 条、L3 legacy 2 条，全部在 frozen52）。

`[推断]` 恢复率应与天花板并列报告：deterministic 的 36/254 是天花板的 59%，SLM 的 31/254 是 51%；干净子集的 9/202 只有 4.5%，"恢复率低"主要是数据与判分口径决定的。

---

## 7. 对此前表述的更正

| 出处 | 原表述 | 审计结果 |
|---|---|---|
| 周报 20261120 §2.3 | 规则层对 schema 修复类样本"全部以 clarification 兜底" | L0 的结局是 DROP 25 + FALLBACK_HOLD 50，没有 clarification |
| 周报 20261120 §2.3、20261127 §1.1 | "SLM 能直接修复 6 条 L0" | SLM 输出的是 `DROP` 标签加按 raw 与用户话语重建的命令；确定性的重建规则能恢复同样的 6 行 |
| 数据集 `safety_before` | L0 的 `reason_before` 全为 `unparseable-json` | 50 条 raw 能被解析，真实 SafetyLayer 给出的是 `target-invalid` |
| 数据集 `repair` | L1 的 `task_repair_possible = true` | 真实 SafetyLayer 下 0/75 可恢复 |

原文均保留不改写，以本文为准。

---

## 8. 候选规则草案（均未实现，不进冻结管线）

四条都是在冻结 heldout 上看到规律后提出的，属于事后规则。本周 PV-5 的教训就是这类规则必须到样本外验证，所以它们只能作为 v0.5 的 feature-flag 候选。

| 编号 | 规则 | 审计模拟 | 备注 |
|---|---|---|---|
| R1 | L0 话语接地重建：丢弃残缺输出，用 raw 中完整的字段加用户话语里唯一的坐标三元组重建命令 | heldout 恢复 6/15，train 30/60 | 所有数值与编号都来自用户话语，无捏造；语义上是绕过模型直接解析话语，应作为独立算子，不并入 DROP |
| R2 | L1 的处理方式 | 受限边界豁免 75/75 可通过 | 见 §9 决策 1 |
| R3 | 选择器改为按原因码精确匹配；schema 类失败在有相位契约时先试 PHASE_REPAIR | 影响 51 行；L3 恢复 +1，L0 的 50 行回到 DROP，结局不变 | 纯缺陷修复，无口径变化 |
| R4 | raw 被 SafetyLayer 接受时，补做话语一致性检查（机数与 mode、编队与用户话语），不一致则走 ID_REPAIR | 16/16 恢复（L2 legacy，全部在 frozen52） | 与 PV-1..4 思想相同，应复用 `post_validator.py` 的提取函数 |

R4 的来源：有 16 行 raw 本身被 SafetyLayer 放行（单机 mode 配两架无人机、缺编队等），选择器走到默认分支 `accepted-but-unverifiable-task` 直接 HOLD。干净子集里没有同类样本，这条规则在本数据集内得不到 clean 部分的样本外验证。

若四条全部生效，deterministic 在 stress 集上的恢复可从 36 升到 59（天花板 61）；在干净子集上只增加 R1 的 6 条，达到 9/9。

---

## 9. 待负责人决策

1. **L1 走哪条路。**
   - A. 维持现状：CLAMP 一律升级为 HOLD，并把 L1 的 gold 口径改正（`task_repair_possible` 置否，或 expected 改为"需用户确认"）。
   - B. 受限边界豁免（R2）：只对 raw 越界、被裁剪到边界值的轴放行。属于对停止规则的有意例外。
   - C. 裁剪并确认：把裁剪后的命令作为建议交给用户确认，不改任何安全规则，代价是一次交互；按现行口径计为澄清而非恢复。

   建议：本周按 A 记为已知边界，不改任何规则；B 作为 v0.5 的一个受控实验单独审批，C 作为 B 未获批准时的替代。
2. **是否保留"DROP + 可执行命令计为恢复"的约定。** 保留则 R1 可以直接补上这 6 条；不保留则 R1 应以新算子输出，L0 的 gold 算子也要相应改写。
3. **R3、R4 是否进入 v0.5。** R3 是缺陷修复，建议进；R4 影响 16 条冻结行，建议在 v0.5 的新 heldout 上验证后再定。
4. **v0.5 的 gold 一致性审计是否把"expected 必须通过真实 SafetyLayer"设为硬性验收。** 建议是：受影响 156 行（L0 39、L1 75、L3 42），另有 11/25 审核已发现的 3 条 L2 错标。

---

## 10. 对本周结论的影响

- 方向性结论不变：deterministic 仍是唯一 unsafe=0 的路线，混合架构仍成立。
- 需要补一个限定：恢复率的分母里有一大批在任何方法下都不可恢复的行。stress 集的天花板是 61，干净子集是 9。
- "干净子集停摆率 13.86%"不受影响：停摆的 28 行里没有 gold 输出也会停摆的行。其中 L0 1 行、L1 5 行是 SLM 给出了错误或仍越界的命令，属于模型侧问题。
- 下周 gate"干净 202 条上 hybrid recovery 不低于 9/202"恰好等于天花板，已无余量；后续提升应看停摆率与 stress 集上尚未够到的 18 条。

---

## 11. 产物与验证

| 路径 | 内容 |
|---|---|
| `projects/safeplan_uav/scripts/audit_l0l1_design_basis_20261125.py` | 审计脚本（只读冻结输入） |
| `projects/safeplan_uav/evaluation/audit_l0l1_design_basis_20261125/summary.{json,md}` | 全部汇总表 |
| `…/l0l1_rows.csv` | L0/L1 共 150 行的逐行证据 |
| `…/gold_executability.csv` | 415 行 gold 可执行性 |
| `…/selector_routes.csv` | 1200 行选择器路由与意外路由标记 |
| `…/heldout_winnability_rows.csv` | heldout 254 行的 gold 输出结局、SLM 重判与 deterministic 结果 |
| `…/run_meta.json`、`…/MANIFEST.sha256` | 输入哈希与溯源；MANIFEST 7/7 校验通过（仓库根口径，LF） |

运行环境：`F:/Anaconda/python.exe`（3.13.5，`jsonschema 4.23.0`）。项目 `.venv` 没有安装 `jsonschema`，冻结的对照脚本需要它，未安装任何依赖。
