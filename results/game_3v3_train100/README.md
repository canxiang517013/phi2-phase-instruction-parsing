# 3v3 MAPPO 100 集训练（负结果）

- 训练：100 集，seed=20261103，CPU，约 109 s。
- 最终评估：`eval_final/eval_episodes.csv` 50 行，但 50 行指标完全相同；环境初始位置固定、无 jitter。
- **有效独立样本约 1**，不能把 50 行当作 50 个独立 episode。
- canonical 结论：该配置下 capture_success_rate=0、blue_wins=50/50、collision_rate=1.0、mean_collision_count=94；是未收敛负结果，不能外推为“MAPPO 不行”。
- 复现：`python src/training/train_game_3v3.py --episodes 100`（配置见 `config_snapshot.json`）；当前代码/结果未绑定提交，`run_meta` 待 P1 补齐。
