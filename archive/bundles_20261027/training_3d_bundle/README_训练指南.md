# 3D 多无人机编队 MAPPO 训练包（Linux 服务器版，2026-10-22 优化版）

本目录是 `src/training/experiment_core_3d.py` 的**自包含快照**，只依赖 Python 包，不依赖仓库其他文件，拷到 Linux 服务器即可运行。

这一版针对上一轮 2500 集全任务成功率 0% 的问题做了系统性优化：修正编队几何、加入 leader 运动课程、回报归一化、速度匹配奖励、PPO minibatch、熵上限和最佳 checkpoint。主机端 400 集 probe 已达到 **73% 全任务成功率、跟随误差 4.1 m、编队误差 3.4 m**（原版 2500 集为 0%）；确定性回放最佳 checkpoint 的编队后误差 2.7 m、零碰撞。

## 0. 先说明：这里没有外部训练数据集

训练数据不是预先准备的文件，而是由环境**在线生成**的：

- 4 架跟随者 + 1 架虚拟 leader，固定起点、固定航路、正四面体编队；
- 每个 episode 从 `env.reset()` 重新采样（本配置关闭了起点随机化，随机性来自动作采样与网络初始化）；
- `--seeds` 控制随机流，同一 seed 下不同方法看到相同环境序列，便于配对比较；
- 每次运行会自动把完整配置写入 `results/<method>_seed<seed>/config_snapshot.json`。

因此“整理训练数据”实际是固定三件事：**代码版本、种子列表、配置快照**。本包把三者都固化了。

## 1. 目录内容

| 文件 | 用途 |
|---|---|
| `experiment_core_3d.py` | 训练主程序（环境 + MAPPO + PPO + 相位控制器 + 报告） |
| `requirements.txt` | Python 依赖 |
| `check_environment.py` | 环境自检：依赖、CUDA、磁盘、环境维度 |
| `run_smoke_check.sh` | 冒烟检查：2 episode baseline，约 1 分钟 |
| `run_probe_optimized.sh` | **优化验收 probe：400 集，约 3-8 分钟** |
| `run_baseline_3seeds.sh` | Baseline MAPPO × 3 seeds |
| `run_phase_aware_3seeds.sh` | Phase-aware LLM × 3 seeds（需 Ollama） |
| `run_all_5methods_10seeds.sh` | 论文完整协议：5 方法 × 10 seeds |
| `config_reference_3d.json` | 默认配置快照（由 `BASE_CFG` 导出） |

默认种子：`21 618 2024`（前三个预注册种子）。论文完整协议使用：`21 618 2024 7 999 31415 456 789 555 8888`。

## 2. 服务器环境准备

```bash
# 1) 建环境（Python 3.10 或 3.11）
conda create -n mappo3d python=3.11 -y
conda activate mappo3d

# 2) 安装 CUDA 版 PyTorch（按服务器驱动选择，下面是 CUDA 12.1 示例）
pip install torch --index-url https://download.pytorch.org/whl/cu121

# 3) 安装其余依赖
pip install -r requirements.txt

# 4) 自检
python check_environment.py
```

`check_environment.py` 会打印 CUDA、GPU 型号、观测/状态维度和新的 3D 参数。若 CUDA 不可用，训练会退回 CPU。

> 不需要 `git clone`，也不需要仓库其他目录。`experiment_core_3d.py` 是单文件程序。

## 3. Ollama 准备（只有 LLM 方法需要）

`baseline`、`rule_based`、`random_matched` 不需要 Ollama；`phase_aware` 和 `uniform_matched` 需要。

```bash
# 安装（若无 ollama）
curl -fsSL https://ollama.com/install.sh | sh

# 启动服务（默认 11434）
ollama serve &

# 拉取默认模型
ollama pull deepseek-r1:14b

# 验证
curl -s http://127.0.0.1:11434/api/tags
```

如果服务器不能直连 Ollama 模型库，可先在有网的机器上下载 GGUF，再在服务器上用 Modelfile 导入：

```bash
cat > Modelfile <<'EOF'
FROM /data/models/deepseek-r1-14b.Q4_K_M.gguf
EOF
ollama create deepseek-r1:14b -f Modelfile
```

用其他模型时，训练命令加 `--llm-model <name>` 即可，脚本不绑定具体模型。

## 4. 拷贝到服务器

```bash
# 方式 A：scp 整个目录
scp -r training_3d_bundle user@server:/data/

# 方式 B：先打包再传
# Windows PowerShell: Compress-Archive -Path training_3d_bundle -DestinationPath training_3d_bundle.zip
scp training_3d_bundle.zip user@server:/data/
ssh user@server 'cd /data && unzip training_3d_bundle.zip'
```

U 盘拷贝也可以。Linux 上首次运行前加执行权限：

```bash
cd /data/training_3d_bundle
chmod +x *.sh
```

## 5. 冒烟与优化验收（必须先做）

### 5.1 冒烟

```bash
bash run_smoke_check.sh
```

它会先跑 `check_environment.py`，再跑 2 个 episode 的 baseline（CPU，约 1 分钟）。看到 `Total wall-clock time` 和 `Results written to` 即成功。

### 5.2 优化验收 probe（关键）

```bash
DEVICE=cuda bash run_probe_optimized.sh
```

等价命令：

```bash
python experiment_core_3d.py \
  --results-dir results_3d_probe_opt \
  --methods baseline \
  --seeds 21 \
  --episodes 400 \
  --episode-len 600 \
  --curriculum-static-episodes 100 \
  --curriculum-forced-start-step 150 \
  --device cuda
```

这个 probe 把静态课程缩短到 100 集，用来在 400 集内看到跟踪和成功。验收标准（第 300–400 集滚动窗口）：

- 编队获取率 `ACQ100 > 80%`
- 跟随误差 `< 10 m`
- `FULL100` 出现非零，理想 `> 50%`

主机端 CPU 实测（seed 21，静态阶段 100 集）：第 200 集获取率 96%、跟随 20.7 m；第 300 集获取率 100%、跟随 9.4 m、成功 13%；第 400 集成功 **73%**、跟随 4.1 m、编队 3.4 m。确定性回放 `actor_best.pth`：第 62 步编队、第 540 步到达、编队后误差 2.7 m、零碰撞。

**如果 probe 没达到标准，先不要开正式 3 种子训练**，把 `results_3d_probe_opt/baseline_seed21/results.json` 和 `logs/probe_opt_*.log` 发回分析。

## 6. 正式训练命令

### 6.1 Baseline × 3 seeds（不需要 Ollama）

```bash
nohup bash run_baseline_3seeds.sh > logs/baseline_nohup.log 2>&1 &
# 或 tmux 中直接: bash run_baseline_3seeds.sh
```

等价命令：

```bash
python experiment_core_3d.py \
  --results-dir results_3d \
  --methods baseline \
  --seeds 21 618 2024 \
  --episodes 2500 \
  --episode-len 600
```

默认课程：前 400 集 leader 静止（只学编队），第 401 集起在每集第 150 步开始以 6 m/s 移动，1400 集后 8 m/s，2000 集后 10 m/s。**前 400 集 `FULL100=0%` 是正常的**，不要据此判断失败。

### 6.2 Phase-aware LLM × 3 seeds（需要 Ollama）

```bash
bash run_phase_aware_3seeds.sh
```

等价命令：

```bash
python experiment_core_3d.py \
  --results-dir results_3d \
  --methods phase_aware \
  --seeds 21 618 2024 \
  --episodes 2500 \
  --episode-len 600 \
  --ollama-url http://127.0.0.1:11434 \
  --llm-model deepseek-r1:14b
```

### 6.3 合并两套结果、生成对比报告

两种方法跑完后，用**同一个 results-dir** 再执行一次，`--resume` 会跳过已完成的运行，只重新汇总：

```bash
python experiment_core_3d.py \
  --results-dir results_3d \
  --methods phase_aware baseline \
  --seeds 21 618 2024 \
  --episodes 2500 \
  --episode-len 600 \
  --resume
```

注意：报告文件（`summary_metrics.csv`、`fig_*.png`）写在 results-dir 根目录。**最后一次汇总命令包含哪些方法，报告就只含哪些方法**。

### 6.4 消融/对照方法

```bash
# rule_based：不需要 Ollama，建议与 phase_aware 同批跑，作为 LLM 的对照
python experiment_core_3d.py --results-dir results_3d \
  --methods rule_based --seeds 21 618 2024

# uniform_matched：需要 Ollama，且必须先有 phase_aware 的 matched_schedule
# random_matched：不需要 Ollama，但也必须先有 phase_aware 的 matched_schedule
python experiment_core_3d.py --results-dir results_3d \
  --methods uniform_matched random_matched --seeds 21 618 2024
```

### 6.5 论文完整协议（5 方法 × 10 seeds）

```bash
tmux new -s mappo3d
bash run_all_5methods_10seeds.sh
```

执行顺序固定为 `phase_aware → baseline → uniform_matched → random_matched → rule_based`。

## 7. 输出文件说明

每个 `results_3d/<method>_seed<seed>/` 下：

| 文件 | 含义 |
|---|---|
| `results.json` | 该次运行的全部指标、优化 profile、归一化 std、最佳 checkpoint 信息 |
| `config_snapshot.json` | 本次运行的完整配置，论文附录可直接引用 |
| `actor_best.pth` | **按滚动 100 集成功率/跟随误差选出的最佳 actor（部署优先用它）** |
| `best_checkpoint.json` | 最佳 checkpoint 的 episode、滚动成功率、跟随误差 |
| `actor_final.pth` / `critic_final.pth` | 最终网络（可能不是最佳，见上） |
| `matched_schedule.json` | 仅 phase_aware 生成，供 matched 基线复用 |
| `llm_calls.jsonl` / `random_calls.jsonl` / `rule_calls.jsonl` | 每次干预的输入、输出、延迟、是否接受 |
| `tensorboard/` | TensorBoard 事件 |
| `actor_ep*.pth` / `critic_ep*.pth` | 每 500 episode 的检查点 |

结果根目录：

| 文件 | 含义 |
|---|---|
| `experiment_config.json` | 本次汇总运行的配置 |
| `per_seed_metrics.csv` | 每个方法 × 种子一行 |
| `summary_metrics.csv` / `.json` | 均值 ± 样本标准差（ddof=1） |
| `fig_training_position_error.png` | 训练收敛曲线 |
| `fig_first_success.png` / `fig_stable_breakthrough.png` | 首次成功 / 稳定突破 |
| `fig_final_*.png` | 最终成功率、跟随误差、编队误差、干预次数 |

TensorBoard：

```bash
tensorboard --logdir results_3d --port 6006 --bind_all
```

## 8. 耗时与资源

- 网络很小（Actor 64×64，Critic 256×256），显存占用通常 < 1 GB。
- 单 episode 600 步；PPO 4 epochs + minibatch 256，比旧版计算量大约 2–3 倍。
- 主机端 CPU 实测 400 集约 5–8 分钟；RTX 4090 预计 2–4 分钟。
- 2500 集/种子预计 15–30 分钟（baseline），phase_aware 另加 Ollama 调用（约 5–6 s/次，每 30–100 集一次）。
- 3 seeds 建议预留 2–3 小时（含 phase_aware）；10 seeds 约半天到一天。

## 9. 中断与续跑

- `--resume` 只跳过**已经写出 `results.json`** 的运行；
- 如果某个 run 在 2500 集中途被中断，不会从第 N 集续训，会从头重跑该 run；
- 长任务请放 tmux/nohup，并保留 `logs/`；
- 失败实验不要删除，换 `--results-dir` 重跑，旧目录留作审计。

## 10. 3D 相对 2D 的关键配置（2026-10-22 版）

| 项 | 2D 原版 | 3D 优化版 |
|---|---|---|
| 观测维度 | 14 | 20 |
| 全局状态维度 | 22 | 32 |
| 动作维度 | 2 | 3 |
| 编队 | 圆周（半径 60） | 正四面体（外接球半径 60，边长 ≈ 98 m） |
| 目标分配 | 固定索引 | **就近象限重排 `[0,2,3,1]`** |
| leader 起点 → 终点 | `[0,0]` → `[200,200]` | **`[0,0,40]` → `[200,200,45]`** |
| 跟随者起点 | 平面四角 | `z=10` 的四角 |
| 高度范围 | 无 | **2–100 m** |
| episode 长度 | 500 | **600** |
| 编队完成阈值 | 20 m | 25 m |
| leader 运动 | 编队完成后 10 m/s | **课程：前 400 集静止；之后 6→8→10 m/s，第 150 步强制开始** |
| 回报 | 位置 + 编队 + 成功 | 增加 **速度匹配项** `0.08·||v_i - v_leader||²`，并按 running std 归一化 |
| PPO | 2 epochs，全 batch，value clip 0.5 | **4 epochs，minibatch 256，value clip 关闭（回报已归一化）** |
| action std | 初始 1.0 | **初始 0.6（log_std=-0.5），熵系数上限 0.003** |
| 模型选择 | 只存 final | **同时存 `actor_best.pth`** |

## 11. 论文记录清单（每次训练都记）

- 日期、服务器主机名、GPU 型号与驱动/CUDA 版本；
- 代码提交号（本包对应仓库 commit）；
- 命令全文（脚本已自动写入 `logs/*.log` 开头）；
- 种子列表、`episodes`、`episode_len`；
- `results.json` 里的 `optimization_profile`（课程、几何、归一化、minibatch 等）；
- Ollama 模型名与量化版本（若跑 LLM 方法）；
- 结果目录路径；
- 异常与失败原因（不要删除失败 run）。

## 12. 常见问题

**Q: 前 400 集 `FULL100=0%`，是不是又失败了？**
A: 不是。默认课程前 400 集 leader 静止，只学编队；第 401 集起才进入移动跟踪阶段。看 `ACQ100` 和 `error` 是否下降，不要只看 success。

**Q: 报 `--device requests CUDA, but torch.cuda.is_available() is False`**
A: 装的是 CPU 版 torch，或驱动不可见。按第 2 节重装 CUDA 版，或去掉 `--device cuda`。

**Q: phase_aware 报 `Ollama is unavailable`**
A: `ollama serve` 没启动、端口不对，或模型名不存在。先用 `curl http://127.0.0.1:11434/api/tags` 验证。程序故意 fail-fast，不会把 LLM 方法偷偷跑成 baseline。

**Q: 只跑了 1 个种子会怎样？**
A: 可以跑，程序会打印警告。论文主实验要求至少 10 个种子；3 个种子只用于趋势验证和调参。

**Q: 图里的中文/负号显示异常？**
A: 图内文字是英文；服务器缺 Arial 时会自动回退到 DejaVu Sans，不影响结果。

**Q: 可以改无人机数量吗？**
A: 环境支持 N≠4（自动使用 Fibonacci 球面编队），但本训练包和论文协议固定 N=4。改 N 会同时改变 obs/state 维度和编队几何，需要单独做消融并记录。

## 13. 2026-10-22 优化内容（相对上一版）

1. **几何修正**：四面体顶点按就近象限重排 `[0,2,3,1]`，初始最大距离 192 m→113 m；leader 高度 20→40 m、目标 25→45 m，`max_altitude` 80→100 m，消除两个目标点低于 `min_altitude` 导致的 16.6 m 不可达误差。
2. **课程**：前 400 集 leader 静止；之后每集第 150 步强制开始移动，速度 6→8→10 m/s。解决“不会编队→永远见不到移动 leader→学不会跟踪”的死锁。
3. **回报归一化**：按 running reward std 归一化，critic loss 从 1e6–1e7 降到约 5（主机 probe 实测），`value_clip` 关闭。
4. **速度匹配奖励**：编队完成后加 `-0.08·||v_i - v_leader||²`，解决纯位置反馈的 66 m 稳态滞后。
5. **PPO 稳定化**：critic 256 宽、critic lr 3e-4、actor lr 1e-4、4 epochs、minibatch 256、`log_std_init=-0.5`、`entropy_coef` 上限 0.003。
6. **最佳 checkpoint**：按滚动 100 集成功率/跟随误差保存 `actor_best.pth`，避免使用退化的 final。
7. **相位/LLM**：同一参数 100 集内不重复改；early 阶段允许 `w_formation`；相位按集数兜底（800/1800），避免指标卡住永远进不了 late。
8. **ablation 开关**：`--no-curriculum`、`--no-reward-norm`、`--velocity-weight`、`--log-std-init`、`--ppo-epochs`、`--minibatch-size`、`--actor-lr`、`--critic-lr`。

上一轮的旧结果仍保留在 `返还主机_20261022/`，不要覆盖；新实验请用新的 `results_3d_next` 或 `results_3d` 空目录。
