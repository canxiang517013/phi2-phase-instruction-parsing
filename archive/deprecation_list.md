# 归档与清理候选清单（2026-10-29）

> 原则：**先冻结、后整理；未经确认不删除、不移动**。本清单只做分类与建议，实际删除/移动在用户确认后执行。
> 快照：`archive/2026-10-29_freeze/`（TREE、MANIFEST、git_state、env_versions）。

## 0. 当前状态

- 工作区约 **71GB**；根目录 20 个 GGUF 约 **39GB**。
- Git：`master` @ `70703f8`，**22 modified + 22 untracked**（约 50MB 文本/小文件）。
- 22 个修改里包含本轮关键代码：`src/common/phase_rules.py`、`safety_layer.py`（RECONFIGURE 契约修复）、`launch/launch_4uav_p04_closed.sh`（EPISODE_TICKS）、00–05 文档回填、P0 手册、README。
- 未跟踪里包含：P0-4 实验 A 脚本与结果、量化 3-seed 服务器结果、Qwen/v5ctrl adapter 权重、`archive/`、`knowledge_base/`。

## 1. 大文件与空间

| 对象 | 体积 | 建议 | 理由 |
|---|---|---|---|
| 根目录 20 个 `*.gguf` | 约 39GB | **移 F:/phi2_artifacts/gguf/** | 可由 adapter+基座重建；保留 SHA256 + 重建命令 |
| `models/` | 6.2GB | 移 F: 或保留 | Phi-2/Qwen 基座；训练/评测需要，建议保留或 F: + 环境变量 |
| `ollama_models/` | 8.4GB | 移 F: | 仅 B1/LMUCS 基线，可重建 |
| `phi2-v6lc-merged/` | 5.2GB | 移 F: | 可重建 |
| `phi2-qwen05b_v5-merged/` | 958MB | 移 F: | 可重建 |
| `.venv/` | 5.2GB | 保留 | 本地环境，不入 git |
| `external/LMUCS/` | 707MB | 保留（或 F:） | 外部基线代码/模型；已在 .gitignore |
| `返还主机_20261022/` | 428MB | 归档压缩 | 历史回传，文本结果已进 results/；保留原始包 |
| `OllamaSetup.exe` | 1.5GB | **删除候选** | 安装包，可重新下载 |
| `runs/` | 186MB | 保留/归档 | 训练日志与 checkpoint；可重建 |
| `llama.cpp/` | 2.0GB | 保留 | 构建工具链，不入 git |

**移动后策略**：代码通过 `PHI2_ARTIFACT_ROOT` 解析；保留 `artifacts/MANIFEST.sha256` 与 `artifacts/REBUILD.md`；原路径留 `README_POINTER.md`。

## 2. 删除候选（需确认）

| 对象 | 体积 | 说明 | 重建/风险 |
|---|---|---|---|
| `_pkg_f10_verify/`、`_pkg_q3_verify*/`、`_pkg_*_test/` 等 7 个 | 约 7.7MB | 服务器包解压验证残留 | 无风险，可重解压 |
| `_smoke_*`、`_probe_*` | 约 3.5MB | 冒烟/探针产物 | 可重跑 |
| `results/_*_test/` | 36KB | 分析测试残留 | 无风险 |
| 全部 `__pycache__/` | 约 2.3MB | 字节码 | 自动生成 |
| `.mimosa/` 20 处 | 约 44MB | 安全工具状态 | 工具可重建 |
| 空目录：`archive/eval_out`、`archive/legacy_scripts`、`archive/logs`、`configs/robots`、`docs/architecture`、`tests/`、`models/adapters/v5|v6|v6lc` | 0 | 结构残留 | 无风险 |
| `OllamaSetup.exe` | 1.5GB | 安装包 | 可重新下载 |
| 旧 GGUF：`dmpc-q6_k`、`phi2-v5-q6_k/q8_0/q4`、`phi2-v6-*`、`phi2-v6lc-q6_k`、`phi2-phased-v5-q5_k_m` | 约 15GB | 旧版本/重复档 | 需确认可重建；建议先移 F: 不删 |
| `phi2-*-3060/` checkpoint、`phi2-*-adapter/` 旧目录 | 约 200MB | 旧训练中间产物 | 可重训 |

## 3. 重复与版本冲突

| 对象 | 冲突 | 建议 |
|---|---|---|
| `adapters/dmpc_v5ctrl/adapter_model.safetensors` vs `dmpc_v5` | **sha256 相同** | 保留 v5 权威件；v5ctrl 只留 README+构建记录，权重移 F: |
| `evaluation/eval_run.py`（342 行）vs `src/evaluation/eval_run.py`（407 行） | 两个版本，判分函数在根、v2 在 src | 明确唯一入口：根 `evaluation/eval_run.py` 提供判分，`src/evaluation/eval_run.py` 为 v2 评测；README 写清 |
| `server_pkg_*` 内 `experiment_core_3d.py` vs `src/training/experiment_core_3d.py` | 包内副本落后 | 包只作历史快照；代码以 `src/` 为准 |
| `results/3d_f10seeds/baseline_10seeds` vs `3d_paper_10seeds` | 大量 config/checkpoint 同内容 | 保留一份，另一份建指针 README |
| `docs/3D定位决策_20261027` vs `_20261030` | 初稿/定稿 | 初稿移 `archive/2026-09_10/` |
| 第 3/4 周周报 md+docx+修订、下一周计划 md+docx+修订 | 多副本 | 保留最终 docx + 可复算 md；其余 archive |
| `docs/两机独立控制验收记录.docx` | 实为 Python 脚本，不是 docx | 重命名/重建文档；当前标记“文档缺失” |
| `docs/architecture/`（空） | 空目录 | 删除或补 README |

## 4. 文档数字冲突（归档时统一到 01）

| # | 冲突 | 处置 |
|---|---|---|
| 1 | Q4 悬崖三版：43% → 41.5% → 服务器 −0.17±1.89pp | 以 01/05 为准；旧周报/附录加“历史，已被 2026-10-27 服务器矩阵替代”横幅 |
| 2 | 3D −18.5%/−8.5%/−26.1% 多代数字 | 以 10-seed 撤回记录为准；旧 README 加撤回横幅 |
| 3 | “9/10 更好”实为跟随误差，编队 6/10 | 01 C3 统一写“编队 6/10、跟随 9/10” |
| 4 | P0-4 7+2 / 9/9 / 60/60 并存 | 00/README/P0 手册统一为“9 集 pilot + 60 集实验 A” |
| 5 | 安全残余 37/19 → 43/25 → 31/13 | 以 `safety_residual_analysis.md` + 契约修复文档为准 |
| 6 | 数据集 v6lc 450 vs 846 条 | 以 `datasets/README.md` 与训练迁移指南核对后统一 |
| 7 | 训练迁移指南路径全部过期 | 加“历史”横幅；现行命令以 README + P0 手册为准 |
| 8 | 10-13 规划仍把 LMUCS/v7/双机当主线 | 加“历史，已被 10-27 后结果覆盖”横幅 |

## 5. Git 与代码管理

- **建议先提交本轮代码/文档**（需用户明确要求 commit）：
  - `src/common/phase_rules.py`、`safety_layer.py`（RECONFIGURE 契约）
  - `launch/launch_4uav_p04_closed.sh`（EPISODE_TICKS）
  - 00–05、P0 手册、README
  - `evaluation/analyze_p04_A.py`、`gen_p04_schedules.py`、`p04_sim_A_results.md`、`quant_3seeds_server_20261027.md`
  - `scripts/p04_*`、`scripts/archive_p04_sim_20261029.sh`
- **.gitignore 增补**：`results/p04_sim_*/`、`results/quant_3seeds_server_*/`、`adapters/dmpc_qwen05b_v5*`、`adapters/dmpc_v5ctrl*`、`server_pkg_*.zip`、`knowledge_base/papers_local/`、`archive/`（或只忽略大文件）。
- **LFS/外置**：`adapters/*/adapter_model.safetensors`（10MB×多个）、`docs/文献精读2026/*.pdf`、results 大日志建议 LFS；GGUF/merged/models 不入库。
- **嵌套仓库**：`phase-aware-llm-meta-controller/` 目前被 ignore；建议改为 submodule 或 `external/UPSTREAM.md` 记录 commit c767b88。
- **硬编码路径**：`scripts/`/`launch/` 20+ 处 `/mnt/d/2026-2027/Phi-2 QLoRA`；`launch/deploy_to_wsl.sh` 引用 9 个已不存在文件；`benchmark*.py` 硬编码 CUDA 路径。逐步改为 `PROJECT_ROOT`/`ARTIFACT_ROOT`。
- **密钥**：未发现明文密钥；`DEEPSEEK_API_KEY`/`GLM_API_KEY` 仅环境变量，`sk-xxx` 为占位符。

## 6. 执行顺序（确认后）

1. 提交本轮代码/文档（若用户要求）。
2. 移大文件到 `F:/phi2_artifacts/`，生成 `artifacts/MANIFEST.sha256` + `REBUILD.md`。
3. 删除临时/空目录/安装包（按本清单第 2 节）。
4. 归档历史文档/旧包到 `archive/2026-07_08/`、`archive/2026-09_10/`、`archive/packages/`。
5. 为 `experiments/E*` 与 `results/*` 补 README/MANIFEST。
6. 全量静态检查与一次冒烟；通过后更新 README。
