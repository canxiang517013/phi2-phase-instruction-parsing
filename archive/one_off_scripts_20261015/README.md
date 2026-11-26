# one_off_scripts_20261015：2026-10-15 结构重构的遗留物

> 状态：归档（2026-11-26 从仓库根移入）。**只增不改。**

| 文件 | 当时的用途 | 现在还有没有用 |
|---|---|---|
| `cleanup_old_structure.py` | 2026-10-15 重构的清理脚本：`git rm` 已迁入 `src/` 的旧文件。文件里列出了旧名到新名的完整映射 | 作为迁移记录保留。查"某个旧路径搬到哪里去了"时可以看它 |
| `migrate_2d_to_3d.py` | 把师兄仓库的 2D `experiment_core.py` 扩成 3D 版本的一次性脚本。输入是上游克隆目录，该目录不在本仓库 | 不能直接运行 |
| `prepare_training_bundle.py` | 组装 `training_3d_bundle/` 与同名 zip、生成 `SHA256SUMS.txt` | 一次性，已执行过 |
| `_fg_summary.json` | 3D 归因实验 B、E、F、G 各臂的汇总数值，分析过程的中间产物 | 已被 `results/3d_*/` 下的正式汇总取代 |
| `启动指令` | 启动 llama.cpp server 加载 v5 Q5_K_M GGUF 的一行命令 | 命令本身仍可用，见下 |

`启动指令` 的内容是一条启动命令，需要 GGUF 文件（在 `F:\phi2_artifacts\gguf\`）与本地编译的 llama.cpp。
