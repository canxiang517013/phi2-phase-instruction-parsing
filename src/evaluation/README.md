# src/evaluation/：Phi-2 评测体系（AST 线）

> 状态：现行说明（2026-11-26）。**本目录有多个脚本的路径解析是坏的**，见"已知问题"。

## 模块分组

| 组 | 模块 | 作用 |
|---|---|---|
| 评测执行 | `eval_run.py` | P0-2 一键评测：六项指标加鲁棒性行为分类，跑 600 条冻结测试集 |
| | `run_matrix.py` | 跑批：5 档量化 × 3 个测试集 |
| | `isolation_check.py` | 训练集与测试集的泄漏校验 |
| | `matrix_stability_check.py` | 固定 seed 前后两次运行的一致性对比 |
| | `p0_deep_dive.py` | 从指标反查代码与设计根因 |
| | `run_comm_pilot.py` | P1 通信故障注入的离线 pilot |
| 测试集生成 | `gen_testset.py` | 生成鲁棒性评测集 `robust_160` |
| | `gen_causal.py` | 生成因果消融集 `causal_240` |
| | `gen_g7_trainset.py` | 生成长上下文训练集 `g7_long_120` |
| 外部基线 | `lmucs_adapter.py` | 让 LMUCS 的 Q4 模型跑在本项目的测试集上 |
| 基准与早期验证 | `benchmark.py`、`benchmark_gguf.py`、`benchmark_matrix.py` | 4-bit、GGUF 推理测评与延迟—精度矩阵 |
| | `phase_verify.py`、`phase_verify_v3.py`、`phase_verify_v4.py` | 相位条件化微调效果的分轮验证 |
| | `context_compression.py` | 相位标签、完整态势与基准的对照 |
| 离线对拍 | `test_bridge_math.py`、`test_bridge_math_3d.py`、`test_offmanifold_orbit.py`、`test_primitive_delivery.py` | 桥接数学的逐步对拍与回归探针。**是手动自检脚本，不含 pytest 用例** |

## 与顶层 `evaluation/` 的关系

`src/evaluation/eval_run.py`、`lmucs_adapter.py`、`run_matrix.py`、`p0_deep_dive.py`，以及 `scripts/` 下的 `eval_ollama_baseline.py`、`sanity_subset.py`，都在运行时导入顶层 `evaluation/eval_run.py` 里的判定函数（`try_json`、`judge_basic`、`judge_phase` 等）。**顶层 `evaluation/` 是被依赖的活代码，不是归档目录。**

## 已知问题：路径解析

2026-10-15 的重构把文件从 `evaluation/` 移到了 `src/evaluation/`，但多数脚本仍假设"上溯一级是仓库根"：

```python
HERE = os.path.dirname(os.path.abspath(__file__))   # src/evaluation
ROOT = os.path.dirname(HERE)                          # 得到 src/，而不是仓库根
```

受影响的脚本：`isolation_check.py`、`run_matrix.py`、`gen_testset.py`、`gen_causal.py`、`gen_g7_trainset.py`、`p0_deep_dive.py`、`matrix_stability_check.py`、`run_comm_pilot.py`。顶层 `evaluation/gen_testset.py` 则仍从 `scripts/` 导入已经移到 `src/common/` 的 `phase_rules`。

后果举例：`isolation_check.py` 找不到训练文件后会直接 `continue`，**静默跳过全部训练集**——而它是守护 P0-2"零泄漏"结论的唯一代码。现存最早的那份 `evaluation/isolation_manifest.json` 生成于重构之前。

以上是对代码的静态核查结论，尚未实跑验证。修复排在 AST 线归位时进行，每个脚本配一条"路径能解析到实际文件"的测试。`docs/engineering/README.md` 里"P10 已解决"的说法只对补回三个文件成立，不对路径成立。

## 四处定义的飞行包络

`eval_run.py`、`gen_testset.py`、`lmucs_adapter.py` 各自定义了 `ENVELOPE`，允许的 `uav_ids` 是 1–5；`src/common/safety_layer.py` 已扩到 1–6。统一之前，评测侧与安全侧的"合法"不是同一个概念。
