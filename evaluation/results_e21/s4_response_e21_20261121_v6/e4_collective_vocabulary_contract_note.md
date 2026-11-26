# E4 版本化接口合同注记：RECONFIGURE 集体词与默认机群（2026-11-21）

响应 S4 复核意见：Brigade/Fleet 不在 `gen_testset.cmd_subject` 显式集体前缀内，
RECONFIGURE 默认 [1,2,3,4] 需以**单独的版本化接口合同**或人工语义裁决支持；
生成器固定赋值与 Gold 数值校验不单独证明词汇解析的合同权威。

## 1 现行权威来源（逐条可追溯）

| 项 | 来源 | 内容 |
|---|---|---|
| cmd_subject 显式集体前缀 | `evaluation/gen_testset.py` `cmd_subject()`（源码 79–84 行） | `All units` / `Everyone` / `Squad` / `Team` → swarm, [1,2,3,4], formation None |
| RECONFIGURE 契约常量 | v2.1 生成器（PD-04 G-A 登记，decisions.md 2026-11-20 段） | uav_ids=[1,2,3,4]（契约集体）；target=[15,15,8]（`phase_target` 冻结映射） |
| 集体约定先例 | phase_200 冻结评测集 | 21 例集体→[1,2,3,4] 约定（PD-04 G-A 引用依据） |
| 队形合同枚举 | 冻结训练枚举 | column/circle/grid/wedge/line（RECONF）；无 diamond（PD-04 G-D） |

## 2 held-out 新集体词的合同地位

F07「Brigade」、F08「Fleet」为 E21 held-out 模板引入的**新集体词**：
- **不在** cmd_subject 显式前缀内（已核验）；
- v2.1 生成器对 RECONFIGURE 行按**契约常量**直接写入 gold uav_ids=[1,2,3,4]——
  这是接口合同约定（RECONFIGURE 评 4 机集体），不是对 Brigade/Fleet 的词汇解析结果；
- 因此 Gold 数值一致性（12 条已复核）**不能**被引证为「Brigade/Fleet 已获合同授权」。

## 3 解释范围约束（立即生效）

1. RECONFIGURE Gold 的正确引用口径：「契约常量集体 [1,2,3,4]（版本化接口合同，
   PD-04 G-A；phase_200 集体约定先例）」；
2. 不得声称 cmd_subject 已逐字覆盖 Brigade/Fleet；
3. Brigade/Fleet 作为集体同义词的**词汇层**效力待审查方语义裁决（版本化扩展规则
   或独立裁定）；裁决前，相关案例的 Gold 解释范围限于契约常量，不外推至
   「模型应从词汇推导机群」的强主张。

## 4 待办

审查方语义裁决后，将结论以新版本合同注记（v1.1）归档；本文件保留为 v1。
