# tools/：仓库工具

> 状态：现行说明（2026-11-26）。全部只读或显式加参数才写入，用仓库根作 cwd 运行。

| 工具 | 作用 | 何时用 |
|---|---|---|
| [`inventory.py`](inventory.py) | 生成资产清单：目录结构、代码模块、文档、数据与结果目录 | 内容变动后重新生成，或想查某个文件在哪 |
| [`manifest_eol_audit.py`](manifest_eol_audit.py) | 以 MANIFEST 记录的哈希为准绳，判定每个被清单覆盖的文件的换行符类别，生成保持字节一致的 `.gitattributes` 规则；报告被 `.gitignore` 静默忽略的清单条目 | 新增带清单的目录之后、提交之前 |
| [`check_doc_links.py`](check_doc_links.py) | 找出文档里引用了但已不存在的仓库路径 | 移动文件之后 |
| [`path_map.py`](path_map.py) | 用可逆的路径映射移动文件：计划、执行、改写引用、逐文件校验 blob | 迁移或归位 |
| [`run.py`](run.py) | 运行项目脚本，同时把仓库根和项目根放进 `sys.path` | 跑 `projects/<name>/scripts/` 下的脚本 |

## inventory.py

```bash
python tools/inventory.py --root . --out docs/overview/inventory
```

输出四个文件：`tree.md`、`modules.md`、`documents.md`、`data_results.md`。只统计被 Git 跟踪的文件。

## manifest_eol_audit.py

```bash
python tools/manifest_eol_audit.py --root . --verify                 # 审计并校验哈希
python tools/manifest_eol_audit.py --root . --write-attributes       # 把缺失的规则追加到 .gitattributes
```

判定类别：

| 类别 | 含义 | 对应规则 |
|---|---|---|
| a | 暂存区里的 blob 就是清单记录的字节 | `-text` |
| b | 清单记录的是 CRLF 字节，blob 是 LF | `text eol=crlf` |
| x、? | 已跟踪但内容变了、或未跟踪；暂存后成为 a 类 | `-text` |
| bin | 二进制，Git 不转换 | 不需要 |
| m、u | 混合换行；或 blob 与工作区都对不上清单 | 无法用规则还原，需要人处理 |
| g | 被 `.gitignore` 忽略，Git 看不见 | 修忽略规则，或在 `configs/manifest_external_assets.json` 里声明 |

退出码 0 表示没有 m、u 类文件且校验全部通过；g 类不改变退出码，需要自己判断是否已声明为外部资产。

## check_doc_links.py

```bash
python tools/check_doc_links.py --verbose                                        # 列出全部失效引用
python tools/check_doc_links.py --baseline docs/overview/baseline/dangling_refs_baseline_20261126.txt
```

只识别反引号里和 Markdown 链接里的仓库路径（以顶层目录名开头），`文件:行号` 形式的引用按文件部分检查。`docs/01` 到 `docs/05` 是项目内的简写，不当作路径。带 `--baseline` 时只对新增的失效引用报错。

## path_map.py

```bash
python tools/path_map.py plan        --spec moves.json --out map.json
python tools/path_map.py attrs-save  map.json --out attrs.json        # 移动之前
python tools/path_map.py apply       map.json [--dry-run]
python tools/path_map.py rewrite     map.json [--dry-run] [--also <额外要改写的文件>]
python tools/path_map.py verify      map.json --baseline <移动前的提交> [--allowlist allow.json]
python tools/path_map.py attrs-check map.json --baseline attrs.json [--write-attributes]
python tools/path_map.py resolve     map.json <旧路径>
```

`moves.json` 是 `[{"from": …, "to": …, "include": […]}, …]`，`include` 是可选的通配符，匹配 `from` 目录下**直接子项**的名字，用于只移走一个目录里的部分内容。

六条保证：

1. `verify` 逐个核对每个被移动文件的 blob 与移动前完全相同，只放过 `--allowlist` 里列出的、确实需要改路径的登记类文件。
2. 换行属性不在文件内容里，而在 `.gitattributes` 里，所以路径一变它就可能变，而校验 blob 发现不了。`attrs-save` 在移动前记下每个文件的实际属性，`attrs-check` 在移动后比对，能把漂移的补回去。
3. `rewrite` 默认只改 Markdown 文档。结果汇总、数据集摘要、各种登记表和运行记录里也有路径，但它们是证据或配置，不是文档；确实要跟着改的，用 `--also` 逐个点名。
4. 任何被清单锁定的文件、`run_meta.json`、`config_snapshot.json`、日志、归档、基线与迁移记录都不改。
5. 每次改写都做反向替换校验：把新路径换回旧路径必须得到原文，否则该文件不动。
6. 原来直接位于仓库根的文件或目录（交付包、一次性脚本）名前没有目录，**不改写**。带日期的记录里引用它们，说的是当时运行或上传的东西，保持原文。

被锁定的文件里出现的旧路径不改，用 `resolve` 查它现在在哪。

规范见 [`docs/platform/03_数据与结果存储规范.md`](../docs/platform/03_数据与结果存储规范.md) 与 [`docs/platform/04_文档体系规范.md`](../docs/platform/04_文档体系规范.md)。
