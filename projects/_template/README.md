# <项目名>

> 状态：立项（YYYY-MM-DD）
> 研究问题：<一句话>

## 这个课题研究什么

<两三段：要解决的问题、思路、与仓库里其他课题的关系。>

## 现状

<处于 S0–S10 的哪一步；目前最强的结论是什么；最大的缺口是什么。数字引用数字源，不在这里另存一份。>

## 目录导览

| 目录 | 内容 |
|---|---|
| `research/` | 科研工作区：brief、证据台账、实验台账、稿件 |
| `datasets/` | 数据（jsonl + schema + summary + MANIFEST） |
| `evaluation/` | 给定模型或策略在数据集上的判定产物 |
| `results/` | 训练与仿真运行的原始产物 |
| `scripts/`、`tests/`、`configs/` | 本项目专属的脚本、测试、配置 |
| `docs/` | 实验报告与设计说明 |

## 怎么跑

```bash
python tools/run.py <项目名> scripts/<脚本>.py --help
python scripts/validate_research_artifacts.py --root projects/<项目名>/research --manifest-mode repository
```

## 相关文档

- 数字源：`<路径>`
- 研究简报与决策日志：`research/brief/`
- 规范：`docs/platform/`
