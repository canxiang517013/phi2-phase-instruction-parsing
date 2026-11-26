# E20-PD-01：persistent tokenizer-parity exclusion 登记档案

- 登记日期：2026-11-20｜协议：protocol_E20_ablation.md v3（parity 上限 10%）
- 两次设计均按预注册表执行：迭代 1 = 别名表（5 键）；迭代 2 = 措辞变体（8 个，仅 OBSTACLE 族结构适用，RECONFIGURE 族未适用变体并如实登记）
- 结果：排除率 40%（32/80，双构建一致）；分族构成 OBSTACLE_AVOID 16 + RECONFIGURE 16
- 排除先于输出证据：parity = f(prompt 文本, tokenizer)，排除集合可脱离模型输出复现
- 覆盖面影响：confirmatory 仅覆盖 ASSEMBLE/HOLD/RECON（48 对，60%）；OBSTACLE/RECONFIGURE 不进入配对主结论，仅描述性报告

## 逐案例 token 差（双构建、双迭代）

| case | family | q8 iter1 Δ | q8 iter2 Δ | q8 排除 | q6 iter1 Δ | q6 iter2 Δ | q6 排除 |
|---|---|---|---|---|---|---|---|
| C-003 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-006 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-009 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-012 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-015 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-018 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-021 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-024 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-027 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-030 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-033 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-036 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-039 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-042 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-045 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-048 | ASSEMBLE | 2 | 2 | N | 2 | 2 | N |
| C-051 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-054 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-057 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-060 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-063 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-066 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-069 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-072 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-075 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-078 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-081 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-084 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-087 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-090 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-093 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-096 | HOLD | 2 | 2 | N | 2 | 2 | N |
| C-099 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-102 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-105 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-108 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-111 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-114 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-117 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-120 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-123 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-126 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-129 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-132 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-135 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-138 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-141 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-144 | OBSTACLE_AVOID | 10 | 9 | Y | 10 | 9 | Y |
| C-147 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-150 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-153 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-156 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-159 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-162 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-165 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-168 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-171 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-174 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-177 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-180 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-183 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-186 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-189 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-192 | RECON | 1 | 1 | N | 1 | 1 | N |
| C-195 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-198 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-201 | RECONFIGURE | 5 | 5 | Y | 5 | 5 | Y |
| C-204 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-207 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-210 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-213 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-216 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-219 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-222 | RECONFIGURE | 5 | 5 | Y | 5 | 5 | Y |
| C-225 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-228 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-231 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-234 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-237 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
| C-240 | RECONFIGURE | 4 | 4 | Y | 4 | 4 | Y |
