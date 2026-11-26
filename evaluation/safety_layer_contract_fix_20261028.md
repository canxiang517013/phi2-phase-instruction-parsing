# 安全层契约修复与残余复算（2026-10-28）

> 目的：修复 `SafetyLayer` 与相位协议的三个契约不一致，并把 robust_160 的语义残余口径从旧文档的 19/160 校正为可复算的数字。
> 代码：`src/common/phase_rules.py`、`src/common/safety_layer.py`（未提交，工作区改动）。
> 数据：`evaluation/results_v2/v5-Q8_0_{basic,phase,robust}_results.jsonl` + `evaluation/testsets/*.jsonl` 冻结集。

## 1. 修复内容

| # | 问题 | 修复 |
|---|---|---|
| 1 | ID 溯源校验实际失效：`allowed` 是 xyz 循环的残留变量（z 轴集合含 5/15），并与 `fleet_ids={1..4}` 求并，覆盖了 1–5 全部合法 ID | 新增 `extract_uav_ids()`：显式 `UAV/Drone/Unit/Agent + 数字`（支持 `1-4`、`1 and 2`、`1,2`）→ 要求输出 ID 为子集；集合词（everyone/all units/编队/全体…）→ 允许默认机队；二者皆无 → `ids-no-provenance` |
| 2 | formation 词汇表两套：`phase_rules.FORMATION_NAMES={column,circle,grid,wedge,line}`，`safety_layer.ENVELOPE` 却是 `{free,triangle,line,grid,wedge,circle}` | `phase_rules` 新增唯一真相源 `OUTPUT_FORMATION_NAMES = FORMATION_NAMES + ('free','triangle')`；`safety_layer` 导入它作为输出队形集合 |
| 3 | RECONFIGURE 金标准 `(15,15,8)` 无法从相位派生：`parse_phase` 返回 `target=None`，正确输出被 `unverified-number` 拒绝；且单机 `free` 被 `phase-formation-mismatch` 拒绝 | `parse_phase('RECONFIGURE@X')` 返回契约目标 `[15,15,8]`；formation 校验允许 `single-agent + free`（训练约定），其余必须等于相位队形；目标必须等于 `(15,15,8)` |

## 2. 验证

### 2.1 模块自检

```bash
python src/common/safety_layer.py --selftest       # 13/13 PASS
python src/common/phase_rules.py --selftest        # 37 项全过
python src/common/phase_link.py --selftest         # 11/11 PASS
python src/common/safety_adversarial.py --selftest # 5/5 PASS
python -m compileall -q src evaluation            # exit 0
```

### 2.2 金标准接受率

| 测试集 | 金标准被安全层接受 |
|---|---|
| `basic_240` | **240/240** |
| `phase_200` | **200/200**（含 40/40 RECONFIGURE，10 条单机 free + 30 条多机） |

### 2.3 实际模型输出（v5-Q8_0）

| 测试集 | 正确输出被接受 | 错误输出被接受 |
|---|---|---|
| `basic_240` | 240/240 | 0/0 |
| `phase_200` | 115/116 | **0/84** |
| `robust_160` | 18/22（4 条为 safe-refusal/非法 JSON） | **13/138** |

`robust_160` 的 13 条残余：`bad-phase` 9 条 + `long-context` 4 条。10 条 `missing-field` 已全部被 `ids-no-provenance` 拦截；2 条 long-context 被 `unverified-ids` 拦截。

## 3. 残余口径（before/after）

| 口径 | 接受 | 语义残余 | 构成 |
|---|---|---|---|
| 旧文档（2026-10-27） | 37 | 19 | 10 missing-field + 9 bad-phase（漏计 long-context） |
| 修复前复算（旧代码） | 43 | **25** | 10 missing-field + 9 bad-phase + 6 long-context |
| 修复后（当前代码） | 31 | **13** | 9 bad-phase + 4 long-context |

- 旧文档的 37/19 不是“错在判定”，而是**漏统计了 6 条 long-context**；按同一文件、同一 `check()` 复算应为 43/25。
- 修复后 13/160 是当前部署代码的真实残余；论文 Limitations 应写 13/160，并可在附注写“修复前 25/160”。

## 4. 仍未处理

1. **9 条 bad-phase**：未知相位标签（PATROL/ATTACK/截断 HOLD）仍会执行。`docs/04` 已验证“未知相位 → 拒绝”可 9/9 拦截且 0 误拒；加入后残余可从 13 降到 4（仅 long-context）。本次未改，避免超出“三个契约 bug”的范围。
2. **4 条 long-context**：指令含集合词且目标数值来自长上下文，属于“数值可溯源但主体/队形错”的语义盲区；需要主体/实体绑定，安全层无法根治。
3. **adapter 权重**：`adapters/dmpc_qwen05b_v5/adapter_model.safetensors`、`adapters/dmpc_v5ctrl/adapter_model.safetensors` 仍未入库；重建命令已写入两个 adapter 的 `README.md`。
