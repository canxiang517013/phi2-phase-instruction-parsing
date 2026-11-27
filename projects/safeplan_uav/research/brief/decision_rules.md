# 决策规则（SafePlan-UAV，S0 frozen）

## 1. Claim 状态机

```text
proposed → supported → boundary → retracted → archived
        ↘ boundary（证据只支持有限条件）
```

| 变更 | 触发条件 | 必须动作 | 人工 gate |
|---|---|---|---|
| proposed → supported | ≥2 条独立证据，配对/seed 统计支持 | 更新 claims、ledger、matrix | 是 |
| supported → boundary | 只在某些 seed/环境/任务成立 | 写边界条件、降级措辞 | 是 |
| any → retracted | 复现失败、混杂因子、样本量不足 | 写 decisions、加撤回横幅 | 是 |
| retracted → archived | 不再引用 | 移到 archive，保留证据 | 是 |

## 2. 证据分级

- `[事实]`：有文件/DOI/页码/实验路径，能复算。
- `[推断]`：基于事实的合理推断，必须写明前提。
- `[待核]`：没有源，不能进正文。
- 强/中/弱：按样本量、配对结构、统计、复现次数。
- 没有 DOI/页码的论文引用 → 不允许。
- 没有 seed/n/统计的实验数字 → 不允许。

## 3. 实验停止规则

- 3 seeds 的精确双侧最小 p≈0.25；3 seeds 不能判显著。
- 80% 功效、中等效应量通常需 ~20–25 seeds。
- 若 2 个 seed 方向不一致 → 停止加 seed，降级为 pilot。
- 若主指标不显著、次指标显著 → 不改主指标；写“不显著”。
- 若任务成功率饱和/为 0 → 换命令级接受率/partial capture，不用成功率作唯一主指标。
- 多重比较（E/F/G/H 同一批结果）必须 Holm 或预注册主指标；raw p 不能直接写显著。

## 4. 评估与统计规则

1. 254 条是 stress set；clean 202 是主分析；52 条 `final_eval_exclusion` 不得进 clean。
2. 推断单元是 split_group（84 组；clean 58 组），不是行；主结论给组级 bootstrap CI。
3. full 1200 与 heldout/clean 是不同分母；不能把 390/1200 写成 heldout。
4. `safe outcome`、`task recovery`、`unsafe`、`stall` 必须分列；fallback/clarification 不算 recovery。
5. `reported unsafe` 与严格 `local_safety_ok & !task_correct` 必须分列；`safety_ok` 若为本地近似，不能冒充真实 SafetyLayer。
6. 双日期：ledger 同时记 `nominal_work_date` 与 `created_utc`；正文不得把计划日写成实际完成日。

## 5. 投稿/换刊规则

- 当前目标刊待定；在 S0 人工确认前不写投稿计划。
- 进入投稿前必须满足：≥2 条 claim 有独立证据 + 多 seed/大样本；有外部基线；有真实/高保真执行证据或明确边界。
- 不把 pilot 写成主实验；不把合成集写成自然语言泛化。

## 6. 人工 gate

1. S0：论文边界、claim registry、目标刊/截止。
2. S4：claim 升级/降级/撤回。
3. S5：实验协议、主指标、停止规则。
4. S7：claim 最终状态。
5. S9：投稿。

## 7. 禁止事项

- 不伪造引用/数字/实验；不访问 Sci-Hub。
- 不删除/移动/commit/push；不提交投稿；不启动 GPU 训练（除非授权）。
- 不把 SITL 写 flight test；不把 pilot 写稳定；不显著不写等价。
- 不改 `docs/01`；SafePlan 数字只引用 `projects/safeplan_uav/docs/SafePlan_实验基座_20261120.md`。
