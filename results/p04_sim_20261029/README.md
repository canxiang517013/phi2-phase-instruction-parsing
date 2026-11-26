# P0-4 四机闭环日志（2026-10-29）

场景：UE4 Blocks + AirSim，4 机 Red_1/2/3 + Blue_1；PX4 SITL ×4；DDS + phase_gen + mission_commander + MAPPO。
每集 2 条英文指令：ASSEMBLE→triangle (20,10,5)；RECON→single (30,20,5)。每模型 3 集。

| 模型 | 接受/拒绝 | SLM 延迟 | leader 到达 | full_task_success | avg pos error | terminal max err | min follow |
|---|---|---|---|---|---|---|---|
| v5 Q5 | 6/0 | 731 ms | 3/3 | 0/3 | 55.3 m | 75.8 m | 0.339 |
| v5 Q4 | 6/0 | 690 ms | 3/3 | 0/3 | 55.3 m | 75.6 m | 0.333 |
| Qwen 0.5B Q8 | 3/3 | 385 ms | 3/3 | 0/3 | 56.2 m | 60.0 m | 0.464 |

- Qwen 的 3 次拒绝原因均为 `ids-invalid`（`uav_id`/`uav_position` 而非 `uav_ids`/`target`）。
- 9/9 集 full_task_success=false：执行器/编队误差主导，闭环不用于统计性能。
- 分析：`evaluation/p04_sim_results_20261029.md`。

文件：`commander_<tag>.jsonl`（mission_commander 日志）、`mappo_<tag>.jsonl`（MAPPO 逐 tick + episode_end）、`p04_<tag>.log`（PX4/ROS 启动与运行日志）。tag = v5q5_e1..e3 / q4_e1..e3 / qwen_e1..e3。
