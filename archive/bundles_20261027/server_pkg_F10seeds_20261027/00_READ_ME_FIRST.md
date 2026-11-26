# Arm F 扩到 10 seeds（2026-10-27）

## 目的

第三轮结果：Arm F（无 bounds + late 0.3%）3 seeds 编队误差 **1.109 ± 0.097 m**，late 24/24 全生效；相对 3-seed baseline 的差值为 −1.104 m（t p=0.050，置换最小 p=0.25），方向明确但样本量不够判显著。

本包把 F 补齐到 **10 个预注册种子**，与 10-seed baseline 做配对检验，只预先注册两个指标（`final_pairwise_error`、`auc_pairwise_error`），Holm 只校正 2 项。

## 包内已带

- **F 已有的 3 个种子**（21/618/2024）的文本结果：`results_3d_armF_nobounds_late03/`；
- **10-seed baseline**（`baseline_10seeds/`，来自 50-run 主协议，含 results.json.gz 与 config）；
- 训练/分析/自检脚本。

脚本带 `--resume`，已有 3 个 run 会被跳过，只跑新增的 7 个种子：7 / 999 / 31415 / 456 / 789 / 555 / 8888。

## 运行

```bash
# 1) XFTP 上传 server_pkg_F10seeds_20261027.zip 到 /home/abc/桌面/syc/
cd /home/abc/桌面/syc
unzip -o server_pkg_F10seeds_20261027.zip
cd server_pkg_F10seeds_20261027

# 2) 环境
conda activate mappo3d
curl -s http://127.0.0.1:11434/api/tags | grep deepseek

# 3) 校验与自检
sha256sum -c SHA256SUMS.txt
python test_round3_smoke.py          # 期望 ALL PASS

# 4) 扩跑（约 1.6 h）
bash run_F_10seeds_extension.sh

# 5) 预注册分析
bash analyze_F_10seeds.sh
```

## 预期与判定

- F 臂 run 数应为 10（脚本末尾会打印）。
- `check_late.py` 应显示每条 run 的 late 生效 > 0（3-seed 时是 24/24）。
- `analysis_armF_10seeds/analysis_summary.md` 中只会有 2 项配对检验：
  - `final_pairwise_error`：Δ = phase − baseline，负值表示 F 更好；
  - `auc_pairwise_error`：同上。
- 判定规则（事先写死）：
  - `final_pairwise_error` 的 `p_holm < 0.05` 且 Δ < 0 → **F 相对 baseline 的优势成立**，3D 可从“负结果章节”改写为“去掉 bounds 提示后的 phase-aware 正结果”；
  - 不显著 → 3D 按饱和/负结果章节处理，不再加种子；
  - 若 Δ > 0 且显著 → F 反而更差，回到归因（检查 w_success 轨迹与 late 更新方向）。

## 回传

```
results_3d_armF_nobounds_late03/     # 10 个 phase run（含新增 7 个）
analysis_armF_10seeds/
logs/
```

`.pth` 权重不用回传。

## 注意

- 所有文件放在 `/home/abc/桌面/syc/` 内。
- 不要删除包内已有的 3 个 run；`--resume` 依赖它们的 `results.json`。
- 3-seed 的结论只作方向参考；本轮的 10 seeds 才是可写进论文的样本量。
