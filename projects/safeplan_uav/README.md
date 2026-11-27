# SafePlan-UAV

> 状态：S0–S5 已于 2026-11-19 冻结（本地标签 `frozen/safeplan-s0s5-20261119`）；冻结之后又做了约十项补充实验，尚未走 claim 状态变更流程
> 研究问题：端侧小语言模型输出的多无人机任务指令可能出错，如何在执行前做确定性的验证与修复，并量化安全与任务恢复之间的取舍

## 这个课题研究什么

多无人机集群里，端侧小语言模型（Qwen2.5-0.5B-Instruct 一级）把自然语言指令翻译成任务指令。模型会出错：编队、机号、目标点都可能错，错了再执行就是不安全的飞行。本课题不靠再训练去"教会"模型，而是在模型输出之后、执行之前加一层**确定性的**验证与修复：先校验指令是否可执行、是否安全，能修的按固定算子修（repair），修不了就退到安全兜底（safe fallback）或请求澄清（clarification）。研究的问题是：这层机制能挡住多少错误、会牺牲多少任务恢复，以及它在哪些分布上不成立。

与仓库里的 AST 线（Phi-2 相位条件化指令解析）共用安全层代码、修复算子和证据链流程；两条线的 claim、证据编号和数字互不混用。研究内容的完整说明见 [`docs/overview/项目说明.md`](../../docs/overview/项目说明.md) 第 3 节。

## 现状

| claim | 状态 |
|---|---|
| G1 | supported |
| E1、E2、F、G2、H | boundary |

数字只存在于数字唯一源 `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`，本 README 不另存一份。冻结之后的补充实验（语义后置校验、错误归因、`ASSIGNMENT_REPAIR`、v0.4 多 seed 复训、11-25 重新审核）已有产物和报告，但还没有改写 claim 状态；决定与理由记在 `projects/safeplan_uav/research/brief/decisions.md`。

## 目录导览

| 目录 | 内容 | 说明 |
|---|---|---|
| `research/` | 科研工作区：claim 登记表、决策日志、证据台账、实验台账、稿件分节 | [README](research/README.md) |
| `datasets/` | repair 数据集（v0.1–v0.4）、SFT 数据、字段消融与 heldout 数据 | [README](datasets/README.md) |
| `evaluation/` | 给定模型或策略在数据集上的判定产物 | [README](evaluation/README.md) |
| `results/` | 训练与仿真运行的原始产物 | [README](results/README.md) |
| `scripts/` | 本项目专属的 26 个脚本，全部是冻结的实验记录 | [README](scripts/README.md) |
| `tests/` | 4 个测试文件 | [README](tests/README.md) |
| `docs/` | 30 份实验报告、设计说明与数字唯一源 | [README](docs/README.md) |

上表第一列是相对于本项目目录 `projects/safeplan_uav/` 的子目录。**本 README 及以下所有文档里，反引号中的路径一律从仓库根写起**，和仓库其他文档一致。

本项目**不自带**的部分，在仓库根：

| 依赖 | 位置 |
|---|---|
| 安全层、修复算子、泄漏审计 | `src/common/`（`safety_layer.py`、`repair_operators.py`、`split_leakage_audit.py`） |
| 3v3 环境与配置加载 | `src/training/` |
| 3v3 配置 | `configs/game_3v3.json` |
| 外部资产声明、工作区索引 | `configs/manifest_external_assets.json`、`configs/research_workspaces.json` |
| 证据链验证器、项目脚本启动器 | `scripts/validate_research_artifacts.py`、`tools/run.py` |

## 路径约定

项目目录的子目录名与仓库根相同（`datasets/`、`evaluation/`、`results/`、`docs/`、`scripts/`、`tests/`）。冻结脚本用 `ROOT = Path(__file__).resolve().parents[1]` 取项目目录，再拼 `ROOT / "datasets" / ...`，所以脚本搬进项目后**一个字节都不用改**。由此得到三条规则：

| 对象 | 相对于什么写 | 例子 |
|---|---|---|
| 脚本和测试里的路径 | 项目目录 | `ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"` |
| 结果目录里的 `MANIFEST.sha256` | 清单所在目录 | `summary.json`、`run_meta.json` |
| 跨目录的 `MANIFEST.sha256`（本项目的 6 份） | 项目目录 | 条目写作 `datasets/...`、`scripts/...` |
| 登记表：证据台账的 `source`、实验台账的 `evidence_path`、`workspace.json`、外部资产声明 | 仓库根 | `projects/safeplan_uav/results/qwen_v04_20261120` |

验证器、`tools/manifest_eol_audit.py` 和 `tools/path_map.py` 按这个顺序试探清单条目：清单目录 → 项目目录 → 仓库根，取条目实际存在的那一级。`cd projects/safeplan_uav && sha256sum -c datasets/repair_pilot_a_v0.3_manifest.sha256` 可以直接通过。

**历史 `run_meta.json` 保持原样。** 归位之前写下的 `run_meta.json`、`config_snapshot.json` 和日志里，路径仍是当时的写法：

```
datasets/repair_pilot_a_v0.3.jsonl
results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl
```

它们是运行时记录，受哈希保护，不改写；要换算成现在的位置，用迁移映射表：

```bash
python tools/path_map.py resolve docs/overview/migrations/stage3a_safeplan.map.json results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl
```

输出 `projects/safeplan_uav/results/qwen_sft_v03_20261119/evaluation/heldout_initial_eval.jsonl`。

## 怎么跑

在仓库根目录：

```bash
# 证据链与清单
python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research --manifest-mode repository

# 测试（仓库根的 pytest.ini 已包含本项目）
python -m pytest -q

# 项目脚本：必须经 tools/run.py 启动
python tools/run.py safeplan_uav scripts/run_repair_pilot_a_v03_pipeline_20261118.py --help
```

项目脚本直接按路径运行会报 `ModuleNotFoundError: No module named 'src'`：脚本把项目目录放进了 `sys.path`，而 `src/` 在仓库根。`tools/run.py` 负责把仓库根也放进去。

**不要直接运行不带参数的脚本。** 26 个脚本里有 10 个不解析命令行参数，一运行就执行完整流程并**覆盖输出目录**，包括冻结产物。2026-11-27 验证时用 `--help` 试跑过其中两个，它们直接重写了 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_postvalidator_20261123/` 与 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_slm_error_attribution_20261124/`；数据文件重算后逐字节相同，`run_meta.json` 与 `MANIFEST.sha256` 被改写，已从 git 恢复。名单见 [`scripts/README.md`](scripts/README.md)。

**读带日期的记录时注意命令的写法。** 迁移把记录里的 `python scripts/x.py --out results/a/` 机械替换成了 `python projects/safeplan_uav/scripts/x.py --out projects/safeplan_uav/results/a/`，路径是对的，但命令本身跑不通。现在重跑要写成 `python tools/run.py safeplan_uav scripts/x.py --out projects/safeplan_uav/results/a/`。

## 不入库的内容

各结果目录下的 LoRA adapter（`adapter/`、`adapter_*/`）、3v3 的 `*.pth` 策略检查点不入库。它们的哈希记录在所属 `MANIFEST.sha256` 里，并在 `configs/manifest_external_assets.json` 中声明；干净检出里验证器会以 `EXTERNAL_MISSING` 警告列出缺失的条目，不算错误。

## 归位记录

2026-11-27 之前，这条线的内容散在仓库根的 `research_safeplan/`、`datasets/`、`evaluation/`、`results/`、`scripts/`、`tests/`、`docs/` 里。当天按映射表整体迁入 `projects/safeplan_uav/`：

- 映射表与逐文件计划：`docs/overview/migrations/stage3a_safeplan.map.json`、`stage3a_safeplan.plan.md`
- 决定与约定：[`research/brief/decisions.md`](research/brief/decisions.md) 的 SP-ADR-0010
- 验证记录：`docs/overview/baseline/verification_stage3a_20261127.txt`

服务器上的仓库尚未同步到这个布局，同步步骤见 `docs/platform/08_同步runbook.md`。
