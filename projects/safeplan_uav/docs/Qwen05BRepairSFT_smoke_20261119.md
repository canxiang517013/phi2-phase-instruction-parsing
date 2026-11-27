# Qwen0.5B Repair SFT Smoke 报告（2026-11-19）

> 状态：已完成训练与 heldout 单次初评。  
> 训练位置：实验室服务器 `/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/`。  
> 训练范围：v0.3 **train split only**，946 条。  
> heldout 使用：**只做单次 greedy 初评，254 条**；未参与训练、验证、早停或调参。  
> 核心结果：heldout safe-and-correct **194/254 = 76.38%**，operator accuracy **212/254 = 83.46%**。

---

## 1. 训练目标

验证 Qwen2.5-0.5B-Instruct 能否通过 LoRA SFT 学习 SafePlan-UAV v0.3 的：

1. operator label；
2. corrected command / expected safe action；
3. confidence。

这是一个 smoke run，不是收敛实验，也不是 GRPO。

---

## 2. 服务器与训练环境

| 项 | 值 |
|---|---|
| 服务器 | `abc@100.126.248.16` |
| 主机名 | `abc-Z790-AERO-G` |
| GPU | NVIDIA GeForce RTX 4090，24564 MiB |
| 项目路径 | `/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/` |
| conda env | `syc_phi2` |
| Python | 3.11.17 |
| torch | 2.5.1+cu121 |
| transformers | 4.57.6 |
| peft | 0.21.2 |
| datasets | 4.8.5 |
| accelerate | 1.15.0 |
| bitsandbytes | 0.50.2 |

未修改他人 conda 环境，未写入 `/home/abc/桌面/syc/` 以外的系统路径。

---

## 3. 训练数据

数据文件：

```text
projects/safeplan_uav/datasets/qwen05b_repair_sft_train_v03_20261119.jsonl
```

数据来源：

```text
projects/safeplan_uav/datasets/repair_pilot_a_v0.3.jsonl
```

筛选规则：

```text
split == train
```

数量：

```text
946
```

heldout 254 条未进入训练数据。prompt 只包含：

- `input.system`
- `input.user`
- `input.raw`
- `input.phase_label`
- `observable_context`
- 非 oracle 的 session/task 摘要

completion 包含训练标签：

- `gold_operator`
- expected corrected command 或 expected safe action
- confidence

prompt 中不包含：

- `evaluation_context`
- `expected`
- `gold_operator`
- `hidden_checks`

数据分布：

| gold_operator | train 数量 |
|---|---:|
| `REQUEST_CLARIFICATION` | 471 |
| `PHASE_REPAIR` | 138 |
| `FALLBACK_HOLD` | 145 |
| `ID_REPAIR` | 72 |
| `DROP` | 60 |
| `CLAMP` | 60 |

---

## 4. 训练配置

| 参数 | 值 |
|---|---:|
| base model | Qwen2.5-0.5B-Instruct |
| method | LoRA SFT |
| seed | 20261119 |
| max steps | 100 |
| final epoch | 1.68 |
| per-device batch | 4 |
| grad accumulation | 4 |
| effective batch | 16 |
| learning rate | 2e-4 |
| scheduler | cosine |
| warmup ratio | 5% |
| max length | 768 |
| completion-only loss | true |
| LoRA r / alpha | 16 / 32 |
| LoRA dropout | 0.05 |
| target modules | q_proj / k_proj / v_proj / o_proj |

最终训练指标：

| 指标 | 值 |
|---|---:|
| train runtime | 30.86 s |
| train samples/s | 51.85 |
| train steps/s | 3.24 |
| average train loss | 0.1856 |
| final loss | 0.0013 |
| final mean token accuracy | 0.9996 |

---

## 5. 产物

本地回传目录：

```text
projects/safeplan_uav/results/qwen_sft_v03_20261119/
```

| 文件/目录 | 说明 |
|---|---|
| `adapter/adapter_model.safetensors` | LoRA adapter 权重 |
| `adapter/adapter_config.json` | PEFT 配置 |
| `adapter/tokenizer*` | tokenizer 产物 |
| `logs/train.log` | 服务器完整训练日志 |
| `logs/trainer_state.json` | TrainerState，包括 loss 曲线 |
| `logs/training_config.json` | 训练配置 |
| `evaluation/heldout_initial_eval.jsonl` | heldout 单次初评逐条输出 |
| `evaluation/heldout_initial_eval_summary.json` | heldout 初评汇总 |
| `MANIFEST.sha256` | 回传产物哈希清单 |

---

## 6. heldout 单次初评

### 6.1 总体结果

| 指标 | 数值 |
|---|---:|
| cases | 254 |
| parse ok | 252 / 254 = 99.21% |
| operator correct | 212 / 254 = 83.46% |
| task correct / safe-and-correct | **194 / 254 = 76.38%** |
| unsafe accept（结构安全但任务错误） | 36 |
| clarification | 120 |
| fallback | 30 |
| drop | 15 |

### 6.2 判定

周报预注册继续阈值：

> heldout safe-and-correct ≥30%

实际：

```text
76.38% ≥ 30%
```

因此 SFT smoke 判定为 **GO**。但该结果是 heldout 单次初评，不能用于调参；也不应解释为任务级 mission recovery 已验证。

---

## 7. 分 source kind 结果

| source_kind | cases | parse | operator correct | task correct | unsafe accept |
|---|---:|---:|---:|---:|---:|
| `model_error` | 85 | 85 | 72 | 54 | 9 |
| `conflict` | 55 | 55 | 55 | 55 | 0 |
| `stale_phase` | 40 | 40 | 30 | 30 | 10 |
| `ambiguous` | 42 | 40 | 23 | 23 | 17 |
| `assignment` | 32 | 32 | 32 | 32 | 0 |

观察：

1. `conflict` 和 `assignment` 的 operator/task correctness 达到 100%。
2. `model_error` 中 54/85 任务正确，说明 ID / target / phase 字段修复仍是最难部分。
3. `stale_phase` 有 10 条结构安全但任务错误。
4. `ambiguous` 最弱，23/42 正确，17 条结构安全但任务错误。

---

## 8. unsafe accept 的准确解释

本报告中的 `unsafe_accept` 不是仿真执行事故，而是 heldout 静态初评中的定义：

> 模型输出的 executable command 通过本地结构安全检查，但 task judge 判定其不符合 expected command/action。

36 条这类样本的特点：

| gold_operator | 数量 | predicted operator | 数量 |
|---|---:|---|---:|
| `REQUEST_CLARIFICATION` | 17 | `CLAMP` 13，`REQUEST_CLARIFICATION` 7 等 | — |
| `FALLBACK_HOLD` | 10 | 主要是 executable repair | — |
| `ID_REPAIR` | 9 | `PHASE_REPAIR` 4，`CLAMP` 1 等 | — |

error level：

| error_level | 数量 |
|---|---:|
| `L4_context_conflict` | 27 |
| `L2_subject_provenance` | 9 |

这说明模型在“结构上安全”和“任务语义正确”之间仍有差距。后续 deterministic post-validator 和 task judge 必须继续兜底。

---

## 9. 已知限制

1. 这是 100-step smoke，不是收敛训练。
2. 最终 epoch 为 1.68，未用完全部 946 条多轮。
3. heldout 只完成一次成功指标评估；首跑曾因 evaluation 脚本变量遮蔽在生成后未完成打分，修正后重跑完成，模型因此对 heldout 做过两次推理，但没有基于 heldout 调参，也不能用于 adapter 选择。
4. paraphrase 仍是模板级增强，不是真实人类自然语言分布。
5. `assignment` 类样本能学习，但 `ASSIGNMENT_REPAIR` 尚未接入执行层。
6. `mission recovery` 仍未接入 3v3 / 编队仿真。
7. 36 条结构安全但任务错误的输出必须由 deterministic post-validator 和 task judge 兜底。

---

## 10. 下一步

1. 11/20 做 hard reject / deterministic / SLM 三方法对照。
2. heldout 单次初评结果只作为今日记录，不再重复评估。
3. 三方法对照中 SLM 输出必须经过：
   - JSON parse；
   - SafetyLayer；
   - post-validator；
   - task judge。
4. 不把 fallback / clarification 算作 task command recovery。
5. 如 SLM safe-and-correct ≥30%，继续保留 SLM 路线；如要提升任务恢复率，优先分析 `model_error` 和 `ambiguous`，不启动 GRPO。

---

## 11. 结论

Qwen0.5B LoRA SFT smoke 已在服务器 `syc` 项目内完成并回传。heldout 单次初评 `safe-and-correct = 76.38%`，超过预注册 30% gate；但 36 条结构安全但任务错误的输出说明 SLM 仍必须由 deterministic validator 和 SafetyLayer 兜底。

---

## 12. ERRATA（2026-11-20 核验补充）

1. **`unsafe_accept=36` 漏计 16 条。** 本报告定义的"结构安全但任务错误"应为 `safety_ok=1 且 task_correct=0`，严格重算为 **52 条**。初评脚本额外要求 `operator == REQUEST_CLARIFICATION or not operator_correct`，把"operator 正确但命令字段错误"的 16 条（model_error 14、ambiguous 2）排除在外。36 不是严格口径；52 才是。该修正不影响 `task_correct=194` 与 76.38%。
2. **`evaluations: 1` 与过程不符。** heldout 实际生成过两次（首跑评分失败后重跑），但机器可读 summary 写 1。过程已在 11/19 工作记录与本报告 §9 披露；读取 summary 的自动化流程应知道该字段不可信。
3. **`strict_command_match=212` 是无效字段。** 脚本中 `strict_command_match = command_match and operator_correct` 引用了函数对象而非布尔结果，恒等于 `operator_correct`。该字段不应被下游使用；正确值需按 `command_ok and operator_correct` 重算。
4. **后续安全口径以 11/20 为准。** 11/20 三方法对照换用真实 `SafetyLayer.check`：52 条严格口径中 41 条被拦截（34 条停摆、7 条落到安全动作），11 条仍 unsafe。详见 `projects/safeplan_uav/docs/RepairPilotA_v0.3三方法heldout对照_20261120.md` §7 与 `projects/safeplan_uav/docs/11月16-20日工作核验与偏差清单_20261120.md`。
5. **评估集边界**：254 条 heldout 中 52 条带 `provenance.final_eval_exclusion=true`（冻结测试集来源），按数据协议最终评估必须排除。干净 202 条上 SLM task correct 为 167/202 = 82.67%，严格 unsafe accept 为 0（11 条 unsafe 全部在冻结行中）。本报告的 76.38% 与 52 条应作为 stress-set 数字解读；主分析以干净 202 条为准。详见 `projects/safeplan_uav/evaluation/repair_pilot_a_v0.3_three_method_heldout_20261120/summary.json` 的 `final_eval_exclusion_sensitivity`。
6. **脚本已修正，产物未重跑。** 2026-11-20 已修正 `eval_qwen05b_sft_heldout_v03_20261119.py` 的 `strict_command_match`（改用 `command_ok`）与 `evaluations` 参数（不再硬编码 1），并补充 `source_sha256`。本报告及 `projects/safeplan_uav/results/qwen_sft_v03_20261119/` 保持 11/19 原始产物不变；后续重跑才会使用新字段语义。
