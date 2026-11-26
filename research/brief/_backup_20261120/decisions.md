# 决策日志（ADR）

> 每次 claim 状态变更、口径变更、实验停止、换刊、归档删除候选，追加一条。格式：日期 / 状态 / 背景 / 决定 / 证据 / 影响。

## ADR-0001：撤回“Q4 悬崖”作为一般性质

- 日期：2026-10-28
- 状态：accepted
- 背景：旧 `phi2-v5-q4_k_m.gguf`（2026-09-06）Q4 phase 41.5% vs Q8 58.0%，−16.5pp，曾被当作 B 的核心证据。
- 决定：撤回“Q4 悬崖”；B 改为“2.7B 上 Q4−Q8 = −0.17±1.89pp，0/3 显著；旧产物不可复现”。
- 证据：`evaluation/quant_replication_20261028.md`；`evaluation/quant_3seeds_server_20261027.md`；同 adapter 复量化 −6.0pp；服务器 3 seeds 39/39。
- 影响：旧 41.5% 只作负结果/附注；删除“Q4 只做 basic”“Q4 稳定伤 z 约 5pp”表述。

## ADR-0002：撤回 3D 3-seed −18.5% 优势

- 日期：2026-10-24
- 状态：accepted
- 背景：3D 优化版 3 seeds 报 −18.5%，准备作主结果。
- 决定：撤回；10 seeds/方法复跑，3D 只作边界。
- 证据：baseline 2.212 m 处于 120 个三种子子集 98.3 分位；10-seed 编队 −0.247 m、p=0.063；80 项 Holm 0 显著；F10 p_holm=0.210。
- 影响：D 不写主贡献；旧 README 加撤回横幅。

## ADR-0003：P0-4 从 9 集 pilot 升级为 60 集实验 A

- 日期：2026-10-29
- 状态：accepted
- 背景：9 集（2 条手写指令/集）MAPPO 近确定性，3 次重复无独立方差；任务指标反向。
- 决定：20 集×6 指令×3 模型，命令级接受率为主指标，配对 McNemar；影子检查。
- 证据：`evaluation/p04_sim_A_results.md`；`results/p04_sim_A/`。
- 影响：Q5 50.8% vs Q4 53.4%（p=0.678）；Qwen 19.3%（p=3e-9）；9 集只作 pilot。

## ADR-0004：RECONFIGURE 0% 定为契约缺口，不是模型失败

- 日期：2026-10-29
- 状态：accepted
- 背景：三类模型 RECONFIGURE 均 0/19–20。
- 决定：不写“模型不会 RECONFIGURE”；写“安全层 x 轴契约缺常量，phase 串无坐标”。
- 证据：拒绝原因 `unverified-number[x]:±15`；`src/common/safety_layer.py`、`phase_rules.py`；影子检查。
- 影响：修 `PHASE_DERIVED_CONSTANTS` 或 phase 携带坐标后重跑；当前列 Limitations。

## ADR-0005：固化科研 agent 包（本目录）

- 日期：2026-11-16
- 状态：accepted
- 背景：项目进入收口，文献/证据/claim/实验/写作分散在 docs、results、Zotero、knowledge_base。
- 决定：采用“orchestrator + 5 窄 agent + artifact”模式；`research/` 作为唯一工作区；`knowledge_base` 作为展示层。
- 证据：`research/README.md`、`.zcode/agents/*.md`、`scripts/validate_research_artifacts.py`。
- 影响：所有科研任务先读 `research/brief/claims.json`；新结果先入 ledger，再进正文。
