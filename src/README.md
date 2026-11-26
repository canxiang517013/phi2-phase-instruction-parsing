# src/：公共代码

> 状态：现行说明（2026-11-26）。逐文件的行数、docstring 与本地依赖见 `docs/overview/inventory/modules.md`。

## 四个子包

| 子包 | 职责 | 主要归属 |
|---|---|---|
| [`common/`](common/README.md) | 相位规则、安全层、修复算子、链路状态机、3D 控制数学。**两条论文线共用的核心库** | 共用 |
| [`evaluation/`](evaluation/README.md) | Phi-2 评测体系：六指标评测、测试集生成、泄漏校验、量化矩阵、LMUCS 适配器 | AST 线 |
| [`training/`](training/README.md) | QLoRA 训练与合并、3D MAPPO 环境、3v3 博弈环境 | AST 线、已退役的 3v3 线 |
| [`nodes/`](nodes/README.md) | ROS 2 节点：`cloud`、`edge`、`referee`、`tools` | 部署层 |

代码按"层"组织而不是按课题组织，这是历史形成的结果。新写的课题专属代码放进 `projects/<name>/`，不再往这里加。

## 怎么导入

`src` 没有 `__init__.py`，是命名空间包。把仓库根放进 `sys.path` 之后即可导入：

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.common.safety_layer import SafetyLayer
```

项目里的脚本通过启动器运行，它会自动处理 `sys.path`：

```bash
python tools/run.py <项目名> scripts/<脚本>.py
```

## 改动之前

**`common/safety_layer.py` 与 `common/repair_operators.py` 的 SHA-256 被多个 `run_meta.json` 记录。** 改动它们，新的文件哈希就和历史运行记录对不上。要改的话：

1. 先确认哪些运行记录引用了它：`grep -rl "safety_layer" results/*/run_meta.json evaluation/*/run_meta.json`。
2. 在决策日志里记一条，说明哪些历史结果对应旧版本。
3. 两条线都受影响：AST 线的安全层结论（claim C）与 SafePlan 线的全部评测都以这个模块为准。

## 已知问题

| 问题 | 位置 | 处理 |
|---|---|---|
| 飞行包络 `ENVELOPE` 有四处定义，且已漂移：`common/safety_layer.py` 允许 1–6 号机，`evaluation/` 里的 `eval_run.py`、`gen_testset.py`、`lmucs_adapter.py` 仍是 1–5 号机 | `common/`、`evaluation/` | 待统一。安全层的 docstring 自称"与 eval_run.ENVELOPE 对齐"，实际不一致 |
| `evaluation/` 下多个脚本把 `src/` 当成仓库根来取路径 | `evaluation/` | 见 [evaluation/README.md](evaluation/README.md)，在 AST 线归位时修复 |
| 四种导入风格并存：完整路径、`from evaluation.eval_run import …`、同目录裸导入、部署包名 `uav_adversarial.*` | 全部 | 不做统一迁移；新代码只用 `from src.<子包> import …` |
| `training/experiment_core_3d.py` 在历史交付包里另有 6 份副本、5 个版本 | `server_pkg_*`、`training_3d_*` | 交付包归档后不再是入口；以 `src/training/` 下的一份为准 |
| 训练脚本与部署节点的桥接常量靠人工对齐 | `training/experiment_core_3d.py`、`nodes/edge/mappo_bridge_math.py` | 两处都有"逐项核对"的注释；改动一侧必须同步另一侧 |
