#!/usr/bin/env python3
"""Find repository paths quoted in tracked text files that no longer exist.

Documents in this repository cite artifacts as backticked paths
(``<顶层目录>/<子路径>``) and as relative Markdown links.  After a
restructure those citations go stale silently; this tool lists the ones
that point nowhere, and with ``--baseline`` fails only on *new* dangling
references so an existing backlog can be cleaned up gradually.

Usage:
    python tools/check_doc_links.py                       # report
    python tools/check_doc_links.py --save baseline.txt   # record current state
    python tools/check_doc_links.py --baseline baseline.txt
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".yaml", ".yml", ".toml", ".txt", ".csv", ".ini"}
TOP_DIRS = {
    "adapters", "archive", "assets", "configs", "datasets", "docs", "evaluation",
    "experiments", "knowledge_base", "launch", "logs", "projects", "research",
    "research_safeplan", "results", "scripts", "src", "tests", "tools", ".zcode",
}
PLACEHOLDER = re.compile(r"[<>*{}$\\]|^\.$|\.\./|\s")
QUOTED = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s]+)\)")
LINE_ANCHOR = re.compile(r":\d+(?:[-–]\d+)?$")
_NAMES = "|".join(re.escape(d) for d in sorted(TOP_DIRS))
# a citation is a quoted token that is a path under a top-level directory, or a top-level directory itself
CITATION = re.compile(r"^(?:%s)/[\w.\-/()\u4e00-\u9fff#§]+$|^(?:%s)$" % (_NAMES, _NAMES))
# "docs/01" … "docs/05" are the project's shorthand for docs/0N_实验基座 etc., not files
SHORTHAND = re.compile(r"^docs/0\d$")


def tracked_files(root: Path) -> list[str]:
    out = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotepath=false", "ls-files", "-z"],
                         cwd=root, capture_output=True).stdout.decode("utf-8")
    return [p for p in out.split("\0") if p and Path(p).suffix in TEXT_SUFFIXES]


def strip_anchor(ref: str) -> str:
    ref = re.split(r"[#§]", ref, maxsplit=1)[0]
    ref = LINE_ANCHOR.sub("", ref)
    return ref.rstrip("/.")


def citations(line: str) -> list[str]:
    found: list[str] = []
    for token in QUOTED.findall(line) + LINK.findall(line):
        token = token.strip().lstrip("./")
        if token.startswith(("http://", "https://", "doi:", "zotero:", "~", "/home", "/mnt", "/tmp",
                             "D:", "F:", "C:", "../")):
            continue
        if PLACEHOLDER.search(token):
            continue
        ref = strip_anchor(token)
        if SHORTHAND.match(ref):
            continue
        if CITATION.match(ref):
            found.append(ref)
    return found


def scan(root: Path) -> dict[str, list[tuple[str, int]]]:
    dangling: dict[str, list[tuple[str, int]]] = {}
    for rel in tracked_files(root):
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for ref in citations(line):
                if not (root / ref).exists():
                    dangling.setdefault(ref, []).append((rel, lineno))
    return dangling


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--baseline", help="file written by --save; fail only on new dangling refs")
    parser.add_argument("--save", help="write the current dangling references to this file")
    parser.add_argument("--verbose", action="store_true", help="print every dangling reference")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    dangling = scan(root)
    total = sum(len(v) for v in dangling.values())
    print(f"dangling references: {len(dangling)} distinct, {total} citations")
    if args.verbose:
        for ref in sorted(dangling):
            where = "; ".join(f"{f}:{n}" for f, n in dangling[ref][:3])
            print(f"  {ref}  <- {where}")
    if args.save:
        Path(args.save).write_text(
            "".join(f"{ref}\t{len(dangling[ref])}\n" for ref in sorted(dangling)), encoding="utf-8", newline="\n")
        print(f"saved baseline to {args.save}")
        return 0
    if args.baseline:
        known = {line.split("\t")[0] for line in Path(args.baseline).read_text(encoding="utf-8").splitlines() if line}
        new = sorted(set(dangling) - known)
        print(f"new dangling references since baseline: {len(new)}")
        for ref in new:
            print(f"  {ref}  <- {dangling[ref][0][0]}:{dangling[ref][0][1]}")
        return 1 if new else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
