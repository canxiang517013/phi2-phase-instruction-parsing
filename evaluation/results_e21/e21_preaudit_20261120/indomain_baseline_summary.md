# E21 in-domain 基线（三个再生成 Q8_0 构建 × phase_200/basic_240）

- 推理：seed=20261120、max_tokens=70、temp=0.1、同 stop、n_ctx=512、llama-cpp-python 0.3.36 / 4090（与 held-out 正式评测同配置）
- 用途：drop = Acc(in-domain, 同构建) − Acc(held-out, 同构建) 的基线臂；旧 E2 分数为历史参照、分列

| train_seed | suite | n | primary/exact 正确 | % |
|---|---|---|---|---|
| 20261027 | phase | 200 | 186 | 93.0 |
| 20261027 | basic | 240 | 240 | 100.0 |
| 20261028 | phase | 200 | 170 | 85.0 |
| 20261028 | basic | 240 | 240 | 100.0 |
| 20261029 | phase | 200 | 131 | 65.5 |
| 20261029 | basic | 240 | 240 | 100.0 |

## 与旧 E2 历史参照（分列，不混用）

- 旧 E2（已删原构建，unfixed 采样）：phase Q8_0 三 seed 186/175/136 (200)
- 本基线（再生成构建，fixed seed）：见上表——差异含构建再生成与采样条件两重因素，解释时如实分列
