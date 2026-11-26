# E21 运行前审计包（2026-11-20）

响应三项门禁：近重复审查材料 / E21-PD-01 偏离审批 / 族层级统一；含 E21-PD-02 回归检查。

## 文件清单（SHA256 前 16 位）

| 文件 | SHA256-16 | 字节 | 用途 |
|---|---|---|---|
| e21_neardup_audit.md | 523346647926a3939447a7e823cfecc6df2d9196f76a2df930d66caa4837e761 | 31663 | 近重复双人审查表：每族 2 条 held-out vs 训练最近邻 + 双人签注行（待两位真实审查人签注；复核方意见可作为 AI 辅助独立复核另行记录） |
| e21_family_registry.json | e5c0308bb0c7b9202989a114ed0a7ad2f62b5d700c5ab9f009c44548c483f1df | 5773 | 10 macro family + hierarchy 四层定义 + 覆盖矩阵：F01/F02→ASSEMBLE、F03/F04→HOLD、F05/F06→RECON、F07/F08→RECONFIGURE、F09/F10→OBSTACLE_AVOID |
| pd01_parity_table.md | 8b22104114a225080536ac9066d6f163443d3da46c7cf6b5f57a6d4e670ac4f6 | 3888 | E21-PD-01：60 条全量 parity 预检（tokens(C)/tokens(B′原)/Δ原/变体选型/Δ终/排除） |
| pd01_parity_table.csv | 16a4ddfee122a04047b844b2ec26e71725f2a017c7a070a9765aecf1464535dd | 3663 | 同上 CSV |
| pd02_regression.md | f06e29cb235e8bc5f376f1bd9c4029c661ad8d895dff648c7c5d4cc673faa449 | 1111 | E21-PD-02：3 再生成 Q8_0 × 30 条固定历史输入回归（逐条判定一致 30/29/29） |
| pd02_regression.csv | 4b1d282af56d869f57d79c2008192a7854f2fe28f79ddbc9a99ec4aa4cc33535 | 12790 | 同上 CSV |
| pd01_parity_table_v2_1_final.md | 1710584a265624ff448313167b39a352dd73ec18bb7ef0de7741977fa8037da7 | 3971 | E21-PD-01 最终版：v2.1 冻结 prompt 全量 60 行 parity 预检（含 conditions SHA256） |
| pd01_parity_table_v2_1_final.csv | f5c28f4e509ffd3d26aa3d4231b7443abd7337020583cd524f4321421474b524 | 3626 | 同上 CSV |
| pd01_parity_table_v1_errata.md | 8b22104114a225080536ac9066d6f163443d3da46c7cf6b5f57a6d4e670ac4f6 | 3888 | v1 旧表（勘误历史保留；与最终表 60 行逐行一致） |
| e21_gold_contract_check.md | 32d3b26c938630b09072ee6eb933a2935bc914b6676dc3bbb8828108754a889d | 748 | v2.1 Gold 合同自动断言报告（540 断言 0 错误；B1/B2/R1/R2/R3/P1/X1/X2） |
| e21_gold_contract_detail.csv | 393e144e9c5077cef5bb410eaf611bf63a9ad0191b18e3679fa5e489bf0abdb3 | 8298 | 逐案例断言明细（check/case_id/ok） |
| e21_conditions_v2_1.jsonl | 055fcfa21268325b27623924b3dbbb19260301f9a20cd5a827892b752f804fbb | 117286 | v2.1 冻结条件文件（180 行；RECONFIGURE 契约集体 [1,2,3,4]；basic formation=free） |
| check_e21_gold_contract.py | edc5f9e4f8b95f0ca0accc76913ab0d6a1ab2b21ed40f2869236eff563cff49e | 8010 | Gold 检查器源码（可审计实现） |
| gen_e21_holdout.py | e694774cd4161454c6f29a068e28a273cc143e50e14b4c3f71ffadf56ff25db1 | 29325 | v2.1 生成器源码 |
| indomain_baseline_summary.md | 3ab54195bf71220908e388c258dd7c368f43122f35b8ee2e7a2e6947a15f254b | 952 | PD-02 附加要求：三再生成构建 × phase_200/basic_240 同构建基线（drop 基线臂） |
| indomain_baseline_summary.json | f6f57feed97501cae48a578d7151b1852f8fa64e69a703aac70b54f10bbf8360 | 701 | 同上 JSON |
| run_config_indomain.json | fd4548c86d992724b0d89acca82183bb6a408862aaff67724f1e5223c80f105b | 1127 | 基线冻结配置（模型 SHA256/套件哈希/推理参数） |
| protocol_E21_holdout_families.md | 31e0b3572f0dc8a9cec06db1e81a49344d18a92f88673d51af0e24b25c914a7a | 9218 | 协议 v3 状态同步副本 |

## 关键数字（最终冻结口径，v2.1）

- B-prime 总数 60；原始超差（|Δ|>2）**24/60**；构造期变体修复后仍超差（排除）**24/60 = 40%**（上限 10%，不追溯改写）；排除分族：F07 6 + F08 6（RECONFIGURE）+ F09 6 + F10 6（OBSTACLE_AVOID）
- parity-valid B′ 配对 = **36 对**（最终 v2.1 全量预检确定），覆盖 F01–F06 六个 macro family（ASSEMBLE/HOLD/RECON 三类相位，各 12 对）
- 全部 60 条 phase 案例仍参与 C-style 绝对泛化分析；24 条排除行仅描述性
- 族层级四层表见 registry.hierarchy；**36 对 C/B′ 始终限定为受限探索性比较**（E21-PD-01），不因批准偏离处置而恢复确认性地位

## PD-04 披露（2026-11-20）

- diamond 覆盖偏离：预注册 diamond 队形经核验在冻结命令合同枚举之外，正式评测前移除——数据集仅评合同内队形；此为已登记覆盖偏离，非模型行为证据
- 第二次版本修复：v2.0→v2.1（gold 契约修正）超出原 v1→v2 单次修复路径，已作为有限 S5 偏离登记
- F07-P01 预览披露：正式评测前执行了 F07-P01 单例端到端冒烟并查看 primary_ok=True；未用于选择模型/调整提示/修改 gold/改变数据集；F07-P01 保留于完整评测，最终报告含排除该案例的敏感性结果

## 审查方裁决请求

1. 近重复逐案例判定（通过 / 需修改 / 不通过）——30 组实际存在组
2. E21-PD-01 放行边界确认：36 对 C/B′ 始终限定为受限探索性比较
3. 族层级四层表确认
