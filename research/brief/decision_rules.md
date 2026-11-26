# 决策规则（S0 artifact）

## 1. Claim 状态机

```text
proposed → supported → boundary → retracted → archived
        ↘ boundary（证据只支持有限条件）
```

| 变更 | 触发条件 | 必须动作 | 人工 gate |
|---|---|---|---|
| proposed → supported | ≥2 条独立证据，配对/seed 统计支持 | 更新 `claims.json`、ledger、matrix | 是 |
| supported → boundary | 只在某些 seed/环境/任务成立 | 写边界条件、降级措辞 | 是 |
| any → retracted | 复现失败、混杂因子、样本量不足 | 写 `decisions.md`、加撤回横幅 | 是 |
| retracted → archived | 不再引用 | 移到 archive，保留证据 | 是 |

## 2. 证据分级

- `[事实]`：有文件/DOI/页码/实验路径，能复算。
- `[推断]`：基于事实的合理推断，必须写明前提。
- `[待核]`：没有源，不能进正文。
- 强/中/弱：按样本量、配对结构、统计、复现次数。
- 没有 DOI/页码的论文引用 → 不允许。
- 没有 seed/n/统计的实验数字 → 不允许。

## 3. 实验停止规则

- 3 seeds 的置换最小 p=0.25；3 seeds 不能判显著。
- 80% 功效、中等效应量通常需 ~20–25 seeds。
- 若 2 个 seed 方向不一致 → 停止加 seed，降级为 pilot。
- 若主指标不显著、次指标显著 → 不改主指标；写“不显著”。
- 若任务成功率饱和/为 0 → 换命令级接受率/leader 指标，不用成功率作主指标。

## 4. 投稿/换刊规则

- AST 继续条件（满足任意两条）：有实机/高保真；≥2 条主张有 10-seed 或大样本；同刊有 2 篇可直接对话竞品。
- 换刊条件（任意一条）：6 个月内无实机且 AST 同方向都有实机；外部基线失败；图表门槛撑不住。
- 备选：Neurocomputing > JIRS > ASOC。

## 5. 人工 gate

1. S0：目标、主张、截止、换刊规则。
2. S4：claim 升级/降级/撤回。
3. S5：实验协议、主指标、停止规则。
4. S7：claim 最终状态。
5. S9：投稿。

## 6. 禁止事项

- 不伪造引用/数字/实验；不访问 Sci-Hub。
- 不删除/移动/commit/push；不提交投稿；不启动 GPU 训练（除非授权）。
- 不把 SITL 写 flight test；不把 pilot 写稳定；不显著不写等价。
- 不改 `docs/01` 的口径；冲突写 `decisions.md`。
