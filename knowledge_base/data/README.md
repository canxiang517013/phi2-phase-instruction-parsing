# data/：知识库数据结构

| 文件 | 结构 | 用途 |
|---|---|---|
| `project.json` | `meta`, `claims[]`, `experiments[]`, `issues[]`, `numbers{}` | 总览、实验、问题 |
| `timeline.json` | `events[]`, `turning_points[]` | 时间线 |
| `papers.json` | `papers[]`：id/kind/title/year/venue/doi/arxiv/zotero/access/bilingual/problem/method/difference/repro | 论文库 |
| `learning.json` | `modules[]`, `weeks[]` | 学习路径摘要 |
| `stages.json` | `stages[]`：论文/文档/代码/概念/练习/验收/坑 | 9 个阶段材料包 |
| `graph.json` | `nodes[]`, `edges[]` | 知识图谱 |

## 约定

- `id` 稳定：主张 A–D、实验 E1–E18、问题 I1–I10、模块 M0–M4、论文 PPO/GAE/MAPPO/QMIX/MADDPG/AST01–11/CAIC/LieQ/Kong2024/Tang2024/HiPER/LMUCS。
- `status` 只用：`main` / `main-downgraded` / `boundary`（主张）；`complete*` / `pilot` / `partial` / `retracted` / `not-integrated`（实验）。
- 数字以 `docs/01_实验基座_20261027.md` 为准；`numbers{}` 只放跨页面复用的关键数字。
- 新增论文/实验时同步 `graph.json` 节点/边，并跑 `knowledge_base/notebooks/` 的校验（JSON parse）。
