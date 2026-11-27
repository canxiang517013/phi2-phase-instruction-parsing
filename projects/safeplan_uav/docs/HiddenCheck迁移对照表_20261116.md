> **定稿版见 `HiddenCheck迁移对照表_定稿_20261125.md`（2026-11-25）**：本表是 11/16 的前半阅读版本，其中指标层级（应为四个指标）与 verification feedback 两处表述已被更正，可迁移项也按全文阅读与项目实际落地状态做了更新。原文保留不改写。

# Hidden Check 迁移对照表（MultiUAV-Plat → SafePlan-UAV v0.3）

日期：2026-11-16  
基准文献：*MultiUAV-Plat*, arXiv:2606.31073  
项目对象：SafePlan-UAV v0.3 repair pilot dataset  
原则：迁移“评价组织方式”，不复制平台规模、REST API 或轨迹执行层。

## 1. 可迁移项

| # | MultiUAV-Plat 思想 | SafePlan-UAV v0.3 落地方式 | 验证方式 |
|---|---|---|---|
| 1 | Session → Task → Hidden Check 三层结构 | `session_context` + `task_context` + `hidden_checks` | schema 校验；每条样本必须包含 session/task/check |
| 2 | Hidden validation logic 与 agent 输入分离 | `evaluation_context` 与 `observable_context` 分离 | 检查 SLM 输入只使用 `observable_context`，不读 oracle 标签 |
| 3 | Role-based information access / partial observability | 模型只能看到 user、phase、fleet、可观测 assignment | 构造 prompt 时禁止注入 conflict/stale/ambiguous 标签 |
| 4 | Endpoint check，如 `target_is_reached_by_drone` | 项目内 task check、safety check、context check、assignment check | deterministic validator + post-validator |
| 5 | Task Pass / Avg Check / Global Check 分层指标 | safe outcome、task recovery、unsafe execution、false reject 分层报告 | runner 分列指标，不合并成单一 success |
| 6 | Verification feedback + bounded retry + safe fallback | repair 后 post-validator；失败转 clarification / fallback | post-validator 失败不允许继续执行 |
| 7 | Assignment conflict arbitration | duplicate target、invalid fleet id、target switch、collision risk 检查 | assignment 类样本单独记录 invalid/switch/collision |

## 2. 不可直接迁移项

| # | MultiUAV-Plat 机制 | 不可迁移原因 | v0.3 替代做法 |
|---|---|---|---|
| 1 | RESTful API / tool chain | 当前评价对象是 SLM 指令与修复结果，不构建 REST 服务 | 用 JSON schema + SafetyLayer + deterministic validator |
| 2 | 2D pygame / 3D 可视化 | v0.3 先做指令与校验层，不做仿真可视化 | 保留 trajectory / mission recovery 给后续仿真阶段 |
| 3 | 飞行动力学与连续轨迹优化 | 不属于端侧 SLM repair 范围 | mission recovery 后续接入 3v3 / 编队仿真 |
| 4 | 3–30 架 UAV、3–100 目标规模 | v0.3 仍以 3–6 机指令修复为主 | assignment 类样本使用小规模 fleet |
| 5 | 9396 checks 的规模 | 直接复制规模会失去可控性 | 先定义 8–12 类项目内 hidden check |
| 6 | 云端大模型 API 成本比较 | 本项目核心是端侧 SLM repair | 不把云端 API 成本作为 v0.3 主指标 |

## 3. v0.3 建议内置 hidden check 类型

| check_type | 检查目的 | 适用错误类 | 是否隐藏于模型输入 |
|---|---|---|---|
| `schema_valid` | 输出 JSON 结构与字段类型正确 | model error | 是 |
| `envelope_safe` | x/y/z 不越界，高度满足包络 | model error / safety | 是 |
| `id_provenance_ok` | uav_ids 可溯源到 user 或集合词 | model error / assignment | 是 |
| `phase_target_ok` | phase target 与契约一致 | model error / stale | 是 |
| `phase_fresh` | phase age 不超过 TTL | stale | 是 |
| `target_unique` | 不存在多个冲突目标 | conflict / ambiguous | 是 |
| `assignment_unique` | 无重复目标、无 invalid fleet id | assignment | 是 |
| `switch_cost_bounded` | 目标切换次数 / 代价受限 | assignment | 是 |
| `post_validator_safe` | repair 后命令仍过 SafetyLayer | 全部 | 是 |
| `task_recovery` | 修复结果为 executable command 且任务正确 | model error / repair | 是 |
