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
    python tools/check_doc_links.py --baseline baseline.txt --map path_map.json

``--map`` reads a map written by tools/path_map.py and puts the baseline's
paths through it first, so a dangling reference whose wording merely followed
a move is not reported as new.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

TEXT_SUFFIXES = {".md", ".py", ".sh", ".json", ".yaml", ".yml", ".toml", ".txt", ".csv", ".ini"}
TOP_DIRS = {
    "adapters", "archive", "assets", "configs", "datasets", "docs", "evaluation",
    "experiments", "knowledge_base", "launch", "logs", "projects", "research",
    "results", "scripts", "src", "tests", "tools", ".zcode",
}
# records that quote pre-move paths on purpose: the archive, agent definitions,
# baseline and migration records.  Tests cite made-up paths that running them
# already checks.
SKIP_PREFIXES = ("archive/", ".zcode/", "docs/overview/baseline/", "docs/overview/migrations/", "tests/")
# "...", angle brackets and so on mark an abbreviation or a template, not a path
PLACEHOLDER = re.compile(r"[<>*{}$\\]|\.\.\.|^\.$|\s")
QUOTED = re.compile(r"`([^`\n]+)`")
# a Markdown link with the "!" of an image syntax kept in front, so images can be skipped:
# figures are often not kept in the repository
LINK = re.compile(r"(!?)\[[^\]\n]*\]\(([^)\s]+)\)")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)
LINE_ANCHOR = re.compile(r":\d+(?:[-–]\d+)?$")
_NAMES = "|".join(re.escape(d) for d in sorted(TOP_DIRS))
# a citation is a quoted token that is a path under a top-level directory, or a top-level directory itself
CITATION = re.compile(r"^(?:%s)/[\w.\-/()\u4e00-\u9fff#§]+$|^(?:%s)$" % (_NAMES, _NAMES))
# "docs/01" … "docs/05" are the project's shorthand for docs/0N_实验基座 etc., not files
SHORTHAND = re.compile(r"^docs/0\d$")


def tracked_files(root: Path) -> list[str]:
    out = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotepath=false", "ls-files", "-z"],
                         cwd=root, capture_output=True).stdout.decode("utf-8")
    return [p for p in out.split("\0") if p and Path(p).suffix in TEXT_SUFFIXES
            and not p.startswith(SKIP_PREFIXES)]


def strip_anchor(ref: str) -> str:
    ref = re.split(r"[#§]", ref, maxsplit=1)[0]
    ref = LINE_ANCHOR.sub("", ref)
    return ref.rstrip("/.")


def is_external(token: str) -> bool:
    return bool(SCHEME.match(token)) or token.startswith(("~", "/home", "/mnt", "/tmp", "D:", "F:", "C:"))


def backticked(line: str) -> list[str]:
    """Repository paths in backticks, exactly as written: read from the
    repository root, or from the citing file when they start with ./ or ../"""
    found: list[str] = []
    for token in QUOTED.findall(line):
        token = token.strip()
        if is_external(token) or PLACEHOLDER.search(token):
            continue
        ref = strip_anchor(token)
        if ref.startswith(("./", "../")):
            found.append(ref)
        elif not SHORTHAND.match(ref) and CITATION.match(ref):
            found.append(ref)
    return found


def link_targets(line: str) -> list[str]:
    """Markdown link targets, read the way Markdown reads them: relative to the file"""
    found: list[str] = []
    for image, token in LINK.findall(line):
        token = token.strip()
        if image or not token or token.startswith("#") or is_external(token) or PLACEHOLDER.search(token):
            continue
        ref = strip_anchor(token)
        if ref:
            found.append(ref)
    return found


def relative_to(citing_file: str, ref: str) -> str | None:
    """Repository-relative target of ``ref`` written in ``citing_file``; None when it leaves the repository."""
    folder = citing_file.rsplit("/", 1)[0] if "/" in citing_file else ""
    parts: list[str] = []
    for part in (*folder.split("/"), *ref.split("/")):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)


def resolve(citing_file: str, ref: str) -> str | None:
    """Where a backticked citation points: itself, unless it starts with ./ or ../"""
    return relative_to(citing_file, ref) if ref.startswith(("./", "../")) else ref


def scan(root: Path) -> dict[str, list[tuple[str, int]]]:
    dangling: dict[str, list[tuple[str, int]]] = {}
    for rel in tracked_files(root):
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            for ref in backticked(line):
                target = resolve(rel, ref)
                if target and not (root / target).exists():
                    dangling.setdefault(target, []).append((rel, lineno))
            # link syntax is only meaningful in Markdown; in code "a[i](...)" is a call
            for ref in link_targets(line) if rel.endswith(".md") else ():
                target = relative_to(rel, ref)
                if target and not (root / target).exists():
                    dangling.setdefault(target, []).append((rel, lineno))
    return dangling


def load_path_map(path: str):
    """tools/path_map.py, loaded by location (tools/ is not a package)."""
    spec = importlib.util.spec_from_file_location("path_map", Path(__file__).with_name("path_map.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    rules = module.rewrite_rules(doc)
    return lambda ref: module.substitute(ref.encode("utf-8"), rules).decode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--baseline", help="file written by --save; fail only on new dangling refs")
    parser.add_argument("--map", help="path map applied to the baseline's paths before the comparison")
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
        forward = load_path_map(args.map) if args.map else (lambda ref: ref)
        known = {forward(line.split("\t")[0])
                 for line in Path(args.baseline).read_text(encoding="utf-8").splitlines() if line}
        new = sorted(set(dangling) - known)
        print(f"new dangling references since baseline: {len(new)}")
        for ref in new:
            print(f"  {ref}  <- {dangling[ref][0][0]}:{dangling[ref][0][1]}")
        return 1 if new else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
