# E21 Registry E5 勘误补遗：案例独立性文字同步（2026-11-21）

响应 2026-11-21 v2 回件包复核意见（Registry v1.1 新发现）。
原 registry（v2.1）、v1.1 及其哈希证据**保留不动**；本补遗以
`e21_family_registry_v1_2.json`（supersedes v1.1）归档。

## E5 修正内容

原 `hierarchy.case` 写「120 个独立任务案例」——按冻结 conditions 实测：

| 层 | 槽位 | 唯一 user/gold 任务 |
|---|---|---|
| Phase C-style | 60 | **58**（DEV-02：F07/F08 各一组重复） |
| Basic | 60 | **60** |
| 合计 | 120 槽位 | **118 唯一任务** |

- 每 seed：60 Phase 案例双渲染（C-style + B′）+ 60 Basic = **180 条渲染行**；
- 三 seed 合计 **540 条推理记录**；
- 120 为**设计案例槽位数**，不得写成 120 个独立任务。

v1.2 的 `hierarchy.case` 已改为：「120 个设计案例槽位，其中 118 个唯一 user/gold
任务（Phase 60 槽位→58 唯一，DEV-02 重复；Basic 60 槽位→60 唯一）；每 seed 180 条
渲染行，三 seed 共 540 条推理观测——槽位数不得写成独立任务数」。

独立复核（与审查方一致的口径）：Phase 60 槽位→58 唯一、Basic 60 槽位→60 唯一、
合计 118——已在 `verify_package.py`（v3 起）增加自动检查。

## 关联

- E1–E4 勘误见 `e21_registry_errata_dev02.md`（继续有效）；
- E4 Brigade/Fleet 合同来源注记见 `e4_collective_vocabulary_contract_note.md`
  （语义裁决待审查方）。
