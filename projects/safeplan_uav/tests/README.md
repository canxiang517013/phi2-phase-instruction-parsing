# tests/：SafePlan-UAV 的测试

> 状态：现行说明（2026-11-27）。

| 文件 | 覆盖什么 |
|---|---|
| `test_repair_pilot_a_v03.py` | v0.3 数据集的完整性、划分、已披露的模板重叠，以及 `repair_pilot_a_v0.3_manifest.sha256` 里的哈希是否仍然有效 |
| `test_repair_pilot_dataset_v02.py`、`_v021.py` | v0.2、v0.2.1 的完整性与泄漏 |
| `test_direction_pilot.py` | 通信 pilot 的扩展臂 |

在仓库根运行，`pytest.ini` 已包含本目录：

```bash
python -m pytest -q
python -m pytest projects/safeplan_uav/tests -q
```

四个文件都是搬迁前写的，用 `ROOT = Path(__file__).resolve().parents[1]` 定位 `datasets/`。项目目录镜像了仓库根的目录名，所以它们**未经修改**即可通过。测试里从仓库根导入 `src.common`、`scripts.run_direction_pilot`，这两部分由 `pytest.ini` 的 `pythonpath = .` 提供。

与 SafePlan 相关但放在仓库根 `tests/` 的测试（它们测的是公共代码，不是本项目）：`test_repair_operators.py`、`test_assignment_repair.py`、`test_post_validator.py`、`test_safety_boundaries.py`、`test_split_leakage_audit.py`。

## 没有覆盖的

整条评测链、训练脚本、全部审计脚本。评测链的复现靠重跑脚本后比对产物，见 `evaluation/README.md`。
