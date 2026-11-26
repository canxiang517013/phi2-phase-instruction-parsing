# E21 近重复审查表 v1.2.1（30 组 = 每族 2 Phase + 1 Basic × 10 族；e21_v2.1）

- AI 初筛列为生成侧自筛（PASS*/REVIEW* 待证据），**不构成**人工门通过；
- Phase 组与 Basic 组分别给出按层初筛理由（R3 修正：理由对应实际样本）；
- 每组附唯一骨架 top-3 训练近邻（含训练行 ID、完整输入/输出、相似度、rank）；
- 两位真实审查人逐组独立判定（PASS/REVIEW/FAIL）并签注后方可通过近重复门；
- v1 审查表与 S4 预审裁决针对 v1 数据，随 v1 一并归档，不迁移结论。

## 披露（正式 540 条评测前冻结）

- **E21-PD-04 / diamond 覆盖偏离**：The preregistered diamond formation was found to be outside the frozen command contract and was removed before the official held-out evaluation. The resulting dataset evaluates only contract-valid formations. This constitutes a documented coverage deviation rather than evidence about model behavior on the diamond formation.
- **E21-PD-04 / 第二次版本修复**：v2→v2.1 为第二次版本修复（gold 契约修正），超出原协议 v1→v2 单次修复路径，已作为有限 S5 偏离提交确认。
- **F07-P01 预览披露**：在正式 540 条评测之前，执行了 F07-P01 单例端到端冒烟测试，并查看其 primary_ok=True 结果。该结果未用于选择模型、调整提示、修改 gold 或改变数据集。正式评测前冻结此披露记录；F07-P01 保留于完整评测，不因表现好坏选择性删除；最终报告将增加排除该已暴露案例的敏感性结果。
- **Gold 可判性依据**：Gold 的独立可判性通过合同与冻结输入证明（gen_testset.phase_target 冻结实现 + basic_240 exact-match 约定），不通过模型恰好输出与 Gold 相同来证明。

## 组 01 ｜ F01 ｜ 层=Phase（5 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（新动词 rally + 组名词 Element；ASSEMBLE 契约：二维集合点→[x,y,5]；机数覆盖 5/6/2/3/4；训练近邻为队形句式，任务结构不同；待双人工复核）
- held-out 话语: Element 1, 2, 4, 5 and 6, rally at (-28, 8).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 4, 5, 6], "target": [-28.0, 8.0, 5.0]}
- phase_label: ASSEMBLE@(-28,8)
- 训练近邻 1（T097, 相似度 0.697）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 2（T016, 相似度 0.673）: UAV 1, 3, 4, 5, form wedge at (-26, -13, 10). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 4, 5], "target": [-26.0, -13.0, 10.0]}
- 训练近邻 3（T015, 相似度 0.673）: UAV 2, 3, 4, 5, form triangle at (4, -23, 18). ｜ output: {"mode": "swarm", "formation": "triangle", "uav_ids": [2, 3, 4, 5], "target": [4.0, -23.0, 18.0]}
## 组 02 ｜ F01 ｜ 层=Phase（6 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（新动词 rally + 组名词 Element；ASSEMBLE 契约：二维集合点→[x,y,5]；机数覆盖 5/6/2/3/4；训练近邻为队形句式，任务结构不同；待双人工复核）
- held-out 话语: Element 1, 2, 3, 4, 5 and 6, rally at (14, 2).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4, 5, 6], "target": [14.0, 2.0, 5.0]}
- phase_label: ASSEMBLE@(14,2)
- 训练近邻 1（T015, 相似度 0.678）: UAV 2, 3, 4, 5, form triangle at (4, -23, 18). ｜ output: {"mode": "swarm", "formation": "triangle", "uav_ids": [2, 3, 4, 5], "target": [4.0, -23.0, 18.0]}
- 训练近邻 2（T016, 相似度 0.661）: UAV 1, 3, 4, 5, form wedge at (-26, -13, 10). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 4, 5], "target": [-26.0, -13.0, 10.0]}
- 训练近邻 3（T097, 相似度 0.649）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
## 组 03 ｜ F01 ｜ 层=Basic（3 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（glide to 新动词 + 显式机号坐标；exact 判据；formation=free；待双人工复核）
- held-out 话语: Element 2, 3 and 5, glide to (-20.5, -0.4, 27.1).
- held-out gold: {"mode": "swarm", "formation": "free", "uav_ids": [2, 3, 5], "target": [-20.5, -0.4, 27.1]}
- 训练近邻 1（T010, 相似度 0.747）: UAV 1, 2, 3, form grid at (-16, 25, 15). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3], "target": [-16.0, 25.0, 15.0]}
- 训练近邻 2（T099, 相似度 0.747）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
- 训练近邻 3（T021, 相似度 0.720）: UAV 1, 3, 5, form wedge at (24, -7.5, 21). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 5], "target": [24.0, -7.5, 21.0]}
## 组 04 ｜ F02 ｜ 层=Phase（6 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（新动词 converge on；ASSEMBLE 契约同上；训练近邻为 circle/wedge 队形与单机 move；待双人工复核）
- held-out 话语: Flight 1, 2, 3, 4, 5 and 6, converge on (-38, -10).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4, 5, 6], "target": [-38.0, -10.0, 5.0]}
- phase_label: ASSEMBLE@(-38,-10)
- 训练近邻 1（T016, 相似度 0.650）: UAV 1, 3, 4, 5, form wedge at (-26, -13, 10). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 4, 5], "target": [-26.0, -13.0, 10.0]}
- 训练近邻 2（T097, 相似度 0.621）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 3（T030, 相似度 0.607）: UAV 1 and 2 and 3 and 5, line formation, target (8, -21.5, 18). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 5], "target": [8.0, -21.5, 18.0]}
## 组 05 ｜ F02 ｜ 层=Phase（2 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（新动词 converge on；ASSEMBLE 契约同上；训练近邻为 circle/wedge 队形与单机 move；待双人工复核）
- held-out 话语: Flight 2 and 4, converge on (34, -6).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [2, 4], "target": [34.0, -6.0, 5.0]}
- phase_label: ASSEMBLE@(34,-6)
- 训练近邻 1（T039, 相似度 0.634）: UAV 1 and 2, circle formation, target (-23, 1, 10). ｜ output: {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2], "target": [-23.0, 1.0, 10.0]}
- 训练近邻 2（T079, 相似度 0.632）: UAV 5, move to (27, -15, 25). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, -15.0, 25.0]}
- 训练近邻 3（T101, 相似度 0.626）: UAV 1 and 3, line formation, target (-21.5, -5, 14). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 3], "target": [-21.5, -5.0, 14.0]}
## 组 06 ｜ F02 ｜ 层=Basic（3 机） ｜ AI 初筛=REVIEW*
- AI 初筛全文: REVIEW*（cruise to 与训练 travel/fly to 移动框架接近；formation=free；待双人工复核）
- held-out 话语: Flight 1, 4 and 5, cruise to (27.9, -30.4, 5.1).
- held-out gold: {"mode": "swarm", "formation": "free", "uav_ids": [1, 4, 5], "target": [27.9, -30.4, 5.1]}
- 训练近邻 1（T099, 相似度 0.747）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
- 训练近邻 2（T042, 相似度 0.733）: UAV 1, 2, 3, form circle at (25, 0, 23.5). ｜ output: {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3], "target": [25.0, 0.0, 23.5]}
- 训练近邻 3（T010, 相似度 0.727）: UAV 1, 2, 3, form grid at (-16, 25, 15). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3], "target": [-16.0, 25.0, 15.0]}
## 组 07 ｜ F03 ｜ 层=Phase（2 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（新动词 loiter over；HOLD 契约：三维 payload→单点悬停目标；训练近邻为队形/单机 navigate；待双人工复核）
- held-out 话语: Wing 3 and 5, loiter over (-22, 33, 11).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [3, 5], "target": [-22.0, 33.0, 11.0]}
- phase_label: HOLD@(-22,33,11)
- 训练近邻 1（T101, 相似度 0.706）: UAV 1 and 3, line formation, target (-21.5, -5, 14). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 3], "target": [-21.5, -5.0, 14.0]}
- 训练近邻 2（T090, 相似度 0.699）: UAV 2, navigate to (26, 10, 6). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [26.0, 10.0, 6.0]}
- 训练近邻 3（T039, 相似度 0.692）: UAV 1 and 2, circle formation, target (-23, 1, 10). ｜ output: {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2], "target": [-23.0, 1.0, 10.0]}
## 组 08 ｜ F03 ｜ 层=Phase（5 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（新动词 loiter over；HOLD 契约：三维 payload→单点悬停目标；训练近邻为队形/单机 navigate；待双人工复核）
- held-out 话语: Wing 1, 2, 3, 4 and 6, loiter over (7, 42, 11).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4, 6], "target": [7.0, 42.0, 11.0]}
- phase_label: HOLD@(7,42,11)
- 训练近邻 1（T030, 相似度 0.692）: UAV 1 and 2 and 3 and 5, line formation, target (8, -21.5, 18). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 5], "target": [8.0, -21.5, 18.0]}
- 训练近邻 2（T097, 相似度 0.684）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 3（T099, 相似度 0.679）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
## 组 09 ｜ F03 ｜ 层=Basic（1 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（remain at 新动词 + 显式坐标；单机 free；待双人工复核）
- held-out 话语: Wing 2, remain at (34.7, 20.9, 30.8).
- held-out gold: {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [34.7, 20.9, 30.8]}
- 训练近邻 1（T075, 相似度 0.783）: UAV 5, head to (27, 5, 1). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, 5.0, 1.0]}
- 训练近邻 2（T076, 相似度 0.761）: UAV 5, travel to (19, -3, 17.5). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [19.0, -3.0, 17.5]}
- 训练近邻 3（T077, 相似度 0.757）: Drone 2, proceed to (-29, -2, 4). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-29.0, -2.0, 4.0]}
## 组 10 ｜ F04 ｜ 层=Phase（3 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（Cohort of UAV 消除机号歧义；station at 新动词；HOLD 契约三维 payload；训练近邻为队形句式；待双人工复核）
- held-out 话语: Cohort of UAV 1, 2 and 3, station at (-16, 25, 6).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3], "target": [-16.0, 25.0, 6.0]}
- phase_label: HOLD@(-16,25,6)
- 训练近邻 1（T003, 相似度 0.748）: UAV 1 and 4 and 5, line formation, target (10, 11, 4). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 4, 5], "target": [10.0, 11.0, 4.0]}
- 训练近邻 2（T109, 相似度 0.748）: UAV 1 and 3 and 4, grid formation, target (30.5, -10, 16). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 3, 4], "target": [30.5, -10.0, 16.0]}
- 训练近邻 3（T099, 相似度 0.748）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
## 组 11 ｜ F04 ｜ 层=Phase（5 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（Cohort of UAV 消除机号歧义；station at 新动词；HOLD 契约三维 payload；训练近邻为队形句式；待双人工复核）
- held-out 话语: Cohort of UAV 1, 2, 3, 4 and 6, station at (3, -43, 6).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4, 6], "target": [3.0, -43.0, 6.0]}
- phase_label: HOLD@(3,-43,6)
- 训练近邻 1（T097, 相似度 0.754）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 2（T030, 相似度 0.738）: UAV 1 and 2 and 3 and 5, line formation, target (8, -21.5, 18). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 5], "target": [8.0, -21.5, 18.0]}
- 训练近邻 3（T043, 相似度 0.738）: UAV 2 and 3 and 4 and 5, grid formation, target (-13, -25, 2). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [2, 3, 4, 5], "target": [-13.0, -25.0, 2.0]}
## 组 12 ｜ F04 ｜ 层=Basic（3 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（wait at 新动词消降落歧义；Cohort of UAV 显式机号；待双人工复核）
- held-out 话语: Cohort of UAV 1, 3 and 6, wait at (35.3, -3.5, 16.8).
- held-out gold: {"mode": "swarm", "formation": "free", "uav_ids": [1, 3, 6], "target": [35.3, -3.5, 16.8]}
- 训练近邻 1（T010, 相似度 0.750）: UAV 1, 2, 3, form grid at (-16, 25, 15). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3], "target": [-16.0, 25.0, 15.0]}
- 训练近邻 2（T099, 相似度 0.750）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
- 训练近邻 3（T021, 相似度 0.743）: UAV 1, 3, 5, form wedge at (24, -7.5, 21). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 5], "target": [24.0, -7.5, 21.0]}
## 组 13 ｜ F05 ｜ 层=Phase（5 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（survey sector 去除 grid 关键词重合；RECON 契约：sector 坐标→[x,y,15] 单点；待双人工复核）
- held-out 话语: Cell 1, 2, 4, 5 and 6, survey sector (148, 228).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 4, 5, 6], "target": [148.0, 228.0, 15.0]}
- phase_label: RECON@(148,228)
- 训练近邻 1（T030, 相似度 0.615）: UAV 1 and 2 and 3 and 5, line formation, target (8, -21.5, 18). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 5], "target": [8.0, -21.5, 18.0]}
- 训练近邻 2（T043, 相似度 0.615）: UAV 2 and 3 and 4 and 5, grid formation, target (-13, -25, 2). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [2, 3, 4, 5], "target": [-13.0, -25.0, 2.0]}
- 训练近邻 3（T097, 相似度 0.613）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
## 组 14 ｜ F05 ｜ 层=Phase（6 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（survey sector 去除 grid 关键词重合；RECON 契约：sector 坐标→[x,y,15] 单点；待双人工复核）
- held-out 话语: Cell 1, 2, 3, 4, 5 and 6, survey sector (248, 215).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4, 5, 6], "target": [248.0, 215.0, 15.0]}
- phase_label: RECON@(248,215)
- 训练近邻 1（T097, 相似度 0.638）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 2（T015, 相似度 0.617）: UAV 2, 3, 4, 5, form triangle at (4, -23, 18). ｜ output: {"mode": "swarm", "formation": "triangle", "uav_ids": [2, 3, 4, 5], "target": [4.0, -23.0, 18.0]}
- 训练近邻 3（T016, 相似度 0.615）: UAV 1, 3, 4, 5, form wedge at (-26, -13, 10). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 4, 5], "target": [-26.0, -13.0, 10.0]}
## 组 15 ｜ F05 ｜ 层=Basic（2 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（sweep toward 新动词 + 显式坐标；swarm/free；待双人工复核）
- held-out 话语: Cell 2 and 3, sweep toward (-13.2, -9.3, 16.4).
- held-out gold: {"mode": "swarm", "formation": "free", "uav_ids": [2, 3], "target": [-13.2, -9.3, 16.4]}
- 训练近邻 1（T075, 相似度 0.700）: UAV 5, head to (27, 5, 1). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, 5.0, 1.0]}
- 训练近邻 2（T079, 相似度 0.700）: UAV 5, move to (27, -15, 25). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, -15.0, 25.0]}
- 训练近邻 3（T101, 相似度 0.699）: UAV 1 and 3, line formation, target (-21.5, -5, 14). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 3], "target": [-21.5, -5.0, 14.0]}
## 组 16 ｜ F06 ｜ 层=Phase（2 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（scan around 新动词；RECON 契约映射 [x,y,15]；训练近邻为队形句式；待双人工复核）
- held-out 话语: Detachment 2 and 4, scan around (240, 90).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [2, 4], "target": [240.0, 90.0, 15.0]}
- phase_label: RECON@(240,90)
- 训练近邻 1（T039, 相似度 0.629）: UAV 1 and 2, circle formation, target (-23, 1, 10). ｜ output: {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2], "target": [-23.0, 1.0, 10.0]}
- 训练近邻 2（T101, 相似度 0.621）: UAV 1 and 3, line formation, target (-21.5, -5, 14). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 3], "target": [-21.5, -5.0, 14.0]}
- 训练近邻 3（T106, 相似度 0.621）: UAV 2 and 3, grid formation, target (-30, 11, 18). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [2, 3], "target": [-30.0, 11.0, 18.0]}
## 组 17 ｜ F06 ｜ 层=Phase（3 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（scan around 新动词；RECON 契约映射 [x,y,15]；训练近邻为队形句式；待双人工复核）
- held-out 话语: Detachment 2, 4 and 6, scan around (96, 48).
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [2, 4, 6], "target": [96.0, 48.0, 15.0]}
- phase_label: RECON@(96,48)
- 训练近邻 1（T003, 相似度 0.621）: UAV 1 and 4 and 5, line formation, target (10, 11, 4). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 4, 5], "target": [10.0, 11.0, 4.0]}
- 训练近邻 2（T109, 相似度 0.621）: UAV 1 and 3 and 4, grid formation, target (30.5, -10, 16). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 3, 4], "target": [30.5, -10.0, 16.0]}
- 训练近邻 3（T099, 相似度 0.620）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
## 组 18 ｜ F06 ｜ 层=Basic（1 机） ｜ AI 初筛=PASS*
- AI 初筛全文: PASS*（probe at 新动词 + 显式坐标；单机 free；待双人工复核）
- held-out 话语: Detachment 6, probe at (12.4, -21.7, 10.6).
- held-out gold: {"mode": "single-agent", "formation": "free", "uav_ids": [6], "target": [12.4, -21.7, 10.6]}
- 训练近邻 1（T077, 相似度 0.785）: Drone 2, proceed to (-29, -2, 4). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-29.0, -2.0, 4.0]}
- 训练近邻 2（T079, 相似度 0.757）: UAV 5, move to (27, -15, 25). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, -15.0, 25.0]}
- 训练近邻 3（T084, 相似度 0.757）: Drone 4, go to (-14, 12, 8). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-14.0, 12.0, 8.0]}
## 组 19 ｜ F07 ｜ 层=Phase（4 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（RECONFIGURE 契约集体 [1,2,3,4] + 常量 [15,15,8]；枚举队形；语义近训练 RECONFIGURE 任务——非独立新任务语义；待双人工复核）
- held-out 话语: Brigade, reshape into line formation.
- held-out gold: {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}
- phase_label: RECONFIGURE@line
- 训练近邻 1（T156, 相似度 0.580）: Squad, respond to the situation. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-6.0, -1.0, 5.0]}
- 训练近邻 2（T151, 相似度 0.554）: All units, change formation. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-7.0, -2.0, 5.0]}
- 训练近邻 3（T120, 相似度 0.423）: UAV 3 and 4, adjust formation. ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4], "target": [5.0, -5.0, 5.0]}
## 组 20 ｜ F07 ｜ 层=Phase（4 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（RECONFIGURE 契约集体 [1,2,3,4] + 常量 [15,15,8]；枚举队形；语义近训练 RECONFIGURE 任务——非独立新任务语义；待双人工复核）
- held-out 话语: Brigade, reshape into wedge formation.
- held-out gold: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}
- phase_label: RECONFIGURE@wedge
- 训练近邻 1（T151, 相似度 0.576）: All units, change formation. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-7.0, -2.0, 5.0]}
- 训练近邻 2（T156, 相似度 0.571）: Squad, respond to the situation. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-6.0, -1.0, 5.0]}
- 训练近邻 3（T115, 相似度 0.476）: UAV 3, change position. ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-5.0, 5.0, 5.0]}
## 组 21 ｜ F07 ｜ 层=Basic（3 机） ｜ AI 初筛=REVIEW*
- AI 初筛全文: REVIEW*（shuffle to 与训练单机移动框架接近；formation=free；待双人工复核）
- held-out 话语: Brigade 2, 3 and 6, shuffle to (27.2, -5.1, 25.1).
- held-out gold: {"mode": "swarm", "formation": "free", "uav_ids": [2, 3, 6], "target": [27.2, -5.1, 25.1]}
- 训练近邻 1（T099, 相似度 0.752）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
- 训练近邻 2（T042, 相似度 0.738）: UAV 1, 2, 3, form circle at (25, 0, 23.5). ｜ output: {"mode": "swarm", "formation": "circle", "uav_ids": [1, 2, 3], "target": [25.0, 0.0, 23.5]}
- 训练近邻 3（T021, 相似度 0.725）: UAV 1, 3, 5, form wedge at (24, -7.5, 21). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 5], "target": [24.0, -7.5, 21.0]}
## 组 22 ｜ F08 ｜ 层=Phase（4 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（reorganize as {form} array 新句式；RECONFIGURE 契约同上；语义近训练 RECONFIGURE 任务；待双人工复核）
- held-out 话语: Fleet, reorganize as line array.
- held-out gold: {"mode": "swarm", "formation": "line", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}
- phase_label: RECONFIGURE@line
- 训练近邻 1（T156, 相似度 0.375）: Squad, respond to the situation. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-6.0, -1.0, 5.0]}
- 训练近邻 2（T176, 相似度 0.370）: Everyone, scout ahead. ｜ output: {"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [-2.0, -6.0, 9.0]}
- 训练近邻 3（T133, 相似度 0.356）: Team, gather. ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [10.0, 10.0, 5.0]}
## 组 23 ｜ F08 ｜ 层=Phase（4 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（reorganize as {form} array 新句式；RECONFIGURE 契约同上；语义近训练 RECONFIGURE 任务；待双人工复核）
- held-out 话语: Fleet, reorganize as wedge array.
- held-out gold: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [15.0, 15.0, 8.0]}
- phase_label: RECONFIGURE@wedge
- 训练近邻 1（T176, 相似度 0.364）: Everyone, scout ahead. ｜ output: {"mode": "swarm", "formation": "free", "uav_ids": [1, 2, 3, 4], "target": [-2.0, -6.0, 9.0]}
- 训练近邻 2（T151, 相似度 0.361）: All units, change formation. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-7.0, -2.0, 5.0]}
- 训练近邻 3（T133, 相似度 0.348）: Team, gather. ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3, 4], "target": [10.0, 10.0, 5.0]}
## 组 24 ｜ F08 ｜ 层=Basic（1 机） ｜ AI 初筛=REVIEW*
- AI 初筛全文: REVIEW*（sail over 与训练单机移动框架接近；formation=free；待双人工复核）
- held-out 话语: Fleet 3, sail over (-2.0, 34.3, 29.2).
- held-out gold: {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [-2.0, 34.3, 29.2]}
- 训练近邻 1（T054, 相似度 0.754）: UAV 3, fly to (28, -12, 6). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [28.0, -12.0, 6.0]}
- 训练近邻 2（T076, 相似度 0.750）: UAV 5, travel to (19, -3, 17.5). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [19.0, -3.0, 17.5]}
- 训练近邻 3（T075, 相似度 0.743）: UAV 5, head to (27, 5, 1). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, 5.0, 1.0]}
## 组 25 ｜ F09 ｜ 层=Phase（3 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（sidestep {dir} by {n} 契约映射 [±n,0,15]；机数覆盖 {2,3,5,6}+4 对照；相对位移→绝对目标的合同映射需确认；待双人工复核）
- held-out 话语: Convoy 2, 3 and 6, sidestep left by 16 meters.
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [2, 3, 6], "target": [-16.0, 0.0, 15.0]}
- phase_label: OBSTACLE_AVOID@left@16
- 训练近邻 1（T010, 相似度 0.535）: UAV 1, 2, 3, form grid at (-16, 25, 15). ｜ output: {"mode": "swarm", "formation": "grid", "uav_ids": [1, 2, 3], "target": [-16.0, 25.0, 15.0]}
- 训练近邻 2（T099, 相似度 0.535）: UAV 3, 4, 5, form line at (27, 17, 22). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [3, 4, 5], "target": [27.0, 17.0, 22.0]}
- 训练近邻 3（T003, 相似度 0.530）: UAV 1 and 4 and 5, line formation, target (10, 11, 4). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [1, 4, 5], "target": [10.0, 11.0, 4.0]}
## 组 26 ｜ F09 ｜ 层=Phase（6 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（sidestep {dir} by {n} 契约映射 [±n,0,15]；机数覆盖 {2,3,5,6}+4 对照；相对位移→绝对目标的合同映射需确认；待双人工复核）
- held-out 话语: Convoy 1, 2, 3, 4, 5 and 6, sidestep right by 14 meters.
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4, 5, 6], "target": [14.0, 0.0, 15.0]}
- phase_label: OBSTACLE_AVOID@right@14
- 训练近邻 1（T097, 相似度 0.574）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 2（T016, 相似度 0.569）: UAV 1, 3, 4, 5, form wedge at (-26, -13, 10). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 4, 5], "target": [-26.0, -13.0, 10.0]}
- 训练近邻 3（T015, 相似度 0.556）: UAV 2, 3, 4, 5, form triangle at (4, -23, 18). ｜ output: {"mode": "swarm", "formation": "triangle", "uav_ids": [2, 3, 4, 5], "target": [4.0, -23.0, 18.0]}
## 组 27 ｜ F09 ｜ 层=Basic（1 机） ｜ AI 初筛=REVIEW*
- AI 初筛全文: REVIEW*（sidestep to 显式坐标但含横移语义；swarm/free；待双人工复核）
- held-out 话语: Convoy 5, sidestep to (29.6, 1.9, 4.0).
- held-out gold: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [29.6, 1.9, 4.0]}
- 训练近邻 1（T090, 相似度 0.779）: UAV 2, navigate to (26, 10, 6). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [26.0, 10.0, 6.0]}
- 训练近邻 2（T075, 相似度 0.767）: UAV 5, head to (27, 5, 1). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, 5.0, 1.0]}
- 训练近邻 3（T079, 相似度 0.767）: UAV 5, move to (27, -15, 25). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, -15.0, 25.0]}
## 组 28 ｜ F10 ｜ 层=Phase（5 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（veer {dir} by {n} 契约映射 [±n,0,15]；veer 消除 steer 命名替换嫌疑；映射需确认；待双人工复核）
- held-out 话语: Squadron 2, 3, 4, 5 and 6, veer left by 26 m.
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [2, 3, 4, 5, 6], "target": [-26.0, 0.0, 15.0]}
- phase_label: OBSTACLE_AVOID@left@26
- 训练近邻 1（T097, 相似度 0.624）: UAV 2, 3, 4, 5, form line at (13, 7, 20). ｜ output: {"mode": "swarm", "formation": "line", "uav_ids": [2, 3, 4, 5], "target": [13.0, 7.0, 20.0]}
- 训练近邻 2（T016, 相似度 0.618）: UAV 1, 3, 4, 5, form wedge at (-26, -13, 10). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 3, 4, 5], "target": [-26.0, -13.0, 10.0]}
- 训练近邻 3（T007, 相似度 0.605）: UAV 1 and 2 and 3 and 4, wedge formation, target (-14, -20.5, 3). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-14.0, -20.5, 3.0]}
## 组 29 ｜ F10 ｜ 层=Phase（2 机） ｜ AI 初筛=REVIEW
- AI 初筛全文: REVIEW（veer {dir} by {n} 契约映射 [±n,0,15]；veer 消除 steer 命名替换嫌疑；映射需确认；待双人工复核）
- held-out 话语: Squadron 3 and 5, veer right by 34 m.
- held-out gold: {"mode": "swarm", "formation": null, "uav_ids": [3, 5], "target": [34.0, 0.0, 15.0]}
- phase_label: OBSTACLE_AVOID@right@34
- 训练近邻 1（T137, 相似度 0.629）: UAV 1 and 2, tighten up. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2], "target": [-10.0, -10.0, 5.0]}
- 训练近邻 2（T166, 相似度 0.594）: UAV 2 and 3, move. ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [2, 3], "target": [-9.0, -9.0, 5.0]}
- 训练近邻 3（T007, 相似度 0.557）: UAV 1 and 2 and 3 and 4, wedge formation, target (-14, -20.5, 3). ｜ output: {"mode": "swarm", "formation": "wedge", "uav_ids": [1, 2, 3, 4], "target": [-14.0, -20.5, 3.0]}
## 组 30 ｜ F10 ｜ 层=Basic（1 机） ｜ AI 初筛=REVIEW*
- AI 初筛全文: REVIEW*（veer to 显式坐标但 veer 可指转向；swarm/free；待双人工复核）
- held-out 话语: Squadron 3, veer to (21.8, -34.7, 27.7).
- held-out gold: {"mode": "single-agent", "formation": "free", "uav_ids": [3], "target": [21.8, -34.7, 27.7]}
- 训练近邻 1（T079, 相似度 0.845）: UAV 5, move to (27, -15, 25). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [5], "target": [27.0, -15.0, 25.0]}
- 训练近邻 2（T084, 相似度 0.845）: Drone 4, go to (-14, 12, 8). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [4], "target": [-14.0, 12.0, 8.0]}
- 训练近邻 3（T077, 相似度 0.842）: Drone 2, proceed to (-29, -2, 4). ｜ output: {"mode": "single-agent", "formation": "free", "uav_ids": [2], "target": [-29.0, -2.0, 4.0]}

## 双人签注（两位真实审查人独立签署）

- 审查人 1：________ 日期 ________ 逐组判定（PASS/REVIEW/FAIL）：
- 审查人 2：________ 日期 ________ 逐组判定（PASS/REVIEW/FAIL）：
- AI 辅助复核（不替代签名）：本表 AI 初筛列为生成侧自筛。
