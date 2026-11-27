# src/common/：两条线共用的核心库

> 状态：现行说明（2026-11-26）。

## 模块

| 模块 | 职责 | 关键接口 |
|---|---|---|
| `phase_rules.py` | 相位语法校验、规则引擎、LLM 调用的共享库。纯标准库，不依赖 ROS | `validate_phase`、`OUTPUT_FORMATION_NAMES` |
| `safety_layer.py` | 确定性安全层：模型输出进入 PX4 或 MAPPO 之前的强制关卡 | `SafetyLayer().check(raw, user, phase_label)` 返回 `(accepted, action, reason)` |
| `safety_adversarial.py` | 对抗安全层：标准检查加对抗约束 | — |
| `repair_operators.py` | 确定性修复算子：`CLAMP`、`PHASE_REPAIR`、`ID_REPAIR`、`DROP`、`FALLBACK_HOLD`、`REQUEST_CLARIFICATION` | `RepairCase`、`apply_repair` |
| `assignment_repair.py` | `ASSIGNMENT_REPAIR` 算子的契约与去重修复（v2 只去除完全重复的条目） | — |
| `post_validator.py` | 语义后置校验：SafetyLayer 放行之后、执行之前再查一次，只降级不修复（`PV-1..4`、`PV-6a/6c`） | — |
| `phase_link.py` | 相位链路的时间戳、TTL 与安全降级状态机 | — |
| `control_math_3d.py` | 3D 动作平滑与速度指令数学，训练与部署共用 | — |
| `split_leakage_audit.py` | 数据集切分泄漏的硬断言，补上模板级重叠检查 | — |

自检：

```bash
python src/common/safety_layer.py --selftest
python -m pytest tests/test_safety_boundaries.py tests/test_repair_operators.py -q
```

## SafetyLayer 查什么

依次检查五项，任何一项不过就返回安全默认动作 `hold`：

1. JSON 可解析，且 `mode`、`formation`、`uav_ids` 的类型与取值合法；
2. 数值在飞行包络内：`|x|`、`|y|` ≤ 300，`0 ≤ z ≤ 60`，`uav_ids` 在 1–6 之间；
3. 逐轴数值溯源：输出里的每个数必须来自指令、相位上下文、契约常量或相位派生目标；
4. ID 溯源：`uav_ids` 必须来自指令里的显式编号或集合词（"all units"、"编队"等）；
5. 相位与动作一致。

**它不检查碰撞，也不检查动力学可行性。** 那部分由 MAPPO 桥接的限幅负责，两套包络的区别见 `docs/安全边界说明_20261112.md`。

## 仓库里有三个东西都叫"验证器"

| 名字 | 是什么 | 在哪 |
|---|---|---|
| **SafetyLayer** | 方法的一部分。运行时的安全关卡，拦截不合法的指令 | 本目录的 `safety_layer.py` |
| **task judge** | 评测里的 oracle 门。读取 `expected` 判断任务是否正确，不对就降级。**不可部署** | `projects/safeplan_uav/scripts/run_repair_pilot_a_v03_pipeline_20261118.py` |
| **科研工件验证器** | 检查 claim、证据台账、清单、稿件措辞是否自洽。**与飞行安全无关** | `scripts/validate_research_artifacts.py` |

## 注意

- `safety_layer.py` 与 `repair_operators.py` 的哈希被运行记录引用，改动前看 [`src/README.md`](../README.md)。
- `assignment_repair.py` 与 `safety_layer.py` 刻意分开：SafetyLayer 同时是 AST 线 E22、E23 冻结判分的依据，不能因为新增算子而改动。
- `post_validator.py` 的规则全部"只看可观测信息、只做降级"。`PV-5` 在 2026-11-25 被否决：它在与推导同一批 heldout 上表现好，样本外却误杀 4 条正确恢复。
