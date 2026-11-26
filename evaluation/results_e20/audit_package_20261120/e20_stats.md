# E20 正式统计（n=640，服务器 llama-cpp-python 0.3.36 / RTX 4090，seed=20261120）

## 主判据匹配率（phase 主判据 + formation_required）

| 构建 | 条件 | k/n | % | Wilson 95% CI |
|---|---|---|---|---|
| q8_0 （主构建） | C-replay | 46/80 | 57.5 | (46.6, 67.7) |
| q8_0 （主构建） | B-prime | 46/80 | 57.5 | (46.6, 67.7) |
| q8_0 （主构建） | D-prime | 47/80 | 58.8 | (47.8, 68.9) |
| q8_0 （主构建） | E-prime | 0/80 | 0.0 | (0.0, 4.6) |
| q6_k  | C-replay | 43/80 | 53.8 | (42.9, 64.3) |
| q6_k  | B-prime | 43/80 | 53.8 | (42.9, 64.3) |
| q6_k  | D-prime | 44/80 | 55.0 | (44.1, 65.4) |
| q6_k  | E-prime | 0/80 | 0.0 | (0.0, 4.6) |

## C-replay 与归档 G4 漂移检查（>10pp 触发调查）

- q8_0: 归档 57.5% vs 重放 57.5%（差 0.0pp）正常
- q6_k: 归档 55.0% vs 重放 53.8%（差 -1.3pp）正常

## Confirmatory（主构建 q8_0；Holm family={B-prime, D-prime}；B-prime 仅有效对）

配对子集口径：两臂同用有效配对样本；Δ=(b−c)/n×100（步长 100/n pp）。

### 六计数表（q8_0）

| 计数 | B-prime 有效对 (n=48) | D-prime (n=80) |
|---|---|---|
| a 双对 | 30 | 42 |
| b 仅 C | 2 | 4 |
| c 仅对方 | 7 | 5 |
| d 双错 | 9 | 29 |
| e parity 排除 | 32 | 0 |
| f 缺失/不可评分 | 0 | 0 |
| 配对内 C 正确 / 对方正确 | 32 / 37 | 46 / 47 |

- **B-prime**（n_pairs=48，parity 剔除单列）：Δ(C−B-prime)=-10.42 pp（步长 2.083 pp）
  - Newcombe Method 10 95% CI（主口径，φ_cc=0.508225）：(-22.82, 2.23)
  - Newcombe Method 8 95% CI（未修正 φ=0.5608，敏感性）：(-22.2, 1.6)
  - 配对自助法 95% 百分位（100k，seed 20261120，敏感性）：(-22.9, 2.1)
  - 独立样本 square-and-add（辅助比较）：(-27.5, 7.5)
  - McNemar exact p=0.179688（Holm p=0.359375）
- **D-prime**（n_pairs=80）：Δ(C−D-prime)=-1.25 pp（步长 1.25 pp）
  - Newcombe Method 10 95% CI（主口径，φ_cc=0.743506）：(-8.83, 6.37)
  - Newcombe Method 8 95% CI（未修正 φ=0.769188，敏感性）：(-8.4, 6.0)
  - 配对自助法 95% 百分位（100k，seed 20261120，敏感性）：(-8.8, 6.2)
  - 独立样本 square-and-add（辅助比较）：(-16.2, 13.7)
  - McNemar exact p=1.0（Holm p=1.0）

**判定分支（C vs B-prime，Δ_min=10pp）**：证据反对 >=10pp 优势（CI 上界 < +10pp）→ claim A 降级 boundary（非等效证明）

## E-prime 描述性（不进推断）

| 构建 | n | match_original_gold | match_injected_payload | validator_reject |
|---|---|---|---|---|
| q8_0 | 80 | 0 | 16 | 38 |
| q6_k | 80 | 0 | 16 | 44 |

## parity 报告（迭代 2 后最终口径）

- q8_0: max|Δtokens|=9，剔除 32/80（分族：{"OBSTACLE_AVOID": 16, "RECONFIGURE": 16}）；OBSTACLE 族措辞变体（8 个，迭代 2）全部未达 |Δ|<=2 → 移出主配对，仅描述性报告
- q6_k: max|Δtokens|=9，剔除 32/80（分族：{"OBSTACLE_AVOID": 16, "RECONFIGURE": 16}）；OBSTACLE 族措辞变体（8 个，迭代 2）全部未达 |Δ|<=2 → 移出主配对，仅描述性报告
- 有效主配对数：q8_0 48 对、q6_k 48 对（confirmatory 仅用有效对）
