# 服务器运行包：Arm F / Arm G / 执行器降速 probe（2026-10-27）

## 这个包是做什么的

对应《下一周科研工作计划》10/27 与 10/28 的工程任务：

| Arm | 配置 | 目的 | 预计耗时 |
|---|---|---|---|
| F | 无 bounds 提示 + late 阈值 0.3% | 隔离“late 阈值/更新”的影响 | 约 40 min |
| G | 有 bounds 提示 + late 阈值 1.0% | 隔离“bounds 提示”的影响（late 不生效） | 约 40 min |
| probe | 执行器速度乘 0.5 / 0.7，forced_start=600 | 找全程完成率 > 0 的速度边界 | 约 22 min |

包内已带 **baseline 三个种子**（21/618/2024，来自第一轮 `results_3d_fix_prompt` 的同配置结果），分析时不需要重跑 baseline。

## 文件

| 文件 | 用途 |
|---|---|
| `experiment_core_3d.py` | 训练脚本（含 `--prompt-hide-bounds`、`--curriculum-speed-scale`） |
| `analyze_3d_protocol.py` | 配对分析（支持 `--extra-dir` 合并 baseline） |
| `test_round3_smoke.py` | 秒级自检（prompt/阈值/执行器/legacy） |
| `check_late.py` | 打印每个 run 的 late 咨询/生效数 |
| `run_armF_nobounds_late03_3seeds.sh` | Arm F |
| `run_armG_bounds_nolate_3seeds.sh` | Arm G |
| `run_actuator_speed_probe.sh` | 降速 probe（0.5 / 0.7） |
| `run_all_remaining.sh` | 一键：自检 → F → G → probe → 分析 |
| `analyze_F_G.sh` | 用包内 baseline 做 F/G 配对分析 |
| `baseline_3seeds/baseline_seed{21,618,2024}/` | baseline 结果（results.json.gz + config） |
| `SHA256SUMS.txt` | 包内校验 |

## 运行步骤

```bash
# 1) 用 XFTP 把 server_pkg_20261027.zip 上传到 /home/abc/桌面/syc/
cd /home/abc/桌面/syc
unzip -o server_pkg_20261027.zip
cd server_pkg_20261027

# 2) 环境
conda activate mappo3d
# Ollama 需在跑，且已有 deepseek-r1:14b：
curl -s http://127.0.0.1:11434/api/tags | grep deepseek

# 3) 校验与自检
sha256sum -c SHA256SUMS.txt
python test_round3_smoke.py          # 期望 ALL PASS

# 4) 一键跑完（约 1.7 h）
bash run_all_remaining.sh
```

也可以分开跑：

```bash
bash run_armF_nobounds_late03_3seeds.sh
python check_late.py results_3d_armF_nobounds_late03
bash run_armG_bounds_nolate_3seeds.sh
python check_late.py results_3d_armG_bounds_nolate
bash run_actuator_speed_probe.sh
bash analyze_F_G.sh
```

## 结果怎么看

1. **机制门槛**：Arm F 的 `late_applied` 应该 > 0；Arm G 应该 = 0（阈值 1.0% 挡住）。
2. **性能对照**（3 seeds，只写方向，不写显著性）：

| 对照 | 编队误差 | late 生效 |
|---|---|---|
| B（已有） | 1.246 m | 0 |
| E（已有，3 seeds） | 3.08 m | 有 |
| F（本包） | 待测 | 待测 |
| G（本包） | 待测 | 0 |

- F 接近 B → bounds 提示是 E 退化的主因；
- F 接近 E → late 更新本身有害；
- G 接近 E → bounds 提示确实会改变 mid 的 `w_success` 走向。

3. **probe**：看 `results_3d_actuator_speed05/07` 日志里 `FULL100` 是否出现非零；若 0.5 仍为 0，下一步要动作前馈/平滑。

## 需要回传的内容

把以下目录/文件打包（zip 即可，文本产物不大）：

```
results_3d_armF_nobounds_late03/
results_3d_armG_bounds_nolate/
results_3d_actuator_speed05/
results_3d_actuator_speed07/
logs/
analysis_armF/
analysis_armG/
```

`.pth` 权重不用回传（和之前一样，只回传 `results.json`、`config_snapshot.json`、`llm_calls.jsonl`、`matched_schedule.json`、`best_checkpoint.json` 即可；如果直接整目录打包也可以，我这边会只取文本）。

## 注意

- 所有文件都放在 `/home/abc/桌面/syc/` 内，不要写到桌面其他人的目录。
- 结果目录是新建的，不会覆盖第一轮/第二轮的结果。
- 脚本带 `--resume`，中途断了重跑同一条命令会跳过已完成的 run。
- `run_all_remaining.sh` 中任一步失败会停止；看控制台最后的 `=====` 标记判断停在哪一步。
- 3 seeds 下置换检验最小双侧 p=0.25，本轮只做机制归因与方向判断，不写显著性结论。
