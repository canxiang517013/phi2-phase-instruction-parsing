# phi2-phase-instruction-parsing

**相位条件化的端侧轻量化 LLM 指令解析**（多无人机集群分层协同控制主线）+ **师兄 Phase-Aware LLM 元控制器仓库的完整复现**。

> **2026-10-29 收口入口**：项目知识库 `knowledge_base/`（`.venv/Scripts/python.exe knowledge_base/serve.py` → http://127.0.0.1:8000/knowledge_base/site/）；冻结快照 `archive/2026-10-29_freeze/`；清理候选 `archive/deprecation_list.md`；实验索引 `experiments/README.md`；学习材料 `knowledge_base/content/learning/`。
> **科研 agent 包**：`.zcode/agents/`（orchestrator + lit-scout + paper-reader + experiment-auditor + writer-reviewer + archivist）；工作区 `research/`；校验 `python scripts/validate_research_artifacts.py`。先读 `research/README.md`，调用方式与边界见 `research/agent_package.md`；新建/修改 agent 后需重启 ZCode 会话加载。
> 当前唯一数字源仍是 `docs/01_实验基座_20261027.md`；旧数字（Q4 41.5%、3D −18.5%）只作历史/已撤回。

RTX 3060 Laptop（6GB）上完成的全链路：QLoRA 4-bit 微调 Phi-2 → 五档量化基准 → 相位条件化（5 轮迭代）→ 单机/双机 PX4 飞行闭环 → 云-边相位协同与断连降级（8 月）；论文级评测体系与因果消融（10 月 P0-2/P0-3）；MAPPO + Phase-Aware LLM 元控制器 E1/E3/诊断实验复现（10 月 P0-1）。

**已验证的完整架构**：

```
云端（态势→相位信号，10 token）→ 端侧（Phi-2 v5 Q5_K_M 1.87GB，解析→PX4）
  → 起飞→巡航→悬停→返回→降落→上锁（全程相位缓存）
  → 断连→自主降级（飞往缓存相位安全目标）→ 恢复对齐
```

## 三大板块与目录导览

| 板块 | 目录 | 内容 | 状态 |
|---|---|---|---|
| **A. 端侧指令解析基础链路**（8 月） | `src/training/`、`src/evaluation/` | download_model → train_qlora → merge_and_quantize → benchmark_gguf 四步训练/量化链；phase_verify*（相位一致性验证）、context_compression、benchmark_matrix（五档量化基准） | ✅ 端到端跑通（分步细节见各脚本头部注释与 `docs/八月成果总览.md`） |
| | `scripts/` | 云-边-端 ROS2 链路：cloud_phase_generator（云端相位生成）、nl_command_node（端侧解析→PX4 Offboard）、双机 demo、WSL 部署/评测脚本 | ✅ 双机闭环 + 断连降级验证 |
| | `datasets/` | 训练集版本清单见 `datasets/README.md`（109 条原始 → v5 330 条 → v6lc 450 条，含 120 条长态势原料） | 归档 |
| | `adapters/dmpc_v5/`、`adapters/dmpc_v6lc/` | QLoRA adapter 权重（merged 模型与 GGUF 按 .gitignore 不入库，可由 adapter+基座重建） | 归档 |
| | `logs/`、`eval_out/` | 训练/合并历史日志、峰值显存记录、相位一致性产物 | 归档 |
| | `docs/` | 8 月工作汇报、MAPPO 原理学习文档、px4_ws 架构分析、论文草稿 v2 等 docx | 归档 |
| **B. 论文级评测体系**（10 月） | `evaluation/` | P0-2 基准（600 条冻结测试集 basic_240+phase_200+robust_160，隔离校验零泄漏，一键六指标评测）、P0-3 因果消融（G1-G7）、错误模式深度分析；testsets/ 与 results*/ 为冻结测试集与评测产物 | ✅ 完成 |
| **C. 师兄仓库复现**（10 月） | `phase-aware-repro/` | [ACHICHU666/phase-aware-llm-meta-controller](https://github.com/ACHICHU666/phase-aware-llm-meta-controller) @ `c767b88` 的完整复现：E1 四臂（baseline/uniform/random/phase_aware ×10 预注册 seed）、E3 规则臂、31415 熵边界诊断，共 40+3 run 原始产物 + 驱动/分析脚本 + 报告 | ✅ 完成（P0-1） |

> 不入库目录（.gitignore）：上游克隆 `phase-aware-llm-meta-controller/`、`llama.cpp/`、`models/`、`*.gguf`、merged 模型、训练中间产物 `phi2-*-3060/`、`.venv/`。

## 10 月任务书 P0 进度

| 任务 | 状态 | 记录文档 |
|---|---|---|
| P0-1 MAPPO baseline 独立复现 | ✅ 达标（7/10 seed 定量一致，远超 ≥3 要求） | `phase-aware-repro/docs/复现报告.md`、`MAPPO_baseline_代码论文对照表.md`（10 项待与师兄确认） |
| P0-2 指令解析 Benchmark v1 | ✅ 600 条冻结测试集，训练/测试隔离零泄漏，一键评测 | `evaluation/P0-2_实验记录.md`、`P0-2_深度分析.md`、`matrix_report_v2.md` |
| P0-3 Phase 因果消融 | ✅ G1-G7 七组对照完成 | `evaluation/P0-3_实验记录.md` |
| P0-4 SLM+MAPPO 双机闭环 | ✅ 闭环 demo（2D 桥接 7 集 + P0-4 2 集） | `results/sim_bridge_2d/`、`docs/P0-4_接口定义与实施计划.md` |
| P1 文献 novelty matrix / 统计方法 | 🔄 进行中 | — |

## 关键结论速览

> 口径：所有数字以 `docs/01_实验基座_20261027.md` 为准；已撤回结论不在此复述。

- **量化边界（B）**：服务器 3 训练 seed ×5 档（FP16 仅 phase）×3 测试集（39/39）显示 Q4−Q8 的 phase 差为 **−0.17 ± 1.89pp（0/3 McNemar 显著）**，basic 全档最低 97.9%；**旧 16.5pp“Q4 悬崖”与本地 z ~5pp 均不可复现**，只作“旧产物”负结果。训练 seed 方差（Q8 phase 68.0–93.0%）远大于量化档位差（≤2pp）。
- **相位协议因果链（A）**：散文态势 0/80 → 同长结构化 8.8–12.5%（崩溃主因是长度/分布而非格式）→ 相位标签 55.0%（+55pp）→ 随机标签 63–70% 被跟随（phase 是真语义信号）→ 错误标签 100% 捏造、0 graceful（**安全层必须外置于 parser**）→ 长样本重训 0→57% 但 basic 100→82.9%（固定预算挤占）。
- **安全层（C）**：危险指令拦截 100%、basic 误拦 0/240；修复 ID 溯源与 RECONFIGURE 契约后，robust_160 残余从 25/160 降到 **13/160**（9 条未知相位标签 + 4 条长上下文语义错）；phase_200 的 84 条错误输出 0 条被接受、440 条金标准全部被接受（2026-10-28 回放）。
- **3D（D，边界）**：5 方法 ×10 seeds 全部 100% 成功、0 碰撞，80 项 Holm 0 显著；phase vs baseline 编队 −0.247 m（p=0.063）；F10 编队 −0.364 m（p_holm=0.210）。**不宣称 3D 优势**，只写饱和/负结果与执行器迁移边界。
- **复现（P0-1）**：机制层完全复现；定量 7/10 seed 一致，3 个困难 seed（999/31415/789）根因是动作采样 RNG 后端差异（CPU MT19937 vs CUDA Philox），非方法失效；phase_aware 在 seed999 上 0→86%。

## 复跑指引

**三套独立环境，勿混用**：

| 环境 | 用途 | 关键依赖 |
|---|---|---|
| `.venv/`（Windows，Python 3.12） | 板块 A 训练/量化、板块 B GGUF 评测 | torch 2.11+cu128（必须 CUDA 版）、transformers/trl/peft/bitsandbytes、llama-cpp-python（评测） |
| conda `syc_phi2`（Linux 训练机，Python 3.11） | 服务器训练/量化/评测 | 见 `requirements.txt`（训练栈）；GGUF 评测另装 llama-cpp-python 0.3.36 |
| conda `phase-llm`（Python 3.11） | 板块 C 复现 | torch 2.14 CPU、Ollama 0.40.2 + deepseek-r1:14b（本地构建） |

```bash
# 板块 A：训练链路（以仓库根为 cwd；分步说明见各脚本头部注释）
python src/training/download_model.py
python src/training/train_qlora.py                 # 默认 v5；PHI2_QWEN=1 切换 Qwen2.5-0.5B 基线
python src/training/merge_and_quantize.py
python src/evaluation/benchmark_gguf.py            # 或 benchmark_matrix.py

# 板块 B：一键评测矩阵（5 档量化 × 600 条；v2 评测器）
python src/evaluation/run_matrix.py                # 产物写到 evaluation/results_v2/
# 单档：python src/evaluation/eval_run.py --model <gguf> --label <name> --testset all

# 板块 C：复现（需先 clone 上游 c767b88 至本目录）
cd phase-aware-repro
python scripts/repro_baseline_n10.py               # baseline ×10 seed
PYTHONUNBUFFERED=1 python scripts/repro_e1_llm_arms.py   # 需 Ollama 服务运行
python analysis/analysis_part1_perseed.py          # 逐项分析（part1-6 依次）
```

**环境坑（均已踩过并验证解法）**：

- `pip install torch` 默认装 CPU 版 → 必须用 `--index-url https://download.pytorch.org/whl/cu128`；
- HF 直连不可用 → `download_model.py` 已内置 ModelScope 源；
- GitHub 大文件限速 → gh-proxy.com + 显式 `Range` 头多路并行下载；
- Ollama 官方 registry 被校园网 DNS 污染（`auth.ollama.ai` 无解析）→ 模型从 ModelScope 下 GGUF 后 `ollama create` 本地构建。

## 记录规范

所有实验遵循 10 月任务书第五节：日期 / git commit / 模型与数据版本 / seed / 配置 / 硬件 / 命令 / 结果路径八要素齐全；失败实验保留（含现象、排查、根因、验证计划）；图表数据均可由脚本从原始 `results.json` 重新生成。复现工作的唯一配置偏差（`llm_timeout` 120→600，本机 LLM 延迟所致）声明于 `phase-aware-repro/results/e1_llm_arms_config.json`。

---

## 实验室训练机工作流（2026-10-15 接入）

实验室服务器（RTX 4090 24GB）**只负责训练，不负责仿真**。分工与流程：

- **环境**：conda env `syc_phi2`（Python 3.11，版本组合见 `requirements.txt` 钉版注释）
- **基座模型**：`models/phi-2/`（不入库）— 缺失时 `python src/training/download_model.py`（ModelScope 源；网络慢用 `scripts/pdl.py` 并行下载）
- **训练**：`python src/training/train_qlora.py`（默认 v5 主力数据集）
  - 冒烟：`PHI2_SMOKE=40 python src/training/train_qlora.py`（产物带 `_smoke` 后缀，不覆盖正式权重）
- **产物入库**：训练完成 → `git add adapters/ && git commit -m "train: <版本> <说明>" && git push`
  - 正式权重：`adapters/dmpc_v5/`（本机 2026-10-15 复训件）；`adapters/dmpc_v5_original/`（原机权威件，只读）；`adapters/dmpc_v6lc/`
  - 若新 adapter 的 `adapter_model.safetensors` 未入库（如 `dmpc_qwen05b_v5`、`dmpc_v5ctrl`），按对应目录 `README.md` 的重建命令生成；不要只提交配置文件
  - 里程碑训练记录归档：`docs/training_runs/`
- **认证安全**：GitHub 凭据仅会话内有效，断开连接自动登出（`~/.bash_logout`）
