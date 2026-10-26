# 第三轮：归因对照（F/G）+ 执行器降速 probe（2026-10-24）

## 为什么需要第三轮

第二轮 Arm E（prompt 带边界 + late 阈值 0.3%）的 10-seed 结果：

- 机制成功：late 咨询 82 次、生效 82 次（100%），越权 0；
- 但性能显著变差：最终编队误差 2.416 vs baseline 1.613 m，Δ=+0.803，`p_holm=0.0044`，10/10 种子更差；
- 表面结论是“late 干预有害”，但**这个归因不成立**，因为 Arm E 同时改了两件事（prompt 显示边界、late 阈值 0.3%）。

归因证据（见 `docs/3D第二轮实验结果与归因_20261024.md`）：

| 指标 | Arm B（无 bounds，late 不生效） | Arm E（有 bounds，late 生效） |
|---|---|---|
| mid 阶段 `w_success` 更新 | 减少 18 / 增加 4 | **增加 44** / 减少 27 |
| 训练末 `w_success` | 5.8–6.8 | **9.1–18.4** |
| 编队误差（3 seeds） | 1.246 m | 3.08 m |

E 的 `w_success` 与编队误差相关 r=0.78（p=0.0073）；而每个 run 的 late 更新次数几乎恒定（8–9 次），与误差无相关（r=0.01）。所以退化更可能来自 **bounds 提示改变了 mid 阶段的 `w_success` 走向**，而不是 late 更新本身。必须做 2×2 对照才能下结论。

## 两个对照臂

| 臂 | prompt | late 阈值 | late 是否生效 | 对照目的 |
|---|---|---|---|---|
| B（已有） | 无 bounds | 1.0% | 否 | 锚点 1.246 m |
| E（已有） | 有 bounds | 0.3% | 是 | 锚点 2.416 m（10 seeds） |
| **F（新）** | 无 bounds | 0.3% | 是 | 隔离 late 阈值 |
| **G（新）** | 有 bounds | 1.0% | 否 | 隔离 bounds 提示 |

F 与 B 只差 late 阈值；G 与 E 只差 late 阈值。两组各 3 seeds、约 40 min。

### 判定矩阵

| F 结果 | G 结果 | 归因 |
|---|---|---|
| 接近 B（1.2–1.5 m） | 接近 E（>2.5 m） | **bounds 提示有害**，late 无罪 |
| 接近 E | 接近 B | **late 更新有害**，bounds 无罪 |
| 都接近 E | 都接近 E | 两者都有害或存在交互 |
| 都接近 B | 都接近 B | E 的退化来自其他交互或种子效应（但 E 是 10/10，可能性低） |

## 执行器降速 probe

第二轮 probe 结果：forced_start 400 → ACQ=0%；forced_start 600 → ACQ=100%、FULL=0%。说明起步时机不是主因，**leader 速度（6/8/10 m/s）相对 0.73 m/s² 加速度仍然太快**。

本轮 probe 固定 `forced_start=600`、`tau=2.0`，把课程速度整体乘 0.5 / 0.7：

- `speed05`：leader 3/4/5 m/s；
- `speed07`：leader 4.2/5.6/7 m/s。

判定：FULL100 > 0 → 速度是主因，选该 scale 跑 3 seeds；FULL 仍 0 但 ACQ=100% → 需要动作前馈/平滑，或继续降到 0.3。

## 文件

| 文件 | 用途 |
|---|---|
| `experiment_core_3d.py` | 新增 `--prompt-hide-bounds` 与 `--curriculum-speed-scale` |
| `config_reference_3d.json` | 新配置参考 |
| `test_round3_smoke.py` | 秒级自检 |
| `run_armF_nobounds_late03_3seeds.sh` | Arm F（无 bounds + late 0.3%） |
| `run_armG_bounds_nolate_3seeds.sh` | Arm G（有 bounds + late 1.0%） |
| `run_actuator_speed_probe.sh` | 降速 probe（scale 0.5 / 0.7） |
| `SHA256SUMS.txt` | 本包校验 |

## 运行

```bash
tmux new -s mappo3d
cd training_3d_round3_bundle_20261024
sha256sum -c SHA256SUMS.txt
python test_round3_smoke.py

bash run_armF_nobounds_late03_3seeds.sh   # 约 40 min
bash run_armG_bounds_nolate_3seeds.sh     # 约 40 min
bash run_actuator_speed_probe.sh          # 约 22 min
```

分析与比较：

```bash
python analyze_3d_protocol.py --results-dir results_3d_armF_nobounds_late03
python analyze_3d_protocol.py --results-dir results_3d_armG_bounds_nolate
```

baseline 取 `results_3d_fix_prompt` 的同 seed 结果；3 seeds 仍不可能判显著（置换最小 p=0.25），本轮只看**方向与机制**，不写 p 值结论。

## 注意

- 本轮结果只用于归因，不作为 10-seed 主结果；
- 如果 F/G 显示 bounds 提示是主因，则 Arm E 的负结果应改写为“prompt 边界展示诱发了 mid 阶段权重漂移”，而不是“相位语义有害”；
- 如果 F 显示 late 更新有害，才可以把“晚期 LLM 干预损害编队精度”作为负结果主张，并考虑 10 seeds 复核。
