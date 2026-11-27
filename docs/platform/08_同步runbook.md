# 08 · 同步 runbook

> 状态：**草案**（2026-11-26 起草，2026-11-27 更新）。本文件描述的步骤**都还没有执行**。每一步都可能改动主工作区或服务器上的文件，执行前需要人逐项确认。
> 适用场景：把重构分支 `restructure/platform-v1` 的内容落回主工作区和实验室服务器。2026-11-27 分支上完成了 SafePlan-UAV 线的归位（阶段 3a），AST 线的归位（阶段 3b）排在 E23 pass-2 之后，届时本文还要再更新一次。

## 1. 现在有三份不一样的副本

| 副本 | 位置 | 状态（2026-11-27） |
|---|---|---|
| **重构分支** | ZCode worktree，已推送到 `origin/restructure/platform-v1` | `master` + 快照 + 平台骨架 + SafePlan 归位。SafePlan 线的内容在 `projects/safeplan_uav/` |
| **主工作区** | `D:\2026-2027\Phi-2 QLoRA` | `master` @ `8ca2a71`（2026-11-19）。工作区里有大量未提交的改动，**内容已全部被快照 `688f63c` 吸收**（见 `docs/overview/baseline/main_vs_snapshot_20261126.md`）；2026-11-27 当天没有新的写入。SafePlan 线的内容仍在仓库根的旧位置 |
| **服务器** | `/home/abc/桌面/syc/` | `master` @ `cc44529`（2026-10-22），落后本地近一个月；有 2 个已修改文件和 10 个未跟踪目录（各轮训练的独立工作目录，其中 `syc-quant/` 约 30 GB）。布局尚未改动 |

远程 `origin` 上只有重构分支是最新的；本地 `master` 领先 `origin/master` 5 个提交，**没有推送过**。

## 2. 落回主工作区

主工作区是日常工作的位置，也是 145 个不入库文件（LoRA adapter、3v3 策略检查点等）唯一的本地副本。合并**只搬动被跟踪的文件**，这 145 个文件不会跟着走到新位置，所以下面要对它们分两类处理。

1. **确认没有别的会话在写主工作区。** 2026-11-26 上午还有会话往里写文件。
2. **先把不入库的文件复制到仓库外保存**：主工作区 `results/qwen_v04_seeds_20261125/adapter_*`（4 个目录、44 个文件，约 98 MB）复制到 `F:\phi2_artifacts\` 下。这 4 个目录在主工作区里是**未被忽略的未跟踪文件**，第 4 步的 `stash -u` 会把它们收走。
3. **确认快照确实吸收了全部未提交内容**：对照 `docs/overview/baseline/main_vs_snapshot_20261126.md`，"内容不同"一栏必须是 0 个；再确认 2026-11-26 之后主工作区没有新的改动（2026-11-27 中午检查时没有）。
4. **把未提交的改动整体存进 stash 作保险**：`git stash push -u -m "落地前备份 <日期>"`。被忽略的文件（下面第 6 步的 101 个）不进 stash，留在原地。
5. **合并**：`git merge --ff-only restructure/platform-v1`。
6. **搬运留在旧位置的被忽略文件**。合并之后在主工作区列出清单：

   ```bash
   python tools/path_map.py leftovers docs/overview/migrations/stage3a_safeplan.map.json
   ```

   2026-11-27 对主工作区试运行的结果是 101 个被忽略的文件、28 个文件夹：主工作区旧位置 `results/qwen_*` 里的 adapter，`results/game_3v3_*` 下的 `*.pth`，各结果目录里的 `.mimosa/` 工具状态，旧工作区里的 `papers/_tmp/`，一个台账备份。清单给出每个文件夹的目标路径（前面加 `projects/safeplan_uav/`）。逐个搬过去，例如：

   ```powershell
   Move-Item results\qwen_v04_20261120\fields\adapter projects\safeplan_uav\results\qwen_v04_20261120\fields\
   ```

   `.mimosa/` 与 `__pycache__/` 是工具状态，搬不搬都可以。
7. **把第 2 步存到仓库外的 4 个 adapter 目录放到新位置**：`projects/safeplan_uav/results/qwen_v04_seeds_20261125/`。合并后的 `.gitignore` 在新位置忽略它们。
8. **验证**，结果应与分支上的 `docs/overview/baseline/verification_stage3a_20261127.txt` 一致：

   ```bash
   python -m pytest -q
   python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research --manifest-mode repository
   python scripts/validate_research_artifacts.py --root research --manifest-mode repository
   python tools/manifest_eol_audit.py --root . --verify
   ```

   adapter 到位之后，`cd projects/safeplan_uav/results/<目录> && sha256sum -c MANIFEST.sha256` 应当全部通过；验证器的 `EXTERNAL_MISSING` 警告会减少。再跑一次 `leftovers`，结果应当是 0。
9. **恢复与归位无关的不入库文件**：`cr_*.json`、`crossref_batch.json`、`docs/.weekly_*_extracted.md` 从第 2 步的仓库外副本或 stash 里取回原位置。**不要**把 stash 里的文件整体放回：其中 240 个是分支已经按新路径跟踪的文件，放回去会在旧位置留下重复副本。
10. 确认无误后再 `git stash drop`。丢弃之前可以先看一眼 stash 里有没有分支上没有的东西。

不要用 `git stash pop`：它会把几十个已修改文件按旧基线再改一遍，与合并后的内容冲突。

**合并会有冲突的地方。** 分支改过 `scripts/validate_research_artifacts.py`、`.gitattributes`、`.gitignore`、`configs/manifest_external_assets.json`。主工作区如果有会话在 2026-11-26 之后改过这些文件，`--ff-only` 会失败；那时先在主工作区提交这些改动，再做一次真正的合并，并重跑第 7 步。

**带日期的记录。** `docs/11月27日工作记录_20261127.md` 等工作记录在分支上做过机械的路径替换。合并后如果主工作区的版本更新，以主工作区的内容为准，再对其中的路径做一次 `python tools/path_map.py rewrite … --dry-run` 查看差异。

## 3. 同步到服务器

### 3.1 两边的提交历史已经分叉

服务器上的 `cc44529`（"train: v6.3 修机号bug重训…"）与本地提交信息、日期相同的 `1572a81` 哈希不同。[推断] 本地后来对它做过 amend（本地历史里确有两次 amend 的记录）；两边树的差异尚未逐文件核对。直接 `git pull` 会报分叉。服务器上还有一个本地分支 `local-restructure-20261015`（2026-10-15 的 `llm/` 布局尝试）。

处理之前先弄清楚服务器上那两个已修改的文件（`.gitignore`、`README.md`）改了什么。

### 3.2 服务器上只存在于那里的东西

| 路径 | 大小 | 内容 |
|---|---|---|
| `syc-quant/` | 约 30 GB | AST 线 E20、E21 的模型与量化 3-seed 运行。**没有任何备份** |
| `syc-3D-train/` | 384 MB | 3D 各轮训练 |
| `syc_qwen_sft_v03_20261119/` | 110 MB | v0.3 SFT 训练，含 `adapter/` |
| `syc_qwen_ablation_20261120/` | 318 MB | 字段消融 |
| `syc_qwen_v04_20261120/` | 629 MB | v0.4 训练 |
| `syc_qwen_v04_seeds_20261125/` | 6.6 MB | v0.4 多 seed 的评测 |
| `syc_game3v3_randomized_20261120/` | 3.8 MB | 3v3 随机化 |
| `models/`、`wheels/`、`runs/`、`adapters/dmpc_v5_smoke/` | 6.2 GB、2.6 GB、76 MB、— | 基座模型、离线安装包、训练检查点 |

服务器磁盘已用 94%，剩余约 117 GB。动任何东西之前先确认空间。

负责人在 2026-11-27 决定：本轮**不给服务器做备份**。下面第 5 步因此不是前置条件，但 `syc-quant/` 没有备份这件事仍然成立。

### 3.3 步骤

1. 确认服务器上没有训练在跑。
2. 先把代码更新到位：先把本地的 `master` 推送到远程（**推送需要明确授权**），或用 `git bundle` 经 U 盘传递；然后在服务器上把 `master` 对齐到新的提交。对齐会丢弃服务器本地的 `cc44529`，先确认它与本地的对应提交内容一致。
3. 在服务器上跑一遍验证器与清单审计。服务器是 Linux、LF 检出，正好检验 `.gitattributes` 的规则在另一种换行约定下是否成立。
4. 更新代码之后，在服务器上执行 `python tools/path_map.py leftovers docs/overview/migrations/stage3a_safeplan.map.json`，列出仓库树里留在旧位置的不入库文件（预期为 0：服务器上被跟踪的 SafePlan 文件会直接检出在新路径）。上面表里的未跟踪训练目录不在仓库树里，**不需要迁移**，但它们与仓库内结果目录的对应关系应当登记下来（哪一轮训练对应 `projects/safeplan_uav/results/` 的哪个目录）。
5. 可选：给 `syc-quant/` 做一份备份或至少一份带哈希的清单。负责人已决定本轮不做。

服务器上的操作一律在 `/home/abc/桌面/syc/` 内进行，规则见 `AGENTS.md`。

## 4. 回退

- 主工作区：合并后若要回到合并前，`git reset --hard 8ca2a71`，再从 stash 恢复未提交改动；第 6 步搬走的文件按原路搬回。
- 服务器：`git reflog` 能找回 `cc44529`。
- 重构分支上的每一步都是独立提交，可以 `git checkout <提交>` 查看任意中间状态；冻结基线 `8ca2a71` 另有本地标签 `frozen/safeplan-s0s5-20261119`。
