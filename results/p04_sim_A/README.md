# P0-4 experiment A logs (2026-10-29)

20 episodes × 6 commands × 3 models = 360 command-level samples.
Scene: AirSim Blocks, 4 UAV (Red_1/2/3 + Blue_1), PX4 SITL ×4.
Schedules: `schedules.json` (seed 20261029; one item from each phase_200 category +
one basic_240 item per episode; same schedules for all models).

| model | accepted | rate | latency p50/p95 |
|---|---|---|---|
| v5 Q5 | 61/120 | 50.8% | 613/781 ms |
| v5 Q4 | 62/120 | 53.4% | 651/742 ms |
| Qwen 0.5B Q8 | 23/120 | 19.3% | 293/427 ms |

- v5 Q5 vs Q4: McNemar p=0.678 (no detectable difference).
- v5 Q5 vs Qwen: p=3.0e-9.
- RECONFIGURE 0/19–20 for all models: safety-layer contract gap (x constants not
  derivable from `RECONFIGURE@<formation>`), not a model-capability result.
- Analysis: `evaluation/p04_sim_A_results.md`.

Files: `logs/commander_<tag>.jsonl`, `logs/mappo_<tag>.jsonl`,
`logs/driver_<tag>.log`; tags = A_v5_e00..e19, A_q4_e00..e19, A_qwen_e00..e19.
