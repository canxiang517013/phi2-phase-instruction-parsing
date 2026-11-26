# E09：3D 5 方法 ×10 seeds

- **问题**：phase-aware 元控制能否在 3D 四面体编队上优于 baseline。
- **设计**：5 方法 ×10 seeds ×2500 集；四面体、20 维观测、3 维动作、课程学习；主指标编队误差，次指标跟随误差/成功率。
- **代码**：`src/training/experiment_core_3d.py`；`scripts/analyze_3d_protocol.py`。
- **结果**：50/50 run 成功率 100%、0 碰撞；pair 1.28–1.61；80 项 Holm 0 显著；phase vs baseline 编队 −0.247 m、p=0.063。
- **证据**：`results/3d_paper_10seeds/`；`docs/3D定位决策_20261030.md`。
- **状态**：完整；负结果/饱和，只作边界。
- **未解决**：任务饱和、指标不敏感；不能外推实机。
- **与主张关系**：D（边界，不作主贡献）。
