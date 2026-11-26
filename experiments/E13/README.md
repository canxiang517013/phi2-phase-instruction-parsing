# E13：F 10 seeds（3D 边界）

- **问题**：在 10-seed 下，Arm F（只开 late）是否优于 baseline。
- **设计**：baseline 10 + Arm F 10；2500 集；编队/跟随；p_holm。
- **代码**：`src/training/experiment_core_3d.py`；`scripts/analyze_3d_protocol.py`。
- **结果**：F 编队 1.249 vs baseline 1.613，Δ −0.364 m，**p_holm=0.210**（不显著）；编队 6/10 更好、跟随 9/10 更好。
- **证据**：`results/3d_f10seeds_20261027/`；`docs/3D第三轮归因结果_20261027.md`。
- **状态**：完整；边界。
- **未解决**：80% 功效约需 25 seeds；不能写正结果。
- **与主张关系**：D（边界）。
