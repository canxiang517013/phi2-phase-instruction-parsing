# tests/：公共模块的测试

> 状态：现行说明（2026-11-26）。基线：`.venv`（Python 3.12）146 passed / 1 skipped；Anaconda base（Python 3.13）147 passed。

## 运行

在仓库根目录：

```bash
python -m pytest tests -q
```

`pytest.ini` 已把仓库根加入 `sys.path`，测试直接 `from src.common ...`、`from scripts.<模块> import ...`。

## 测试文件

| 文件 | 覆盖什么 |
|---|---|
| `test_safety_boundaries.py` | 安全层边界修复的回归（P0-4） |
| `test_repair_operators.py` | 确定性修复算子 |
| `test_assignment_repair.py` | `ASSIGNMENT_REPAIR` 算子（v2 规则） |
| `test_post_validator.py` | 语义后置校验 `PV-1..4`、`PV-6a/6c` |
| `test_split_leakage_audit.py` | 切分泄漏的硬断言 |
| `test_repair_pilot_dataset_v02.py`、`_v021.py` | repair 数据集 v0.2、v0.2.1 的完整性与泄漏 |
| `test_repair_pilot_a_v03.py` | v0.3 的完整性、划分与已披露的模板重叠 |
| `test_direction_pilot.py` | 通信 pilot 的扩展臂 |
| `test_game_3v3.py` | 3v3 三维追逃环境 |
| `test_control_math_3d.py` | 3D 动作平滑与前馈数学 |
| `test_lmucs_adapter.py` | LMUCS 适配器的解析、schema 与 few-shot 构造 |

## 没有覆盖的

- 两条训练脚本（`train_qlora.py`、`train_qwen05b_repair_sft_smoke_v03_20261119.py`）
- 整条评测链、测试集生成器、泄漏校验
- 所有 ROS 节点与全部 shell 脚本
- 师兄仓库的复现脚本

`src/evaluation/` 下不含有 `def test_` 的 `test_*.py` 不是 pytest 测试，不会被收集。
