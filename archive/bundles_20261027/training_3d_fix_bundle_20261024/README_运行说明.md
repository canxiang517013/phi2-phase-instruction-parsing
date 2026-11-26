# 3D 控制器修复 + 执行器滞后 · 3-seed 对照包（2026-10-24）

## 背景

10-seed 完整协议（`results/3d_paper_10seeds/`）显示 5 种方法在 3D 任务上不可区分。
机制审计发现两个实现问题（详见 `docs/实验记录_撤回_3seed_3D优势_20261024.md`）：

1. **晚期通道 100% 失效**：late 白名单只允许 `w_position`、`w_formation`，但提示词仍列出
   `w_success`、`entropy_coef`（标 `[not_allowed]`）。LLM 每轮都提议后两者，
   172/172 次被过滤 → late 阶段 0 条生效更新。
2. **late 触发过早**：指标型相位检测在 ep≈600 就切到 late，
   `episodes_by_phase = {early: 203, mid: 400, late: 1897}`，76% 训练落在失效阶段。

另有一条与迁移性有关的独立问题：训练环境是瞬时变速（`v += a·1.5`），
PX4 速度环实测约 0.73 m/s² 平均爬升、满速约 11 s，3D 策略因此无法直接上仿真。

本包做两件事：

- **控制器修复**（默认关闭，需显式开关）：
  - `--prompt-only-allowed`：提示词只列白名单内参数；
  - `--mid-late-min-episode N`：设置 late 的最早触发集数。
- **执行器滞后模型**（默认关闭）：
  - `--actuator-tau 2.0`（秒）一阶滞后；
  - `--actuator-accel-max 1.3`（m/s²）加速度上限。
  - τ=2.0 复现 per-axis 约 0.73 m/s²、11 s 到 8 m/s（与 PX4 实测一致）。

未加开关时行为与 10-seed 协议完全一致（`test_fix_smoke.py` 会验证 legacy 路径仍为 1.5 m/s 瞬时步进）。

## 文件

| 文件 | 用途 |
|---|---|
| `experiment_core_3d.py` | 修复后的训练脚本（唯一改动文件） |
| `config_reference_3d.json` | 新配置参考（含新增键） |
| `test_fix_smoke.py` | 无 GPU / 无 Ollama 的秒级自检 |
| `run_fix_prompt_3seeds.sh` | Arm A：prompt 修复，phase + baseline ×3 |
| `run_fix_prompt_late_3seeds.sh` | Arm B：prompt 修复 + late≥1600，phase ×3 |
| `run_actuator_3seeds.sh` | Arm C：执行器滞后，phase + baseline ×3 |
| `run_actuator_fix_3seeds.sh` | Arm D（可选）：滞后 + prompt + late 组合，phase ×3 |
| `SHA256SUMS.txt` | 本包文件校验 |

## 运行环境

- 服务器：RTX 4090，conda `mappo3d`（torch 2.5.1+cu121），Ollama `deepseek-r1:14b`
- 先在 `tmux` 里跑，避免 SSH 断开：`tmux new -s mappo3d`
- 上传与解压：

```bash
scp training_3d_fix_bundle_20261024.zip user@server:/home/abc/桌面/syc/
ssh user@server
cd /home/abc/桌面/syc && unzip training_3d_fix_bundle_20261024.zip
cd training_3d_fix_bundle_20261024
sha256sum -c SHA256SUMS.txt
```

## 运行顺序

```bash
# 0) 秒级自检（不需要 GPU/Ollama）
python test_fix_smoke.py

# 1) Arm A：prompt 修复（约 75 min：3 phase × 800s + 3 baseline × 660s）
bash run_fix_prompt_3seeds.sh

# 2) Arm B：prompt 修复 + late 延后（约 40 min，baseline 复用 Arm A）
bash run_fix_prompt_late_3seeds.sh

# 3) Arm C：执行器滞后（约 75 min）
bash run_actuator_3seeds.sh

# 4) 可选 Arm D：组合（约 40 min，baseline 复用 Arm C）
bash run_actuator_fix_3seeds.sh
```

总计约 3.5–4 小时。若只想先判断方向，跑 A + B（约 2 小时）。

## 结果分析与验收

把仓库的 `scripts/analyze_3d_protocol.py` 一起上传，然后：

```bash
python analyze_3d_protocol.py --results-dir results_3d_fix_prompt
python analyze_3d_protocol.py --results-dir results_3d_fix_prompt_late
python analyze_3d_protocol.py --results-dir results_3d_actuator
```

每个目录会生成 `analysis/analysis_summary.md`、`per_seed_extended.csv`、`pairwise_tests.csv`。

**先看三个数**：

1. `late_applied` 是否 > 0（Arm A/B）——这是修复是否生效的硬门槛；
2. `late_calls` 与 `episodes_by_phase.late`（Arm B）——late 是否真的落在后段；
3. `pairwise_tests.csv` 里 phase − baseline 的 `p_holm`（8 指标 × 10 对，Holm 校正）。

**判定规则（事先写死，避免事后挑指标）**：

- 若 `late_applied == 0`：修复未生效，先查 prompt/白名单，不得解释为“相位语义无效”。
- 若 `late_applied > 0` 且 phase − baseline 在 `final_pairwise_error` 或
  `auc_pairwise_error` 上 p_holm < 0.05 且方向为负：进入 10-seed 复核。
- 若 `late_applied > 0` 但所有指标 p_holm ≥ 0.05：判为“修复后仍无可测优势”，
  3D 按负结果/饱和章节处理，不再加种子。
- 执行器臂（C）的验收与控制器分开：看训练环境成功率是否仍为 100%，
  以及重训后的策略接 AirSim 桥接能否达到“编队 ≤25 m 连续 5 步、跟随 <10 m”。

## 注意

- 不要把本包的运行结果写进 `results_3d_paper_10seeds/`；那是已冻结的 10-seed 协议，
  文件清单见其 `MANIFEST.sha256`。
- 每次运行都会把 `prompt_only_allowed_params`、`mid_to_late.min_episode`、
  `actuator_tau`、`actuator_accel_max` 写进 `experiment_config.json` 和
  `config_snapshot.json`，归档时保留即可追溯。
- `test_fix_smoke.py` 只验证代码路径，不产生可报告结果。
