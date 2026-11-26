# scripts/：本项目专属的实验脚本

文件名不带日期；哪天跑的、用了哪个 seed，由运行目录和 `run_meta.json` 记录。

脚本里用 `ROOT = Path(__file__).resolve().parents[1]` 定位项目根，输入输出都写在项目内。运行时用启动器，它会同时把仓库根和项目根放进 `sys.path`：

```bash
python tools/run.py <项目名> scripts/<脚本>.py [参数]
```

| 脚本 | 用途 | 入参 | 产出 |
|---|---|---|---|
| — | — | — | — |
