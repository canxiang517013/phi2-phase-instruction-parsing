# tools/：仓库工具

> 状态：现行说明（2026-11-27）。全部只读或显式加参数才写入，用仓库根作 cwd 运行。`path_map.py` 与 `check_doc_links.py` 有回归测试：`tests/test_path_map.py`。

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

清单条目相对于什么，由条目实际存在的位置决定，依次试探三个基准：清单所在目录 → 项目目录（清单位于 `projects/<name>/` 之内时）→ 仓库根。报告里的 `base=dir`、`base=project`、`base=repo` 表示选中的是哪一级。结果目录里的清单通常是 `dir`；项目内跨目录的清单是 `project`（项目目录镜像了仓库根的目录名，所以 SafePlan 线归位时这 6 份清单一个字节都没变）。

## check_doc_links.py

```bash
python tools/check_doc_links.py --verbose                                        # 列出全部失效引用
python tools/check_doc_links.py --baseline docs/overview/baseline/dangling_refs_baseline_20261127.txt
python tools/check_doc_links.py --baseline <旧基线> --map docs/overview/migrations/<映射表>.json
```

检查两类引用：

- **反引号里的仓库路径**（以顶层目录名开头）：从仓库根读；以 `./`、`../` 开头的，相对于所在文件读。`文件:行号` 形式的引用按文件部分检查。`docs/01` 到 `docs/05` 是项目内的简写，不当作路径。
- **Markdown 链接的目标**（只在 `.md` 文件里，图片语法不算）：按 Markdown 的语义，相对于所在文件读。

含 `...`、尖括号等记号的是缩写或模板，不当作路径。`archive/`、`.zcode/`、`docs/overview/baseline/`、`docs/overview/migrations/`、`tests/` 不扫描：前四类按约定保存迁移前的路径，测试里的路径由运行测试来检验。

带 `--baseline` 时只对新增的失效引用报错；再带 `--map` 时，先把基线里的路径按映射表换算到新位置再比较，这样写法随迁移变化的既有失效引用不会被当成新增。

## path_map.py

```bash
python tools/path_map.py plan          --spec moves.json --out map.json
python tools/path_map.py attrs-save    map.json --out attrs.json        # 移动之前
python tools/path_map.py apply         map.json [--dry-run]
python tools/path_map.py rewrite       map.json [--dry-run] [--also <额外要改写的文件>]
python tools/path_map.py verify        map.json --baseline <移动前的提交> --allowlist hand_edited.json
python tools/path_map.py attrs-check   map.json --baseline attrs.json [--write-attributes]
python tools/path_map.py map-attributes map.json [--dry-run]            # 把 .gitattributes 里的规则搬到新路径
python tools/path_map.py resolve       map.json <旧路径>
python tools/path_map.py leftovers     map.json [--root <另一个检出目录>] [--verbose]
```

`moves.json` 是 `[{"from": …, "to": …, "include": […]}, …]`，`include` 是可选的通配符，匹配 `from` 目录下**直接子项**的名字，用于只移走一个目录里的部分内容。

七条保证：

1. `verify` 把暂存区与移动前的提交逐文件比较。基线里已有的每个文件必须满足三者之一：逐字节相同；在 `--allowlist`（手工编辑过的文件）里；或者把两边都按映射换回旧路径之后完全相同，也就是**只差映射表能解释的路径**。其余一律算问题。
2. 换行属性不在文件内容里，而在 `.gitattributes` 里，所以路径一变它就可能变，而校验 blob 发现不了。`attrs-save` 在移动前记下每个文件的实际属性，`attrs-check` 在移动后比对，能把漂移的补回去。
3. `rewrite` 默认只改 Markdown 文档。结果汇总、数据集摘要、各种登记表和运行记录里也有路径，但它们是证据或配置，不是文档；确实要跟着改的，用 `--also` 逐个点名。
4. 任何被清单锁定的文件、`run_meta.json`、`config_snapshot.json`、日志、归档、基线与迁移记录都不改。
5. 每次改写都做反向校验：改写前后分别把路径换回旧写法，两者必须相同，否则该文件不动。比较"旧写法"而不是"原文"，文件里已经有新路径时（分几趟改写，或者手写时引用了新位置）校验依然成立。
6. 原来直接位于仓库根的文件或目录（交付包、一次性脚本）名前没有目录，**不改写**。带日期的记录里引用它们，说的是当时运行或上传的东西，保持原文。
7. 引用以 `/`、`\` 或更长的名字开头或结尾时不算引用：Windows 风格的 `D:\…\results\…` 保持原样，一个目录也不会误伤名字以它开头的另一个目录。

被锁定的文件里出现的旧路径不改，用 `resolve` 查它现在在哪。

**合并不会搬动不入库的文件。** `git mv` 和 `git merge` 只处理被跟踪的文件，未跟踪或被忽略的文件（adapter、`.pth`、`.mimosa/`）会留在旧目录。`leftovers` 按文件夹列出它们和各自的目标路径，只读；映射表里已有的文件不算在内，因为合并后索引在新位置持有它们。可以先用 `--root` 指向尚未合并的另一个检出目录预览。步骤见《08 同步 runbook》。

机械替换分不清"指向某个文件的引用"和"路径名本身就是所记事实的句子"（例如"某日决定把工作区设在 X"）。后者的日期与事实会因替换而对不上，需要人工恢复原文，并在迁移记录里登记。

规范见 [`docs/platform/03_数据与结果存储规范.md`](../docs/platform/03_数据与结果存储规范.md) 与 [`docs/platform/04_文档体系规范.md`](../docs/platform/04_文档体系规范.md)。
