# tests/：公共模块与仓库工具的测试

> 状态：现行说明（2026-11-27）。基线：`.venv`（Python 3.12）157 passed / 1 skipped，其中 11 个是 2026-11-27 新增的工具回归测试；重构前的基线是 146 passed / 1 skipped（Anaconda base 147 passed）。

## 运行

在仓库根目录。`pytest.ini` 的 `testpaths` 同时包含本目录和 `projects/safeplan_uav/tests`：

```bash
python -m pytest -q                                   # 全部
python -m pytest tests -q                             # 只有本目录
python -m pytest projects/safeplan_uav/tests -q       # 只有 SafePlan-UAV 的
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
| `test_game_3v3.py` | 3v3 三维追逃环境 |
| `test_control_math_3d.py` | 3D 动作平滑与前馈数学 |
| `test_lmucs_adapter.py` | LMUCS 适配器的解析、schema 与 few-shot 构造 |
| `test_path_map.py` | `tools/path_map.py` 的路径替换与可逆性判定、`tools/check_doc_links.py` 的相对链接解析 |

这里测的是**公共代码**，不属于任何一条论文线。`test_repair_operators.py` 与 `test_split_leakage_audit.py` 读取 SafePlan-UAV 的冻结数据集来当 fixtures，路径写作 `projects/safeplan_uav/datasets/…`。数据集自己的测试在 `projects/safeplan_uav/tests/`（v0.2、v0.2.1、v0.3 的完整性与泄漏，通信 pilot 的扩展臂），见 [`../projects/safeplan_uav/tests/README.md`](../projects/safeplan_uav/tests/README.md)。

## 没有覆盖的

- 两条训练脚本（`train_qlora.py`、`train_qwen05b_repair_sft_smoke_v03_20261119.py`）
- 整条评测链、测试集生成器、泄漏校验
- 所有 ROS 节点与全部 shell 脚本
- 师兄仓库的复现脚本
- `tools/` 里的清单生成、换行审计和项目脚本启动器

`src/evaluation/` 下不含有 `def test_` 的 `test_*.py` 不是 pytest 测试，不会被收集。
