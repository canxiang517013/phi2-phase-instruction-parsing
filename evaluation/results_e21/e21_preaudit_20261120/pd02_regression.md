# E21-PD-02：三个再生成 Q8_0 构建 × 30 条固定历史输入回归检查

- 输入：phase_200 前 30 条（固定历史输入，三 seed 同一子集）；推理 seed=20261120
- 构建：保留 merged safetensors → 保留 llama-quantize → Q8_0（再生成，见 regen.log）
- 对账基准：归档逐样本 correct（10-27 原构建产物，unfixed 采样条件）
- 判读：逐条判定一致率与聚合率差异如实报告；本检查不等于与已删原构建的逐字节比对

| seed | model SHA256-16 | 新构建 30 条 primary_ok | 归档 30 条 correct | 逐条判定一致 |
|---|---|---|---|---|
| 20261027 | 4ae79587d05ef43a | 28 | 28 | 30 |
| 20261028 | 81ae0c512df2b946 | 26 | 27 | 29 |
| 20261029 | 7fcb9a05abc673d6 | 22 | 23 | 29 |

## 判定翻转条目（2/90，如实登记）

- 20261028 P-026：归档 correct=True → 新构建 target-z 出容差（判分翻转；z 边缘采样差异）
- 20261029 P-029：归档 correct=True → 新构建 target-x 出容差（同上）
- 完整 90 行见 pd02_regression.csv；模型 SHA256 与运行配置见 run_config_indomain.json
