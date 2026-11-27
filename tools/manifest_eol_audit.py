#!/usr/bin/env python3
"""Audit line endings of every file listed by a SHA-256 manifest.

A manifest entry verifies only when the checked-out bytes equal the hashed
bytes.  ``core.autocrlf`` rewrites text files on checkout, so hash-bound
paths need explicit ``.gitattributes`` rules.  Each hashed file falls in
one class, judged against the digest recorded in the manifest (never against
the working bytes alone, which a previous checkout may already have rewritten):

  a  index blob is the hashed bytes             -> ``-text``
  b  hashed bytes are CRLF, index blob is LF    -> ``text eol=crlf``
  x  tracked, working bytes are hashed but differ from the blob -> stage under ``-text``
  ?  untracked, working bytes are hashed        -> stage under ``-text``
  bin binary; Git never converts it             -> no rule needed
  m  hashed bytes have mixed line endings       -> no rule reproduces it
  u  neither blob nor working bytes match the digest
  g  ignored by .gitignore                      -> invisible to Git, fix the ignore rule

Read-only by default.  ``--write-attributes`` appends the missing rules to
``.gitattributes``; ``--verify`` re-hashes the working files.

Usage:
    python tools/manifest_eol_audit.py --root . [--verify] [--write-attributes]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import re
import subprocess
import sys
from pathlib import Path

LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")
THREE_COL_RE = re.compile(r"^([0-9a-fA-F]{64})\s+(?:(\d+)\s+(.+?)|(.+?)\s+(\d+))\s*$")
BINARY_SUFFIXES = {".gz", ".zip", ".npz", ".png", ".pth", ".pt", ".safetensors",
                   ".docx", ".pptx", ".pdf", ".bin", ".sqlite", ".woff", ".ttf"}
TOP_DIRS = {
    "adapters", "archive", "assets", "configs", "datasets", "docs", "evaluation",
    "experiments", "knowledge_base", "launch", "logs", "projects", "research",
    "results", "scripts", "src", "tests", "tools",
}


def git(root: Path, *args: str, stdin: bytes | None = None) -> bytes:
    proc = subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.quotepath=false", *args],
        cwd=root, input=stdin, capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout


def index_blobs(root: Path, paths: list[str]) -> dict[str, bytes | None]:
    """Return index bytes for each path; None when the path is not tracked."""
    stdin = "".join(f":{p}\n" for p in paths).encode("utf-8")
    out = git(root, "cat-file", "--batch", stdin=stdin)
    blobs: dict[str, bytes | None] = {}
    pos = 0
    for path in paths:
        end = out.index(b"\n", pos)
        header = out[pos:end].decode("utf-8")
        pos = end + 1
        if header.endswith(" missing"):
            blobs[path] = None
            continue
        _sha, kind, size = header.rsplit(" ", 2)
        size_int = int(size)
        blobs[path] = out[pos:pos + size_int] if kind == "blob" else None
        pos += size_int + 1
    return blobs


def effective_attrs(root: Path, paths: list[str]) -> dict[str, tuple[str, str]]:
    """Return (text, eol) attribute values, e.g. ('unset', 'unspecified')."""
    stdin = "\0".join(paths).encode("utf-8") + b"\0"
    out = git(root, "check-attr", "-z", "--stdin", "text", "eol", stdin=stdin)
    fields = out.decode("utf-8").split("\0")
    attrs: dict[str, tuple[str, str]] = {}
    for i in range(0, len(fields) - 2, 3):
        path, name, value = fields[i], fields[i + 1], fields[i + 2]
        text, eol = attrs.get(path, ("unspecified", "unspecified"))
        if name == "text":
            text = value
        else:
            eol = value
        attrs[path] = (text, eol)
    return attrs


def git_files(root: Path) -> tuple[set[str], set[str], set[str]]:
    """Return (tracked, untracked, ignored) path sets as Git sees them."""
    def listing(*args: str) -> set[str]:
        return {p for p in git(root, "ls-files", "-z", *args).decode("utf-8").split("\0") if p}
    return (listing(), listing("--others", "--exclude-standard"),
            listing("--others", "--ignored", "--exclude-standard"))


def find_manifests(root: Path, visible: set[str]) -> list[Path]:
    return sorted(root / p for p in visible if p.endswith(".sha256"))


def ignore_rules(root: Path, paths: list[str]) -> dict[str, str]:
    """Return the .gitignore rule that matches each path, if any.  check-ignore
    exits 1 when nothing is ignored, which is not an error here."""
    if not paths:
        return {}
    proc = subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.quotepath=false", "check-ignore",
         "-z", "-v", "--stdin"],
        cwd=root, input=("\0".join(paths) + "\0").encode("utf-8"), capture_output=True,
    )
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    fields = proc.stdout.decode("utf-8").split("\0")
    rules: dict[str, str] = {}
    for i in range(0, len(fields) - 3, 4):
        rules[fields[i + 3]] = f"{fields[i]}:{fields[i + 1]} ({fields[i + 2]})"
    return rules


def manifest_base(root: Path, manifest: Path, entries: list[tuple[str, str]]) -> tuple[Path, str]:
    """Return the directory that manifest entries are relative to, and its name.

    A manifest inside a result directory lists its own files; a cross-directory
    manifest inside a project lists paths from that project's root; the rest
    are repository-relative.  The entries decide: the nearest directory under
    which they exist wins."""
    candidates: list[tuple[Path, str]] = [(manifest.parent, "dir")]
    parts = manifest.relative_to(root).parts
    if len(parts) > 3 and parts[0] == "projects":
        candidates.append((root / parts[0] / parts[1], "project"))
    candidates.append((root, "repo"))
    hits = [sum(1 for _, rel in entries if (base / rel).exists()) for base, _ in candidates]
    if max(hits) == 0:
        first = entries[0][1].lstrip("./")
        return (root, "repo") if first.split("/", 1)[0] in TOP_DIRS else (manifest.parent, "dir")
    return candidates[hits.index(max(hits))]


def is_binary(work: bytes, path: Path) -> bool:
    return path.suffix.lower() in BINARY_SUFFIXES or b"\0" in work[:8000]


def classify(work: bytes, blob: bytes | None, digest: str, path: Path) -> str:
    if is_binary(work, path):
        return "bin"
    if blob is not None and hashlib.sha256(blob).hexdigest() == digest:
        return "a"
    if blob is None:
        return "?"
    work_ok = hashlib.sha256(work).hexdigest() == digest
    crlf = work.count(b"\r\n")
    lf = work.count(b"\n") - crlf
    if work_ok and crlf and not lf and blob == work.replace(b"\r\n", b"\n"):
        return "b"
    if work_ok and crlf and lf:
        return "m"
    if work_ok:
        return "x"
    return "u"


def audit(root: Path, verify: bool) -> dict:
    report: dict = {
        "manifests": [], "nonstandard": [], "classes": collections.Counter(), "files": {},
    }
    pending: list[tuple[Path, str, str, dict]] = []
    tracked, untracked, ignored = git_files(root)
    for manifest in find_manifests(root, tracked | untracked):
        entries: list[tuple[str, str]] = []
        nonstandard = False
        for line in manifest.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            match = LINE_RE.match(line)
            if match:
                entries.append((match.group(1).lower(), match.group(2).replace("\\", "/")))
            elif THREE_COL_RE.match(line):
                nonstandard = True
                break
        name = manifest.relative_to(root).as_posix()
        if nonstandard or not entries:
            if nonstandard:
                report["nonstandard"].append(name)
            continue
        base, base_name = manifest_base(root, manifest, entries)
        owner = manifest.parent.relative_to(root).as_posix()
        info = {"manifest": name, "owner": owner, "base": base_name,
                "entries": len(entries), "ok": 0, "mismatch": 0, "missing": 0}
        report["manifests"].append(info)
        for digest, rel in entries:
            path = base / rel
            if not path.is_file():
                info["missing"] += 1
                continue
            posix = path.relative_to(root).as_posix()
            report["files"].setdefault(posix, {"owners": set()})["owners"].add(owner)
            pending.append((path, posix, digest, info))

    paths = sorted(report["files"])
    blobs = index_blobs(root, paths)
    attrs = effective_attrs(root, paths)
    rules = ignore_rules(root, paths)
    for path, posix, digest, info in pending:
        work = path.read_bytes()
        item = report["files"][posix]
        if posix not in tracked and posix not in untracked:
            item["class"] = "g"
            item["rule"] = rules.get(posix, "?")
        else:
            item["class"] = classify(work, blobs.get(posix), digest, path)
        good = hashlib.sha256(work).hexdigest() == digest
        if verify:
            item["verify"] = good
        info["ok" if good else "mismatch"] += 1
    for posix, item in report["files"].items():
        text, eol = attrs.get(posix, ("unspecified", "unspecified"))
        cls = item["class"]
        if cls in {"bin"}:
            item["safe"] = True
        elif cls in {"m", "u", "g"}:
            item["safe"] = False
        elif cls == "b":
            item["safe"] = text == "set" and eol == "crlf"
        else:
            item["safe"] = text == "unset"
        report["classes"][cls] += 1
    return report


def proposed_rules(files: dict) -> tuple[list[str], list[str]]:
    """A directory rule covers an owner whose hashed files all sit below it;
    CRLF-hashed members are then re-listed so their rule wins.  Owners with
    files elsewhere (repo-root-relative manifests) are listed per file."""
    rules: list[str] = []
    unfixable: list[str] = []
    by_owner: dict[str, list[str]] = collections.defaultdict(list)
    for posix, item in sorted(files.items()):
        if item["safe"]:
            continue
        if item["class"] in {"m", "u"}:
            unfixable.append(posix)
        else:
            by_owner[sorted(item["owners"])[0]].append(posix)
    for owner, members in sorted(by_owner.items()):
        below = [f for f in members if f.startswith(owner + "/")]
        if len(below) == len(members):
            rules.append(f"{owner}/** -text")
            rules.extend(f"{f} text eol=crlf" for f in below if files[f]["class"] == "b")
            continue
        for f in members:
            rules.append(f"{f} text eol=crlf" if files[f]["class"] == "b" else f"{f} -text")
    return rules, unfixable


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--verify", action="store_true", help="re-hash working files")
    parser.add_argument("--write-attributes", action="store_true", help="append missing rules")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    report = audit(root, args.verify)

    for info in report["manifests"]:
        print(f"{info['manifest']} base={info['base']} entries={info['entries']} "
              f"ok={info['ok']} mismatch={info['mismatch']} missing={info['missing']}")
    for name in report["nonstandard"]:
        print(f"NONSTANDARD {name}")
    counts = report["classes"]
    unsafe = sorted(p for p, item in report["files"].items() if not item["safe"])
    failed = sorted(p for p, item in report["files"].items() if item.get("verify") is False)
    print(f"hashed files={len(report['files'])} a={counts['a']} b={counts['b']} bin={counts['bin']} "
          f"x={counts['x']} ?={counts['?']} m={counts['m']} u={counts['u']} g={counts['g']} "
          f"not-byte-exact={len(unsafe)} verify-failed={len(failed)}")
    for path in failed[:20]:
        print(f"  VERIFY-FAILED {path}")

    rules, unfixable = proposed_rules(report["files"])
    for path in unfixable:
        reason = ("MIXED-EOL (no rule can reproduce it)" if report["files"][path]["class"] == "m"
                  else "DIGEST-MISMATCH (neither blob nor working bytes)")
        print(f"  {reason} {path}")
    by_rule: dict[str, list[str]] = collections.defaultdict(list)
    for path, item in sorted(report["files"].items()):
        if item["class"] == "g":
            by_rule[item.get("rule", "?")].append(path)
    for rule, members in sorted(by_rule.items()):
        print(f"  IGNORED x{len(members)} by {rule}; e.g. {members[0]}")
    target = root / ".gitattributes"
    existing = target.read_text(encoding="utf-8") if target.exists() else ""
    present = {line.strip() for line in existing.splitlines()}
    total = len(rules)
    rules = [rule for rule in rules if rule not in present]
    if args.write_attributes:
        if rules:
            block = ("\n# ---- byte-exact rules for hash-bound paths "
                     "(tools/manifest_eol_audit.py) ----\n# Class (a) dirs are stored verbatim; class (b) files were hashed with\n"
                     "# CRLF while the blob is canonical LF, so eol=crlf reproduces the\n"
                     "# hashed bytes.  Regenerate instead of editing by hand.\n")
            target.write_text(existing.rstrip("\n") + "\n" + block + "\n".join(rules) + "\n",
                              encoding="utf-8", newline="\n")
        print(f"attributes appended={len(rules)} already-present={total - len(rules)}")
    elif rules:
        print(f"proposed rules={len(rules)} (dry run; pass --write-attributes to apply)")
        for rule in rules[:40]:
            print(f"  {rule}")
        if len(rules) > 40:
            print(f"  ... {len(rules) - 40} more")
    return 1 if unfixable or failed else 0


if __name__ == "__main__":
    sys.exit(main())
