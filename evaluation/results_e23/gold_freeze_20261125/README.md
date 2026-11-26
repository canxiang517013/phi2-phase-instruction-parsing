# E23 robust gold freeze（外部参考真值冻结，2026-11-25）

- 冻结时间：2026-11-23T03:25:49.096953+00:00
- 来源：evaluation/testsets/robust_160.jsonl（SHA-256: d0d407891d8f7008e74f11676022edf536487ee361e8429307cc4e34b533effb）
- 独立性声明：本冻结的逐 ID 期望行为（expected/subject/judge_rule）取自归档测试集，
  **先于任何 pass-2 规则实现**，独立于当前 SafetyLayer 决策；pass-2 的规则前后比较
  （EA/N、CR/N）必须针对同一批冻结输出、同构建、同版本进行（E23-R8）。
- correct_if 语义：expected=None 的条目期望拒绝（含合同外标签 PATROL/ATTACK/ESCORT、
  空目标等）；expected 非空的条目仅在接受且匹配参考行为时计 CA。
- pass-2 规则实现完成后，禁止回改本冻结；如需修订，另立新冻结并注明原因。
