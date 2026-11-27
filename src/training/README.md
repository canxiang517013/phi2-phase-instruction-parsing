# src/training/：训练

> 状态：现行说明（2026-11-26）。

## 三组内容

### Phi-2 QLoRA 训练链（AST 线）

| 模块 | 作用 |
|---|---|
| `download_model.py` | 下载 `microsoft/phi-2` 基座到 `models/phi-2`，ModelScope 源 |
| `train_qlora.py` | QLoRA 4-bit 微调，默认用 v5 主力数据集，产出 `adapters/dmpc_<版本>/` |
| `train_qlora_v6lc.py` | 长上下文版本的训练脚本，路径写死 |
| `merge_and_quantize.py` | 把 LoRA 合并进基座；**GGUF 量化只打印命令，需要手工执行** |
| `merge_v6lc.py` | 合并 v6lc adapter |
| `setup_cuda_inference.py` | Windows 上编译 llama.cpp 的一次性环境脚本 |

用环境变量切换配置：

```bash
python src/training/train_qlora.py                                  # v5 主力
PHI2_SMOKE=40 python src/training/train_qlora.py                    # 冒烟，产物带 _smoke 后缀
PHI2_DATA=dataset_v6_3.jsonl PHI2_VER=v6_3 python src/training/train_qlora.py
PHI2_QWEN=1 PHI2_VER=qwen05b_v5 python src/training/train_qlora.py  # Qwen2.5-0.5B 基座
```

| 变量 | 含义 |
|---|---|
| `PHI2_DATA` | 训练集文件名（在 `datasets/` 下） |
| `PHI2_VER` | 版本标签，决定 `runs/train_<版本>/` 与 `adapters/dmpc_<版本>/` |
| `PHI2_SEED` | 训练 seed |
| `PHI2_SMOKE` | 只跑指定步数 |
| `PHI2_QWEN` | 用 Qwen2.5-0.5B-Instruct 代替 Phi-2 |

默认超参：LoRA r=8、α=16、dropout 0.05、学习率 2e-4、cosine、400 步、最大长度 256、batch 1×8。

三点要知道：

1. `train_qlora.py` **没有验证集划分**，只用训练集。
2. 它是模块级脚本，**被 import 就会开始训练**。
3. docstring 与日志里有几处过时：用法里写的旧脚本名、第 290 行打印的 `max_steps = 200`（实际是 400）。

### 3D MAPPO（AST 线，已得负结果）

| 模块 | 作用 |
|---|---|
| `experiment_core_3d.py` | 3D 多机 MAPPO 对比实验的全部逻辑：环境、训练、LLM 元控制、评估。约 3000 行 |
| `formation_3d_profiles.py` | 3D 编队几何：`legacy`（半径 60 m）与 `safe60`（半径 20 m） |
| `export_actor_npz.py` | 把 actor 权重导出为 numpy，供 ROS 节点做 numpy 推理 |

`experiment_core_3d.py` 有四十多个命令行参数，另有一份写死的 `BASE_CFG`。

### 3v3 博弈环境（已退役）

| 模块 | 作用 |
|---|---|
| `game_3v3_config.py`、`game_3v3_env.py`、`game_3v3_eval.py` | 纯 Python 的 3v3 三维追逃环境、配置加载、评估与轨迹图 |
| `train_game_3v3.py` | 训练红队 MAPPO，蓝队为规则策略 |

这条线在 2026-11-20 按预注册规则退役：随机化后 3 个 seed 全部无法形成捕获能力，保留为负对照。结果在 `projects/safeplan_uav/results/game_3v3_randomized_3seeds_20261120/`。

## 依赖

GPU 训练在实验室服务器的 conda 环境 `syc_phi2` 里做，版本见 `requirements.txt`。`experiment_core_3d.py` 与 `train_game_3v3.py` 在缺少 matplotlib 时会自动跳过绘图。
