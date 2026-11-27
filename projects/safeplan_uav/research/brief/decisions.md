# 决策日志（SafePlan-UAV ADR）

> 每次 claim 状态变更、口径变更、实验停止、换刊、归档删除候选，追加一条。格式：日期 / 状态 / 背景 / 决定 / 证据 / 影响。

## SP-ADR-0001：冻结 SafePlan 独立论文边界与 Claim Registry

- 日期：2026-11-20
- 状态：accepted
- 背景：11/13 方向 memo 将主线定为 SafePlan-UAV；原 `research/` 只登记 AST A–D；11/16–11/20 的 SafePlan 结果未进入证据链。
- 决定：SafePlan 作为独立论文工作区 `research_safeplan/`；登记 E1/E2/F/G1/G2/H 六条 claim，初始状态均为 `proposed`；`research/` 保留 AST A–D，不共用 claim/evidence/数字。
- 证据：`projects/safeplan_uav/docs/方向选择memo_20261113.md`；`projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`；`projects/safeplan_uav/research/brief/claims.json`。
- 影响：后续 S1–S5 只在本目录推进；旧 `research/` 的 SafePlan 补丁与备份保留。

## SP-ADR-0002：双日期口径（nominal_work_date vs created_utc）

- 日期：2026-11-20
- 状态：accepted
- 背景：本周任务按名义日期 11/16–11/20 组织，但实际 `created_utc` 多为 2026-11-16。
- 决定：所有 SafePlan evidence 同时记录 `nominal_work_date` 与 `created_utc`；正文不得把计划日写成实际完成日。
- 证据：三方法 `run_meta.json`（nominal 2026-11-20 / created 2026-11-16T06:20:17Z）；数据集 mtime。
- 影响：周报/论文时间表述必须区分名义计划日与实际执行日。

## SP-ADR-0003：评估边界 254 stress / 202 clean（proposed）

- 日期：2026-11-20
- 状态：proposed（待 S4）
- 背景：254 条中 52 条 `final_eval_exclusion=true`，却进入 11/19–11/20 评估；这 52 条贡献 deterministic 33/36 recovery、SLM 22/31 recovery、全部 11 条 SLM unsafe。
- 决定：主分析用 clean 202；254 仅作 stress set；推断单元用 84 组（clean 58 组）。
- 证据：三方法 `summary.json` 的 `final_eval_exclusion_sensitivity`；`projects/safeplan_uav/research/analysis/audit_20261120.md` §数字核对。
- 影响：76.38%/14.17%/4.33% 不得作 clean 头条；写作必须并列 clean 与 stress。
- 状态说明（2026-11-19 补）：本条 proposed 内容已被 SP-ADR-0007（clean 202 为主分析、84/58 组）与 SP-ADR-0008（边界批准）实质确认；保留 proposed 状态作为历史记录，不再单独推进。

## SP-ADR-0004：3v3 退役为负对照（proposed）

- 日期：2026-11-20
- 状态：proposed（待 S4）
- 背景：3v3 随机化 + 3 seeds × 200 training，50 eval/seed；full-capture 0/150、partial 35/150。
- 决定：3v3 退役为主线，保留为 H 的负对照；旧 `research/experiments/experiments.json` E15 的 `not-integrated` 标为 stale。
- 证据：`projects/safeplan_uav/docs/3v3随机化3seeds_20261120.md`；`projects/safeplan_uav/results/game_3v3_randomized_3seeds_20261120/`；audit。
- 影响：不再扩 seed；不写“3v3 已验证/零捕获事件”；依赖从 3v3 改为编队/3D 接口。
- 状态说明（2026-11-19 补）：本条 proposed 内容已被 SP-ADR-0007（H → boundary 负对照）与 SP-ADR-0008（用户批准）实质确认；保留 proposed 状态作为历史记录。

## SP-ADR-0005：v0.4 prompt 去字段与重训（proposed）

- 日期：2026-11-20
- 状态：proposed（待 S4）
- 背景：`task_type` 对 4/5 取值完全决定 gold operator；现有 full 模型推理时依赖字段；v0.4 重训去掉字段后同模板 fresh heldout 未检测到损失。
- 决定：v0.4 训练时移除 `task_type`/`scenario_family`，`task_id`/`session_id` 去前缀；现有 11/19 adapter 保留字段。
- 证据：`projects/safeplan_uav/docs/Qwen05B提示字段消融_20261120.md`；`projects/safeplan_uav/docs/v0.4提示去字段重训与新heldout_20261120.md`；audit。
- 影响：G1 可写“现有模型依赖字段”；G2 只能写同模板 fresh smoke，需 template-disjoint/人工 heldout + 多 seed。
- 状态说明（2026-11-19 补）：本条 proposed 内容已被 SP-ADR-0007（G1 → supported 窄；G2 → boundary）与 SP-ADR-0008（用户批准）实质确认；G1 的例外依据见 brief §7。保留 proposed 状态作为历史记录。

## SP-ADR-0006：E1/E2 拆分与 full 1200 oracle 披露（proposed；已被 0007/0008 覆盖）

- 日期：2026-11-20
- 状态：proposed（待 S4）→ **已被 SP-ADR-0007/0008 覆盖**：E1 定为 boundary，且表述规则以 0008 为准——不使用"oracle-free"作为肯定结论，统一写"clean 202 上 task-judge 未触发；尚未进行 gate-disabled 验证"。本条保留为历史记录。
- 背景：full 1200 的 0 unsafe 含 3 条读取 expected 的 task-judge escalation；heldout/clean 触发 0。
- 决定（历史稿）：E1 只写 clean 202 oracle-free；E2 写 full 1200 含 oracle 的边界；不把 full 1200 的 0 写成 oracle-free。
- 证据：`projects/safeplan_uav/research/analysis/audit_20261120.md`；pipeline summary。
- 影响：S4 可考虑 E1 supported/boundary、E2 boundary；禁止全文写“pipeline 完全不使用 expected”。（实际 S4 结果见 0007/0008。）

## SP-ADR-0007：S4 Claim Gate（2026-11-20）

- 日期：2026-11-20
- 状态：accepted（基于 `projects/safeplan_uav/research/analysis/audit_20261120_rerun.md`；最终投稿措辞仍由人审）
- 背景：E1/E2/F/G1/G2/H 均完成第二轮审计；E1 的 oracle-free 仍缺 gate-off 运行，G2 仍是同模板 fresh、单 seed，F 的 11 unsafe 只来自 1 模板，H 只有 3 seeds 描述性。
- 决定：
  - **E1 → boundary**：clean 202 计数可写，但“oracle-free”需 gate-off 或明确“该门未触发”；
  - **E2 → boundary**：full 1200 的 0 含 3 条 oracle task-judge；
  - **F → boundary**：stress-set 失败机制，不能写可部署/加兜底即 safe；
  - **G1 → supported（窄）**：现有 full adapter 推理时依赖字段；不外推到“字段对任务必要”；
  - **G2 → boundary**：同模板 fresh smoke，不能与 76.38% 比较；
  - **H → boundary（负对照）**：3 seeds 描述性，不写零捕获事件/已验证。
- 证据：`projects/safeplan_uav/research/analysis/audit_20261120_rerun.md`；`projects/safeplan_uav/research/evidence/evidence_ledger.jsonl`。
- 影响：S5 只能按上述状态写 Methods/Experiments；E2/F/G2/H 的禁用句式必须同时进 Limitations；E1 如需升级 supported，先补 gate-off 运行或人工接受“0 触发”限定。

## SP-ADR-0008：S0–S5 批准与阶段性冻结（用户 gate）

- 日期：2026-11-19（实际批准日；nominal_work_date 2026-11-20）
- 状态：accepted
- 背景：S0–S5 已执行完毕；用户基于审计汇总批准研究结论边界，但**尚未独立检查仓库文件**；S5 定为“正文初稿完成，待独立验证”。
- 决定（四项）：
  1. **E1 保持 boundary**：不以 task-judge 零触发替代 gate-disabled 实验。正文可报告 clean 202 的 202/202 safe、0 unsafe、3 recovery、task-judge 触发 0 次、已检查代码路径下未观察到 oracle escalation；不得得出系统级 oracle-free 结论。
  2. **G1 接受 narrow supported**：仅支持“当前 full adapter 对字段的经验性依赖”；禁止外推为“任务本质上需要这些字段”或“所有 adapter 均存在相同依赖”。
  3. **E2/F/G2/H 全部保持 boundary**：保留负面结果、适用范围与统计局限，不通过文字修改提高 claim 等级。
  4. **临时文件清理暂不授权**：保留备份、Zotero 副本（`projects/safeplan_uav/research/papers/_tmp/`）与 `.mimosa/`。
- 证据：`projects/safeplan_uav/research/analysis/audit_20261120_rerun.md`；本轮对话批准记录（2026-11-19）。
- 影响：S0–S5 内容工作阶段性冻结，保留 1 supported（窄）/ 5 boundary；停止扩写 Methods/Experiments；下一步优先做跨工作区验证器与 provenance，再考虑 gate-disabled、semantic post-validator、template-disjoint 等补充实验。
- 备注：MANIFEST 校验通过不等于历史运行可复现；缺失的 git commit、环境版本、adapter hash 与运行时快照仍是 provenance 限制，不能被新生成的 MANIFEST 消除。

## SP-ADR-0009：历史 MANIFEST 重建与最终冻结状态（文档一致性修订）

- 日期：2026-11-19
- 状态：accepted
- 背景：用户复核 decisions/brief 后指出三处一致性问题（E1 oracle-free 表述、G1 supported 例外依据、ADR-0003–0006 状态悬置）；同时要求记录历史 MANIFEST 重建事实。
- 决定：
  1. **E1 表述统一**（以 SP-ADR-0008 为准）：“clean 202 上 task-judge 未触发；尚未进行 gate-disabled 验证”；不使用 oracle-free 作为肯定结论，不推导系统级 oracle-free。brief §2/§3/§4 已同步。
  2. **G1 例外显式化**：brief 新增 §7，记录 narrow supported 的范围限定例外（单 adapter/单 dev、配对 McNemar、主张极窄、升级条件），不作为其他 claim 先例。
  3. **ADR-0003–0006**：保留 proposed 历史记录，补“已被 0007/0008 覆盖/实质确认”的状态说明，不再单独推进。
  4. **历史 MANIFEST 重建事实**：`results/quant_3seeds_server_20261027`、`results/p04_sim_A`、`results/3d_paper_10seeds` 三个目录的 `MANIFEST.sha256` 于 2026-11-19 依据**当前文件状态**重新生成为标准两列 LF 格式（排除 `.mimosa/`），作为当前校验基线；**这不是恢复原始历史运行快照**。原三列 BSD 格式清单的保留情况：`3d_paper_10seeds` 的原件已从 git HEAD 恢复为 `MANIFEST.sha256.orig_20261116`；另两个目录的原件在重建时被原地覆盖且未入 git，**无法恢复**，其 `.orig_20261116` 文件改为如实说明该事实的注释文件。重建未改动任何结果文件内容。
  5. **状态表述**：S0–S5 内容冻结；跨工作区自动一致性检查通过；**独立实验复现与投稿前人工终审尚未完成**。自动校验通过不得写成“全部研究证据已独立复现”。
- 证据：`scripts/validate_research_artifacts.py --root research` / `--root projects/safeplan_uav/research` 输出；三个目录的 `.orig_*` 历史清单。
- 影响：文档一致性修订完成；不重开 S4、不扩写 S5；补充实验（gate-disabled、semantic post-validator、template-disjoint）仍按 SP-ADR-0008 顺序排在验证器与 provenance 之后。

## SP-ADR-0010：工作区归位到 projects/safeplan_uav（布局迁移，不改证据）

- 日期：2026-11-27
- 状态：accepted（负责人批准执行平台重构的阶段 3a）
- 背景：仓库正在重规划为多课题的实验平台，每个课题自成一个实验根（`docs/platform/01_目录与项目布局.md`）。本线的内容此前散在仓库根的 `research_safeplan/`、`datasets/`、`evaluation/`、`results/`、`scripts/`、`tests/`、`docs/`。冻结是靠路径维系的：`.gitattributes` 的换行规则、MANIFEST、证据台账的 `source`、外部资产声明、验证器常量都写死了位置，所以移动文件必须同时证明证据没有变。负责人的决定（2026-11-27）：按映射表执行；AST 线的归位推迟到 E23 pass-2 之后；冻结标签 `frozen/safeplan-s0s5-20261119` 保留；本轮不给服务器做备份。
- 决定：
  1. **迁移**：439 个被跟踪的文件按 `docs/overview/migrations/stage3a_safeplan.map.json` 迁入 `projects/safeplan_uav/`（datasets 34、docs 30、evaluation 75、research 27、results 243、scripts 26、tests 4），用 `git mv`，保留历史。
  2. **冻结证据一个字节不动**。清单覆盖的文件、26 个冻结脚本、全部 `run_meta.json`、`config_snapshot.json` 与日志逐字节保持。项目目录沿用仓库根的目录名，脚本里的 `ROOT = Path(__file__).resolve().parents[1]` 因而仍指向本项目的数据；6 份跨目录清单（43 个条目）的条目恰好是"相对于项目目录"，同样未改。
  3. **清单基准的判定规则**：清单所在目录 → 项目目录 → 仓库根，由条目实际存在的位置决定。验证器、`tools/manifest_eol_audit.py`、`tools/path_map.py` 用同一规则。结果目录里的清单是第一类，本线的 6 份跨目录清单是第二类。
  4. **登记类文件做可逆的路径替换**，路径从仓库根写起：证据台账的 `source`（22 行中 17 行）、claim–证据矩阵（23 行中 17 行）、实验台账的 `code` 与 `evidence_path`（109 行中 17 行）、AST 实验台账 E15 的 `evidence_path`（1 行）、外部资产声明（5 行）、工作区索引（3 行）。逐行核对过：这些行只差映射表能解释的路径。
  5. **验证器改读本工作区自带的 `workspace.json`**。新增 `projects/safeplan_uav/research/workspace.json`，承载登记表命名空间、数字源、额外清单、禁用措辞、稿件文件名模式；验证器里不再有本工作区专用的常量。额外清单由 4 份增至 6 份（加入 11-25 的两份审计清单），受校验的清单共 10 份。两个工作区的验证结果与归位前相同（本线 OK、15 条警告；AST 线 OK、8 条警告）。
  6. **文档里的路径引用机械替换**；"路径名本身就是所记事实"的句子保留原文，由本条说明解析方式：
     - SP-ADR-0001"决定"里的工作区名 `research_safeplan/`；
     - `research/README.md` 与 `research/brief/research_brief.md` 里 2026-11-20 的迁移说明（各补了一条 2026-11-27 的说明，给出当前位置）；
     - `docs/11月27日工作记录_20261127.md` 里按当时的 root 名记录的验证器结果表。

     以上旧路径一律用 `python tools/path_map.py resolve docs/overview/migrations/stage3a_safeplan.map.json <旧路径>` 换算。另有 2 个相对链接、1 个 Windows 绝对路径、`docs/RUN_META.md` 与根 `README.md` 里的 4 条命令由人工改到现在可用的形式。
  7. **历史 `run_meta.json` 不改**：其中的路径是运行当时的写法（当时相对于仓库根，现在读作相对于项目目录）。带日期的记录里 `python projects/safeplan_uav/scripts/x.py` 形式的命令是机械替换的结果，现在重跑要写成 `python tools/run.py safeplan_uav scripts/x.py`。
  8. **重冻结**：本次迁移不重开 S4、不改任何 claim 的状态。归位后的状态即新的冻结基线，验证记录在 `docs/overview/baseline/verification_stage3a_20261127.txt`。
- 证据：`docs/overview/migrations/stage3a_safeplan.map.json`（映射表）、`stage3a_safeplan.plan.md`（逐文件计划）、`stage3a_safeplan.hand_edited.json`（手工编辑过的文件）、`stage3a_safeplan.rewrite_log*.txt`（改写日志）；`python tools/path_map.py verify … --baseline 2ef9a8f` 零问题；`tools/manifest_eol_audit.py --root . --verify` 零失败；测试 157 passed / 1 skipped。
- 影响：本线的入口变为 `projects/safeplan_uav/README.md`。服务器上的仓库与主工作区尚未采用这个布局，落地步骤见 `docs/platform/08_同步runbook.md`；主工作区里有 145 个不入库文件留在旧目录，合并后要按 `python tools/path_map.py leftovers …` 的清单搬到位。验证时误以 `--help` 试跑了两个不带参数的脚本，它们重写了 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/` 与 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/` 各 5 个文件：数据文件重算后逐字节相同，`run_meta.json` 与 `MANIFEST.sha256` 已从 git 恢复，恢复后与归位前的提交逐字节一致。这两个脚本及其余 8 个不带参数的脚本不得直接运行，名单见 `projects/safeplan_uav/scripts/README.md`。
