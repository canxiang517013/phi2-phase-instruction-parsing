#!/usr/bin/env python3
"""Generate the asset inventories referenced by docs/overview/.

Every table is derived from the Git-tracked tree, so it can be regenerated at
any time instead of being maintained by hand:

    tree.md            top-level layout: tracked files, size, last commit
    modules.md         every .py/.sh/.js: size, docstring, local dependencies
    documents.md       every prose document: size, dated-name flag, heading
    data_results.md    dataset/evaluation/result directories and their
                       MANIFEST / run_meta / summary companions

Usage:
    python tools/inventory.py --root . --out docs/overview/inventory
"""
from __future__ import annotations

import argparse
import ast
import collections
import datetime as dt
import os
import re
import sys
from pathlib import Path

CODE_DIRS = {"src", "scripts", "evaluation", "research", "research_safeplan",
             "projects", "tests", "tools", "launch"}
DOC_SUFFIXES = {".md", ".docx", ".pdf", ".pptx", ".txt", ".rst"}
CODE_SUFFIXES = {".py", ".sh", ".js"}
DATA_ROOTS = {"datasets", "evaluation", "results"}
DATE_IN_NAME = re.compile(r"20\d{2}(0\d|1[0-2])[0-3]\d|20\d{2}-(0\d|1[0-2])|20\d{6}_\d{4}")
SUMMARY_NAME = re.compile(r"(?i)(^|/)(summary|README|00_[^/]*说明|analysis_summary)[^/]*\.(md|json)$|结果说明|汇总")
MANIFEST_NAME = re.compile(r"(?i)manifest.*\.sha256$|sha256sums\.txt$")
NOT_DOCS = re.compile(r"(?i)(^|/)(requirements[^/]*\.txt|merges\.txt)$|^adapters/")
BANNER = "<!-- 由 tools/inventory.py 生成，请勿手工编辑；重新生成：python tools/inventory.py -->\n\n"


def git(root: Path, *args: str) -> str:
    import subprocess
    proc = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotepath=false", *args],
                          cwd=root, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout.decode("utf-8", errors="replace")


def last_commit_dates(root: Path) -> dict[str, str]:
    """Newest commit date per path, from one pass over the history."""
    dates: dict[str, str] = {}
    out = git(root, "log", "--date=short", "--format=%x01%ad", "--name-only")
    day = ""
    for line in out.splitlines():
        if line.startswith("\x01"):
            day = line[1:].strip()
        elif line and day and line not in dates:
            dates[line] = day
    return dates


def human(size: int) -> str:
    return f"{size / 1e6:.2f} MB" if size >= 1e6 else f"{size / 1e3:.1f} KB"


def read_head(path: Path, limit: int = 6000) -> str:
    with path.open("rb") as fh:
        return fh.read(limit).decode("utf-8", errors="replace")


def python_info(path: Path, text: str) -> tuple[str, str, list[str]]:
    """Return (docstring, entrypoint flag, local dependencies)."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return "(语法解析失败)", "", []
    doc = (ast.get_docstring(tree) or "").strip().splitlines()
    summary = doc[0].strip() if doc else ""
    deps: list[str] = []
    sibling = {p.stem for p in path.parent.glob("*.py")}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if node.level:
                deps.append("." + ",".join(a.name for a in node.names))
            elif module.split(".")[0] in CODE_DIRS:
                deps.append(module)
            elif module in sibling:
                deps.append(f"(bare){module}")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in CODE_DIRS:
                    deps.append(alias.name)
                elif top in sibling:
                    deps.append(f"(bare){top}")
    flag = "是" if '__name__ == "__main__"' in text or "__name__ == '__main__'" in text else ""
    return summary, flag, sorted(set(deps))


def shell_info(text: str) -> tuple[str, str]:
    lines = text.splitlines()
    note = next((l.strip("# ").strip() for l in lines[1:40] if l.startswith("#") and l.strip("# ").strip()), "")
    return note, ("是" if lines and lines[0].startswith("#!") else "")


def table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    out += ["| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in row) + " |" for row in rows]
    return "\n".join(out) + "\n"


def write(path: Path, title: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(BANNER + f"# {title}\n\n" + body, encoding="utf-8", newline="\n")


def build_tree(root: Path, files: list[Path], dates: dict[str, str]) -> str:
    groups: dict[str, dict] = collections.defaultdict(
        lambda: {"n": 0, "size": 0, "date": "", "readme": False})
    for path in files:
        rel = path.relative_to(root).as_posix()
        key = rel.split("/")[0] if "/" in rel else "(根目录文件)"
        g = groups[key]
        g["n"] += 1
        g["size"] += path.stat().st_size
        g["date"] = max(g["date"], dates.get(rel, ""))
        if "/" in rel and rel.count("/") == 1 and rel.lower().endswith("readme.md"):
            g["readme"] = True
    rows = [[k, str(v["n"]), human(v["size"]), v["date"] or "(未提交)", "有" if v["readme"] else "—"]
            for k, v in sorted(groups.items(), key=lambda kv: (kv[0] == "(根目录文件)", -kv[1]["size"], kv[0]))]
    return table(["顶层条目", "跟踪文件数", "总大小", "最后提交", "README"], rows)


def build_modules(root: Path, files: list[Path]) -> str:
    rows: list[list[str]] = []
    area: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for path in files:
        rel = path.relative_to(root).as_posix()
        if path.suffix not in CODE_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
        if path.suffix == ".py":
            summary, flag, deps = python_info(path, text)
        else:
            summary, flag = shell_info(text)
            deps = []
        rows.append([f"`{rel}`", str(lines), summary[:120], flag, ", ".join(f"`{d}`" for d in deps[:6])
                     + (" …" if len(deps) > 6 else "")])
        parts = rel.split("/")
        key = "/".join(parts[:2]) if len(parts) > 2 else parts[0]
        area[key][0] += 1
        area[key][1] += lines
    summary_rows = [[k, str(v[0]), str(v[1])] for k, v in sorted(area.items(), key=lambda kv: -kv[1][1])]
    return ("## 按区域汇总\n\n" + table(["区域", "文件数", "行数"], summary_rows)
            + "\n## 逐文件\n\n" + table(["文件", "行数", "docstring 首句", "入口", "依赖的本地模块"], rows))


def build_documents(root: Path, files: list[Path], dates: dict[str, str]) -> str:
    rows: list[list[str]] = []
    kinds: dict[str, int] = collections.Counter()
    for path in files:
        rel = path.relative_to(root).as_posix()
        if path.suffix not in DOC_SUFFIXES:
            continue
        head = read_head(path) if path.suffix in {".md", ".txt", ".rst"} else ""
        if NOT_DOCS.search(rel):
            continue
        if "/templates/" in "/" + rel:
            kind = "模板"
        elif SUMMARY_NAME.search(rel):
            kind = "结果汇总"
        else:
            kind = "手写文档"
        kinds[f"{path.suffix} {kind}"] += 1
        title = next((l.lstrip("# ").strip() for l in head.splitlines() if l.startswith("#")), "")
        if not title and head.strip():
            title = head.strip().splitlines()[0].strip()
        dated = "是" if DATE_IN_NAME.search(path.name) else ""
        rows.append([f"`{rel}`", kind, human(path.stat().st_size),
                     str(head.count("\n")) if head else "—", dated, dates.get(rel, ""), title[:90]])
    rows.sort(key=lambda r: r[0])
    kind_rows = [[k, str(v)] for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])]
    return ("## 按类型汇总\n\n" + table(["扩展名 与 类型", "数量"], kind_rows)
            + "\n## 逐文件\n\n"
            + table(["文件", "类型", "大小", "行数", "文件名带日期", "最后提交", "标题/首行"], rows))


def build_data_results(root: Path, files: list[Path], dates: dict[str, str]) -> str:
    dirs: dict[str, dict] = {}
    for path in files:
        rel = path.relative_to(root).as_posix()
        parts = rel.split("/")
        if parts[0] not in DATA_ROOTS or len(parts) < 2:
            continue
        # one row per experiment directory: depth 2, or depth 1 for loose files
        depth = 2 if len(parts) > 2 else 1
        key = "/".join(parts[:depth])
        d = dirs.setdefault(key, {"n": 0, "size": 0, "manifest": False, "run_meta": False,
                                  "summary": False, "date": "", "jsonl": 0})
        d["n"] += 1
        d["size"] += path.stat().st_size
        d["date"] = max(d["date"], dates.get(rel, ""))
        name = parts[-1]
        if MANIFEST_NAME.search(name):
            d["manifest"] = True
        if name == "run_meta.json":
            d["run_meta"] = True
        if SUMMARY_NAME.search(rel) and name.endswith(".md"):
            d["summary"] = True
        if path.suffix == ".jsonl" and len(parts) == depth + 1:
            with path.open("rb") as fh:
                d["jsonl"] += sum(1 for _ in fh)
    rows = [[f"`{k}`", str(v["n"]), human(v["size"]), str(v["jsonl"]) if v["jsonl"] else "—",
             "有" if v["manifest"] else "—", "有" if v["run_meta"] else "—",
             "有" if v["summary"] else "—", v["date"]] for k, v in sorted(dirs.items())]
    return table(["目录", "文件数", "大小", "顶层 jsonl 行数", "MANIFEST", "run_meta", "汇总 md", "最后提交"], rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--out", default="docs/overview/inventory", help="output directory")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    out = root / args.out
    tracked = [p for p in git(root, "ls-files").splitlines() if p]
    files = [root / p for p in tracked if (root / p).is_file()]
    dates = last_commit_dates(root)
    head = git(root, "log", "-1", "--date=short", "--format=%h %ad").strip()
    total = sum(p.stat().st_size for p in files)
    stamp = dt.date.today().isoformat()

    write(out / "tree.md", f"目录结构（生成于 {stamp}，基于提交 `{head}`，跟踪文件 {len(files)} 个，共 {human(total)}）",
          build_tree(root, files, dates))
    write(out / "modules.md", f"代码模块清单（生成于 {stamp}，基于提交 `{head}`）", build_modules(root, files))
    write(out / "documents.md", f"文档清单（生成于 {stamp}，基于提交 `{head}`）", build_documents(root, files, dates))
    write(out / "data_results.md", f"数据与结果目录清单（生成于 {stamp}，基于提交 `{head}`）",
          build_data_results(root, files, dates))
    print(f"tracked files={len(files)} total={human(total)} head={head} -> {args.out}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
