# E06：2D 相位→SLM→安全层→PX4 闭环（实验 A）

- **问题**：Q4 相对 Q5 是否在闭环中退化；0.5B 的解析缺陷会不会变成任务失败；安全层是否兜住。
- **设计**：4 机（Red_1/2/3 + Blue_1）；20 个固定 schedule ×6 条指令（phase_200 五类各 1 + basic 1）；3 模型（v5 Q5 / v5 Q4 / Qwen2.5-0.5B Q8）；共 60 集、360 条命令；同 schedule 跨模型配对。
- **指令时间线**：每条命令前发 phase Header + 5Hz heartbeat，0.3s 后发 NL；间隔 1.5s；命令结束后保持 heartbeat 45s。
- **指标**：命令级安全层接受率（主）、拒绝原因、SLM 延迟 p50/p95；leader 到达、formation complete、avg position error、min follow retention（次）。
- **结果**：
  - v5 Q5：61/120 = 50.8% [42.0, 59.6]；613/781 ms
  - v5 Q4：62/120 = 53.4% [44.4, 62.3]；651/742 ms；vs Q5 McNemar **p=0.678**
  - Qwen Q8：23/120 = 19.3% [13.2, 27.3]；vs Q5 **p=3.0e-9**
  - RECONFIGURE 三类模型 0/19–20，原因 `unverified-number[x]:±15`（契约缺口）
  - 60/60 `full_task_success=false`，avg position error 57–62 m（执行器 gap）
- **证据**：`evaluation/p04_sim_A_results.md`；`results/p04_sim_A/`（schedules + 180 日志 + MANIFEST）；`results/p04_sim_20261029/`（9 集 pilot）。
- **运行**：
  ```bash
  python evaluation/gen_p04_schedules.py > results/p04_sim_A/schedules.json
  python -m llama_cpp.server --model phi2-phased-v5-q5_k_m.gguf \
    --model_alias phi2-phased-v5-q5_k_m.gguf --host 0.0.0.0 --port 8080 --n_ctx 512 --n_gpu_layers -1
  PREFIX=A_v5 START=0 END=19 PHI2_MODEL=phi2-phased-v5-q5_k_m.gguf \
    bash scripts/p04_run_A_batch.sh
  python evaluation/analyze_p04_A.py
  ```
- **状态**：完整命令级；任务成功率不作主指标。
- **未解决**：RECONFIGURE 契约；执行器 gap；Qwen 600-tick 偏差；4 机单场景。
- **与主张关系**：B（Q4 无可检测代价）、C（安全层兜住 Qwen）、E（工程链路）。
