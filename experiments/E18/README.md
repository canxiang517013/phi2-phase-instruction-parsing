# E18：外部 0.5B 基线（B1 / B1b / B2）

- **问题**：2.7B 的优势是否只是“没和同尺寸模型比”；0.5B 同预算能否达到 schema 保真。
- **设计**：
  - B1：Qwen2.5-0.5B-Instruct Q4 zero-shot，600 条同 prompt/同判分。
  - B1b：同一 330 条、400 步、LoRA r=8 微调；Q8/Q4。
  - B2：LMUCS 官方 Qwen2.5-0.5B Q4 原生任务（7600 条），EM/CA。
- **代码**：`scripts/eval_ollama_baseline.py`；`src/training/train_qlora.py`（`PHI2_QWEN=1`）；`evaluation/eval_run.py`。
- **结果**：
  - B1：basic 0/240、phase 0/200、schema 0/440。
  - B1b：Q8 phase 35.5%/basic 1.7%；Q4 phase 21.5%/basic 16.2%；Q4−Q8 **−14.0pp**（p=8.4e-6）。
  - B2：EM 85.49%、CA 91.34%、平均 0.2706s；before EM 6.37/CA 38.72。
- **证据**：`evaluation/results_ollama/`；`evaluation/b1b_qwen_baseline.md`；`evaluation/lmucs_native_accuracy.txt`。
- **状态**：B1/B2 完成；B1b 单 seed、400 步。
- **未解决**：0.5B 多 seed/更长步数；LMUCS → 本项目 JSON 适配层未写。
- **与主张关系**：A（2.7B 最低可用容量）、B（容量×量化假设）。
