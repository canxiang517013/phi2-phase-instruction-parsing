# E21 Registry/Gold 执行链勘误补遗与 DEV-02 说明（2026-11-21）

本文件为独立勘误补遗（响应 2026-11-21 S4 第二轮原件审计第 2、3、4 节）。
**冻结 conditions（SHA256 `055fcfa2…`）与 540 行结果（`e006ca58…`）零改动**；
原 registry 文件与其哈希证据保留不动，勘误以 `e21_family_registry_v1_1.json`
（新版本）+ 本补遗归档。

## E1 diamond_ood_subset 旧值作废

原 registry `coverage.diamond_ood_subset` 声称「diamond 不在训练枚举，属预注册 OOD
队形子集（每族 2 例，共 4 例）」。事实：v2.1 冻结条件**零 diamond**——合同外队形已于
正式评测前移除（PD-04 G-D 披露，登记于 decisions.md 2026-11-20 段）。旧值与冻结条件
矛盾，系 v2.0 文案残留，v1.1 已标注作废、不得引用。

## E2 skeleton 数值 80/53 并存

原 registry `hierarchy.normalized_skeleton` 写 80（v2.1 实测值），`hierarchy.note`
写「53 骨架」（v1 旧文案）。v1.1 已分别标注：现值 80，53 为 v1 旧值仅作历史参照。

## E3 formations_reconfigure line 重复 = E21-DEV-02 根因

原 registry `coverage.formations_reconfigure` = [line, wedge, grid, column, circle,
**line**]——line 出现两次（v2.1 移除 diamond 时以 line 回填）。RECONFIGURE ids/target
为契约常量 [1,2,3,4]/[15,15,8]，队形相同即整条输入全等，构成两组重复：
**E21-F07-P01＝E21-F07-P06**（"Brigade, reshape into line formation."）、
**E21-F08-P01＝E21-F08-P06**（"Fleet, reorganize as line array."）；B′ 相应两组同。
每 seed 60 条 C-style 仅 58 条唯一输入。已登记 **E21-DEV-02**（decisions.md，
2026-11-21，结果查看后披露，不追溯）；原始 540 行保留；去重敏感性（保首条
47/58、47/58、25/58，合并 119/174=68.39%，去重联合 99/174）与组合稳健性
（预览全排除 F07-P01+P06：119/174；再消除 F08 重复：117/171=68.42%）见
stats_e21_summary.md §6c。近重复审查表组 19、22 各匹配两条条件 ID 即本重复所致，
Gold 并无不同。

## E4 Brigade/Fleet 集体词义裁决（待审查方确认）

`gen_testset.cmd_subject` 显式集体前缀仅 **All units / Everyone / Squad / Team**，
不含 F07「Brigade」、F08「Fleet」。RECONFIGURE gold uav_ids=[1,2,3,4] 的依据是
**冻结核约常量**（PD-04 G-A：与 phase_200 集体约定一致，21 例先例），并非 cmd_subject
词表匹配；conditions 中的 subject gold 由生成器按契约直接写入。据此：①不得将
cmd_subject 描述为已逐字覆盖 Brigade/Fleet；②词义合同的可追溯依据待审查方
语义裁决（认可为集体同义词的版本化扩展，或独立语义裁定）。该裁决不影响 12 条
RECONFIGURE Gold 的数值一致性（已复核）。

## 源码链可移植性

- `frozen_source/` 本轮补入 `phase_rules.py`（`gen_testset` 的依赖，仅标准库导入），
  使 eval_run→gen_testset→phase_rules 导入链完整。
- `check_e21_gold_contract.py` 的输入/输出仍为仓库相对路径，属**仓库参考实现**；
  ZIP 内可移植判分以 `verify_package.py` 为准（仅依赖包内文件，官方 judge 全量复算）。
  如需宣称完整生成/合同链可移植复现，需另行路径适配——本轮以参考实现 + 可移植判分
  分层声明，不夸大。
