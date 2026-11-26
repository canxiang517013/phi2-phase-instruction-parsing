# E21 v2.1 Gold 合同自动断言报告

- 对象：e21_conditions_v2_1.jsonl（180 行；phase 120 / basic 60）
- 断言：B1 basic formation=free；B2 话语机号=gold；R1 RECONFIGURE 集体 [1,2,3,4]；R2 队形合同枚举；R3 契约常量 [15,15,8]；P1 phase_target 冻结映射；X1 双渲染一致；X2 B-prime payload 对齐
- 断言执行数（来自明细单一来源）：372；失败：0
- conditions SHA256：055fcfa21268325b27623924b3dbbb19260301f9a20cd5a827892b752f804fbb
- 检查脚本：check_e21_gold_contract.py（随审计包归档）
- RECONFIGURE 队形枚举（合同内）：circle, column, grid, line, wedge

## 结论

全部通过——v2.1 Gold 与冻结合同一致，可进入正式评测候选。

