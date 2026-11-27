# 端侧小模型驱动的多无人机：实验平台

这个仓库研究一件事：**把一个小语言模型放到无人机端侧，让它把自然语言指令和云端下发的相位信号变成可执行的飞行命令，并保证这件事安全、可部署。** 围绕这个主题，仓库目前承载两条都在推进的论文线、一次已完成的研究复现，以及它们共用的安全层、评测体系和证据链流程。

- **第一次接触这个项目**：读 [`docs/overview/项目说明.md`](docs/overview/项目说明.md)。它从零讲清项目是什么、做到哪一步、还缺什么。
- **想知道规矩**：读 [`docs/platform/`](docs/platform/README.md)。目录怎么放、文件怎么命名、数据怎么存、文档怎么写、证据链怎么走。
- **想找某份文档或某个脚本**：看 [`docs/README.md`](docs/README.md)，或查生成的清单 `docs/overview/inventory/`。

## 两条论文线

| 线 | 研究什么 | 主模型 | 现状（2026-11-26） | 入口 |
|---|---|---|---|---|
| **AST 线** | Phi-2 2.7B 经 QLoRA 微调，做相位条件化的指令解析；输出经过确定性安全层（SafetyLayer）再进入 MAPPO/PX4。2026-11-20 起，论文主线改写为"任务状态表示 + 命令验证" | Phi-2 2.7B | 处于写作阶段（S8）。合并稿已有一版经过一致性审计；E23 pass-2、合并稿逐段审查和若干待决事项排在下周 | [`research/README.md`](research/README.md)（尚未归入 `projects/`） |
| **SafePlan-UAV 线** | 端侧 SLM 输出的多无人机任务指令可能出错；研究如何在执行前做确定性验证与修复（repair、safe fallback、clarification），并量化安全与任务恢复之间的取舍 | Qwen2.5-0.5B-Instruct | S0–S5 于 2026-11-19 冻结。冻结之后又做了约十项补充实验，尚未走 claim 状态变更流程 | [`projects/safeplan_uav/README.md`](projects/safeplan_uav/README.md) |

两条线各有独立的 claim 编号、证据编号和**数字唯一源**，互不混用：

| 线 | 数字唯一源 | 验证命令 |
|---|---|---|
| AST 线 | `docs/01_实验基座_20261027.md` | `python scripts/validate_research_artifacts.py --root research --manifest-mode repository` |
| SafePlan-UAV 线 | `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md` | `python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research --manifest-mode repository` |

本 README 不放研究数字。每个数字只存在于它所属线的数字唯一源里。

## 目录导览

| 目录 | 内容 | 说明 |
|---|---|---|
| `src/` | 公共代码：`common`（安全层、相位规则、修复算子）、`evaluation`、`training`、`nodes`（ROS 2） | [`src/README.md`](src/README.md) |
| `scripts/` | 平台工具与尚未归属到项目的实验脚本 | [`scripts/README.md`](scripts/README.md) |
| `tools/` | 仓库工具：清单生成、清单换行审计、断链扫描、项目脚本启动器、迁移校验 | [`tools/README.md`](tools/README.md) |
| `research/` | AST 线的科研工作区：brief、证据台账、实验台账、稿件 | [`research/README.md`](research/README.md) |
| `projects/` | 按课题分区的新布局。`safeplan_uav/` 是 SafePlan-UAV 线的自包含实验根（数据、评测、结果、脚本、测试、文档、科研工作区）；`_template/` 是新项目的起点 | [`projects/safeplan_uav/README.md`](projects/safeplan_uav/README.md)、[`docs/platform/01_目录与项目布局.md`](docs/platform/01_目录与项目布局.md) |
| `datasets/` | Phi-2 训练集（AST 线） | [`datasets/README.md`](datasets/README.md) |
| `evaluation/` | AST 线的冻结测试集、评测代码、判定产物 | [`evaluation/README.md`](evaluation/README.md) |
| `results/` | AST 线的训练与仿真运行产物 | [`results/README.md`](results/README.md) |
| `adapters/` | 入库的 Phi-2 与 Qwen LoRA 权重 | [`adapters/README.md`](adapters/README.md) |
| `docs/` | `overview/` 项目总览，`platform/` 规范，周报与工作记录（目前平铺在 `docs/` 顶层），AST 线的实验报告 | [`docs/README.md`](docs/README.md) |
| `knowledge_base/` | 文献库，`data/papers.json` 是文献元数据主表 | [`knowledge_base/README.md`](knowledge_base/README.md) |
| `tests/` | 公共模块的测试与工具的回归测试 | [`tests/README.md`](tests/README.md) |
| `launch/`、`configs/` | 仿真启动脚本；平台级配置与外部资产声明 | [`launch/README.md`](launch/README.md)、[`configs/README.md`](configs/README.md) |
| `phase-aware-repro/` | 对师兄仓库 Phase-Aware LLM 元控制器的完整复现（P0-1，已完成） | [`phase-aware-repro/README.md`](phase-aware-repro/README.md) |
| `archive/`、`artifacts/` | 归档；大文件清单与重建命令 | [`archive/README.md`](archive/README.md) |

## 环境与测试

仓库同时在几套环境里运行，各管一段；没有一套是全的。完整的环境矩阵、版本与网络问题的解法见 [`docs/platform/06_环境与依赖.md`](docs/platform/06_环境与依赖.md)。

| 环境 | 用途 |
|---|---|
| 本机 `.venv`（Python 3.12，不入库） | 跑测试；需要 torch 的本机推理 |
| 本机 Anaconda base（Python 3.13） | 跑测试；数据构建、统计、周报生成 |
| 本机 conda `phase-llm` | 师兄仓库复现 |
| 服务器 conda `syc_phi2` | **所有 GPU 训练**；GGUF 推理 |
| 本机 WSL2（ROS 2 Humble、PX4、AirSim） | 仿真部署 |

在仓库根目录跑测试：

```bash
python -m pytest -q
```

服务器上的规则见 [`AGENTS.md`](AGENTS.md)：自建的 conda 环境带 `syc_` 前缀，不碰他人的环境与目录。

## 常用命令

```bash
# 校验两条线的证据链（干净检出里没有 adapter 与 .pth，用 repository 模式）
python scripts/validate_research_artifacts.py --root research --manifest-mode repository
python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research --manifest-mode repository

# 清单：校验哈希，补换行规则（新增带 MANIFEST 的目录后必跑）
python tools/manifest_eol_audit.py --root . --verify
python tools/manifest_eol_audit.py --root . --write-attributes

# 文档里的路径引用是否还有效
python tools/check_doc_links.py --verbose

# 重新生成资产清单
python tools/inventory.py --root . --out docs/overview/inventory
```

## 复跑指引

```bash
# Phi-2 QLoRA 训练链（服务器，conda syc_phi2）
python src/training/download_model.py                 # ModelScope 源
python src/training/train_qlora.py                    # 默认 v5；PHI2_QWEN=1 切换 Qwen2.5-0.5B
python src/training/merge_and_quantize.py             # GGUF 量化命令需手工执行

# SafePlan 确定性修复管线（v0.3，full 1200）。项目脚本经 tools/run.py 启动，直接按路径运行找不到 src
python tools/run.py safeplan_uav scripts/run_repair_pilot_a_v03_pipeline_20261118.py --help

# 师兄仓库复现（需先 clone 上游 c767b88）
cd phase-aware-repro && python scripts/repro_baseline_n10.py
```

各脚本的说明见 [`scripts/README.md`](scripts/README.md)、[`src/training/README.md`](src/training/README.md) 与 [`projects/safeplan_uav/scripts/README.md`](projects/safeplan_uav/scripts/README.md)。

## 实验室服务器

服务器（RTX 4090 24 GB）**只负责训练，不负责仿真**。项目目录 `/home/abc/桌面/syc/`。

- 环境：conda `syc_phi2`，版本见 `requirements.txt`。
- 基座模型：`models/phi-2/`、`models/Qwen2.5-0.5B-Instruct/`（不入库）。
- 训练：`python src/training/train_qlora.py`；冒烟加 `PHI2_SMOKE=40`。
- Phi-2 的正式 adapter 入库在 `adapters/`；SafePlan 的 adapter 不入库，哈希记录在各结果目录的 MANIFEST 中。
- 服务器上的仓库与本地不是同一状态，同步前先读 [`docs/platform/08_同步runbook.md`](docs/platform/08_同步runbook.md)。

## 演进

| 时间 | 做了什么 |
|---|---|
| 2026-08 至 09 | Phi-2 QLoRA 训练链、五档量化、相位条件化、单机与双机 PX4 飞行闭环（入库之前） |
| 2026-10-12 至 13 | 入库。600 条冻结测试集（P0-2）、G1–G7 因果消融（P0-3）、师兄仓库复现（P0-1） |
| 2026-10-15 | 第一次结构重构，代码迁入 `src/`；四机对抗仿真；接入训练服务器 |
| 2026-10-18 至 28 | 3v3 与 3D MAPPO（最终为负结果）；P0-4 双机闭环；投稿流水线 S0–S5 |
| 2026-11-10 至 13 | A、B、C 三个方向的最小实验；修复数据泄漏；11-13 决定主方向为 SafePlan-UAV |
| 2026-11-16 至 21 | SafePlan-UAV 的 S0–S5 并冻结；AST 线补 E20、E21，claim A 降级，论文主线改写 |
| 2026-11-23 至 26 | SafePlan 冻结后的补充实验与重新审核；AST 线稿件合并；11-26 开始平台化重构 |
| 2026-11-27 | SafePlan 线整体迁入 `projects/safeplan_uav/`；AST 线的归位推迟到 E23 pass-2 之后 |

详细的演进脉络见《项目说明》；重构各阶段的进度见其第 10 节。
