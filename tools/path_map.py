#!/usr/bin/env python3
"""Move tracked files with a reversible path map and prove nothing else changed.

A move spec is a JSON list of {"from": ..., "to": ..., "include": [...]} entries.
"from"/"to" are repository-relative paths of a file or a directory; "include"
holds optional fnmatch patterns applied to the entries directly under "from"
for partial moves.  The workflow:

    plan           expand the spec into a per-file map (path_map.json) and report
    apply          git mv every mapped file (whole directories in one step)
    rewrite        replace old paths by new paths in Markdown prose
    verify         against the baseline commit: every tracked file is
                   byte-identical, on the allowlist of hand-edited files, or
                   changed by paths the map explains and nothing else
    attrs-save     record the line-ending attribute of every mapped file
    attrs-check    compare those attributes after the move, restore any that drifted
    map-attributes carry the .gitattributes rules of the mapped files to their new paths
    resolve        print where an old path lives now
    leftovers      list the untracked and ignored files still at the old paths

Rewriting is limited to Markdown on purpose.  Result summaries, dataset
summaries, registries and run records hold paths too, but they are evidence
or configuration rather than documentation; pass the ones that must follow
the move explicitly with ``rewrite --also``.  Immutable artifacts (anything
listed in a MANIFEST, run_meta.json, config_snapshot.json, logs, the archive,
the baseline and migration records) are never rewritten: a stale path inside
them is resolved through the map instead:

    python tools/path_map.py resolve <map.json> results/foo/summary.json

A citation starts and ends at a path boundary, so a unit is rewritten inside
``<unit>/x.json`` but not inside a longer name that merely starts like it,
nor inside a Windows-style path (``D:\\...\\<unit>``), which stays as written.
An edit is accepted only when it leaves the text unchanged in old-path form.

Usage:
    python tools/path_map.py plan --spec moves.json --out path_map.json
    python tools/path_map.py attrs-save path_map.json --out attrs.json
    python tools/path_map.py apply path_map.json [--dry-run]
    python tools/path_map.py rewrite path_map.json [--dry-run] [--also <file> ...]
    python tools/path_map.py verify path_map.json --baseline <commit> [--allowlist hand_edited.json]
    python tools/path_map.py attrs-check path_map.json --baseline attrs.json [--write-attributes]
    python tools/path_map.py map-attributes path_map.json [--dry-run]
    python tools/path_map.py resolve path_map.json <old path>
    python tools/path_map.py leftovers path_map.json [--root <another checkout>] [--verbose]
"""
from __future__ import annotations

import argparse
import collections
import fnmatch
import functools
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_RE = re.compile(r"(?i)manifest.*\.sha256$")
LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")
# rewriting is limited to prose on purpose: result summaries, dataset summaries
# and run records also hold paths, but they are evidence, not documentation.
# Registries and configs are passed explicitly with --also.
REWRITE_SUFFIXES = {".md"}
IMMUTABLE_NAMES = {"run_meta.json", "config_snapshot.json", ".gitattributes", ".gitignore"}
# records that quote pre-move paths on purpose: the archive, agent definitions,
# baseline and migration records
IMMUTABLE_PREFIXES = ("archive/", ".zcode/", "docs/overview/baseline/", "docs/overview/migrations/")
# a citation starts and ends at a path boundary; neither side may continue the
# name.  A backslash counts as a separator too, so a Windows-style path
# (D:\...\results\...) is left as written instead of ending up with mixed ones.
BEFORE = re.compile(rb"[A-Za-z0-9_.\-/\\]")
AFTER = re.compile(rb"[A-Za-z0-9_.\-\\]")


def git(*args: str, stdin: bytes | None = None) -> bytes:
    proc = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotepath=false", *args],
                          cwd=REPO_ROOT, input=stdin, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace"))
    return proc.stdout


def tracked() -> list[str]:
    return [p for p in git("ls-files", "-z").decode("utf-8").split("\0") if p]


def index_blobs(paths: list[str]) -> dict[str, str]:
    out = {}
    for start in range(0, len(paths), 200):
        chunk = git("ls-files", "-s", "-z", "--", *paths[start:start + 200]).decode("utf-8")
        for entry in chunk.split("\0"):
            if entry:
                meta, path = entry.split("\t", 1)
                out[path] = meta.split()[1]
    return out


def manifest_bound() -> set[str]:
    """Every path listed by a standard two-column manifest, plus the manifests."""
    bound: set[str] = set()
    files = tracked()
    for rel in files:
        if not MANIFEST_RE.search(PurePosixPath(rel).name):
            continue
        bound.add(rel)
        text = (REPO_ROOT / rel).read_text(encoding="utf-8", errors="replace")
        entries = [(m.group(1), m.group(2).replace("\\", "/"))
                   for m in (LINE_RE.match(line) for line in text.splitlines()) if m]
        if not entries:
            continue
        # entries are relative to the manifest's directory, to the project root
        # for a cross-directory manifest inside projects/<name>/, or to the
        # repository root; the nearest directory under which they exist wins
        parts = rel.split("/")
        bases = [str(PurePosixPath(rel).parent) + "/"]
        if len(parts) > 3 and parts[0] == "projects":
            bases.append("/".join(parts[:2]) + "/")
        bases.append("")
        hits = [sum((REPO_ROOT / (base + entry)).exists() for _, entry in entries) for base in bases]
        base = bases[hits.index(max(hits))] if max(hits) else bases[0]
        for _, entry in entries:
            bound.add((base + entry.lstrip("./")).rstrip("/"))
    return bound


def expand(spec: list[dict]) -> dict[str, str]:
    """Return {old: new} for every tracked file selected by the spec."""
    files = tracked()
    mapping: dict[str, str] = {}
    for move in spec:
        src, dst = move["from"].rstrip("/"), move["to"].rstrip("/")
        patterns = move.get("include")
        if patterns:
            # patterns are matched against the entry directly under "from", so a
            # matched directory moves whole; git only lists files, so the entry
            # name is the first path component below the prefix
            prefix = src + "/"
            below = {f[len(prefix):].split("/")[0] for f in files if f.startswith(prefix)}
            chosen_names = {name for name in below if any(fnmatch.fnmatch(name, p) for p in patterns)}
            chosen = [f for f in files if f.startswith(prefix) and f[len(prefix):].split("/")[0] in chosen_names]
        else:
            chosen = [f for f in files if f == src or f.startswith(src + "/")]
        for old in chosen:
            new = dst + old[len(src):]
            if old in mapping and mapping[old] != new:
                raise SystemExit(f"conflicting moves for {old}: {mapping[old]} vs {new}")
            mapping[old] = new
    return dict(sorted(mapping.items()))


def move_units(mapping: dict[str, str]) -> list[tuple[str, str]]:
    """Largest directories that move as a whole (structure preserved), plus the
    single files that do not belong to such a directory.  Together they cover
    every mapped file exactly once."""
    files = tracked()
    under: dict[str, list[str]] = collections.defaultdict(list)
    for path in files:
        parts = path.split("/")
        for depth in range(1, len(parts)):
            under["/".join(parts[:depth])].append(path)

    @functools.lru_cache(maxsize=None)
    def destination(unit: str) -> str | None:
        members = under.get(unit, [unit])
        if not all(m in mapping for m in members):
            return None
        targets = {mapping[m][:len(mapping[m]) - (len(m) - len(unit))] for m in members}
        return targets.pop() if len(targets) == 1 else None

    units: dict[str, str] = {}
    for old in mapping:
        parts = old.split("/")
        for depth in range(1, len(parts) + 1):
            unit = "/".join(parts[:depth])
            target = destination(unit)
            if target is not None:
                units[unit] = target
                break
    return sorted(units.items(), key=lambda kv: -len(kv[0]))


def cmd_plan(args: argparse.Namespace) -> int:
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    mapping = expand(spec)
    units = move_units(mapping)
    present = {p.relative_to(REPO_ROOT).as_posix() for p in REPO_ROOT.rglob("*")}
    clashes = sorted({n for n in mapping.values() if n in present and n not in mapping})
    doc = {"schema": 1, "spec": spec, "files": mapping, "prefixes": units}
    Path(args.out).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
                              encoding="utf-8", newline="\n")
    print(f"mapped files={len(mapping)} move units={len(units)} destination clashes={len(clashes)}")
    for old, new in units:
        print(f"  {old}  ->  {new}")
    for clash in clashes[:20]:
        print(f"  CLASH {clash}")
    return 1 if clashes else 0


def cmd_apply(args: argparse.Namespace) -> int:
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    for old, new in doc["prefixes"]:
        if args.dry_run:
            print(f"git mv {old} {new}")
            continue
        (REPO_ROOT / new).parent.mkdir(parents=True, exist_ok=True)
        git("mv", "--", old, new)
    if args.dry_run:
        return 0
    left = [old for old in doc["files"] if (REPO_ROOT / old).exists()]
    missing = [new for new in doc["files"].values() if not (REPO_ROOT / new).exists()]
    print(f"applied; old paths still present={len(left)} new paths missing={len(missing)}")
    for path in (left + missing)[:20]:
        print(f"  {path}")
    return 1 if left or missing else 0


def mutable(extra: list[str]) -> list[str]:
    bound = manifest_bound()
    return [f for f in tracked()
            if f in extra or (
                PurePosixPath(f).suffix in REWRITE_SUFFIXES
                and PurePosixPath(f).name not in IMMUTABLE_NAMES
                and not f.startswith(IMMUTABLE_PREFIXES)
                and f not in bound)]


def substitute(data: bytes, rules: list[tuple[bytes, bytes]]) -> bytes:
    out, pos = bytearray(), 0
    while True:
        best = None
        for old, new in rules:
            hit = data.find(old, pos)
            if hit != -1 and (best is None or hit < best[0] or (hit == best[0] and len(old) > len(best[1]))):
                best = (hit, old, new)
        if best is None:
            out += data[pos:]
            return bytes(out)
        hit, old, new = best
        before = data[hit - 1:hit]
        after = data[hit + len(old):hit + len(old) + 1]
        if (before and BEFORE.match(before)) or (after and AFTER.match(after)):
            out += data[pos:hit + len(old)]
            pos = hit + len(old)
            continue
        out += data[pos:hit] + new
        pos = hit + len(old)


def rewrite_rules(doc: dict) -> list[tuple[bytes, bytes]]:
    """(old, new) pairs for every move unit and every single mapped file."""
    # a unit is rewritten as a bare name that must not continue into a longer
    # one, so "unit" and "unit/anything" both follow.  A rule with a trailing
    # slash would be rejected in substitute(): the boundary check there reads
    # the first letter of the next component as the name going on.
    units = dict(doc["prefixes"])
    rules = [(o.encode("utf-8"), n.encode("utf-8")) for o, n in doc["prefixes"]]
    rules += [(o.encode("utf-8"), n.encode("utf-8")) for o, n in doc["files"].items() if o not in units]
    # a path that was only archived is quoted in dated records as what was run
    # or shipped at the time (scp, unzip); those records stay as written
    return [(o, n) for o, n in rules if not n.startswith(b"archive/")]


def old_form(data: bytes, rules: list[tuple[bytes, bytes]]) -> bytes:
    """The text with every mapped path put back where it was before the move."""
    return substitute(data, [(n, o) for o, n in rules])


def cmd_rewrite(args: argparse.Namespace) -> int:
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    forward = rewrite_rules(doc)
    changed = 0
    for rel in mutable(args.also or []):
        path = REPO_ROOT / rel
        original = path.read_bytes()
        data = substitute(original, forward)
        if data == original:
            continue
        # the edit must not change what the file looks like in old form.
        # Comparing that form on both sides (instead of demanding the old form
        # back) keeps the check valid for a file that already holds new paths
        # from an earlier pass.
        if old_form(data, forward) != old_form(original, forward):
            print(f"  NOT REVERSIBLE, left untouched: {rel}")
            continue
        changed += 1
        print(f"  {'would rewrite' if args.dry_run else 'rewrote'} {rel}")
        if not args.dry_run:
            path.write_bytes(data)
    print(f"{'would rewrite' if args.dry_run else 'rewrote'} files={changed}")
    return 0


def tree_blobs(commit: str) -> dict[str, str]:
    out = {}
    for entry in git("ls-tree", "-r", "-z", commit).decode("utf-8").split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            out[path] = meta.split()[2]
    return out


def blob(oid: str) -> bytes:
    return git("cat-file", "blob", oid)


def cmd_verify(args: argparse.Namespace) -> int:
    """Compare the index with the baseline commit, tracked file by tracked file.

    A file the baseline already held must be byte-identical, be on the
    allowlist of files edited by hand, or differ from its baseline text only
    by paths the map explains, which means both texts are identical once put
    back in old form."""
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    allow = set(json.loads(Path(args.allowlist).read_text(encoding="utf-8"))) if args.allowlist else set()
    old_blobs = tree_blobs(args.baseline)
    to_old = {n: o for o, n in doc["files"].items()}
    rules = rewrite_rules(doc)
    new_blobs = index_blobs(tracked())
    same = rewritten = hand = added = problems = 0
    for new in sorted(set(new_blobs) | set(to_old)):
        if new not in new_blobs:
            if new in to_old:
                print(f"  MISSING {new}")
                problems += 1
            continue
        old = to_old.get(new, new)
        if old not in old_blobs:
            added += 1
        elif new_blobs[new] == old_blobs[old]:
            same += 1
        elif new in allow:
            hand += 1
        elif old_form(blob(new_blobs[new]), rules) == old_form(blob(old_blobs[old]), rules):
            rewritten += 1
        else:
            print(f"  UNEXPLAINED CHANGE {old}" + (f" -> {new}" if new != old else ""))
            problems += 1
    print(f"compared with {args.baseline}: byte-identical={same} rewritten (paths only)={rewritten} "
          f"hand-edited={hand} added={added} problems={problems}")
    return 1 if problems else 0


def cmd_resolve(args: argparse.Namespace) -> int:
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    target = args.path.rstrip("/")
    for old, new in doc["prefixes"]:
        if target == old or target.startswith(old + "/"):
            print(new + target[len(old):])
            return 0
    for old, new in doc["files"].items():
        if target == old:
            print(new)
            return 0
    print("(not moved)")
    return 1


def cmd_leftovers(args: argparse.Namespace) -> int:
    """List files still sitting at the old paths of a move that the move does
    not track: untracked or ignored files.  git mv and git merge never carry
    them along, so once a move lands they have to be moved by hand.  Files the
    move does track are left out: after the merge the index holds them at the
    new path and the old copy is merely redundant."""
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    root = Path(args.root).resolve() if args.root else REPO_ROOT
    listing = subprocess.run(["git", "--no-optional-locks", "-c", "core.quotepath=false", "ls-files", "-z"],
                             cwd=root, capture_output=True, check=True).stdout.decode("utf-8")
    tracked_now = {p for p in listing.split("\0") if p}
    mapped = doc["files"]
    total = tracked_elsewhere = clashes = 0
    for old, new in doc["prefixes"]:
        source = root / old
        if not source.exists():
            continue
        on_disk = [source] if source.is_file() else sorted(p for p in source.rglob("*") if p.is_file())
        folders: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
        for path in on_disk:
            rel = path.relative_to(root).as_posix()
            if rel in tracked_now:
                continue
            if rel in mapped:
                tracked_elsewhere += 1
                continue
            folders[str(PurePosixPath(rel).parent)].append((rel, new + rel[len(old):]))
        for folder, items in sorted(folders.items()):
            print(f"{folder}/  ({len(items)} file(s))  ->  {str(PurePosixPath(items[0][1]).parent)}/")
            for rel, target in items:
                if args.verbose or (root / target).exists():
                    note = "  ALREADY EXISTS AT THE NEW PATH" if (root / target).exists() else ""
                    print(f"    {rel}{note}")
                    clashes += bool(note)
            total += len(items)
    print(f"left-over files at old paths: {total} (already present at the new path: {clashes}); "
          f"old copies of files the move tracks: {tracked_elsewhere}")
    return 0


def attributes(paths: list[str]) -> dict[str, tuple[str, str]]:
    """Effective (text, eol) attribute values, as git check-attr reports them."""
    out: dict[str, tuple[str, str]] = {}
    for start in range(0, len(paths), 200):
        chunk = git("check-attr", "-z", "--stdin", "text", "eol",
                    stdin=("\0".join(paths[start:start + 200]) + "\0").encode("utf-8")).decode("utf-8")
        fields = chunk.split("\0")
        for i in range(0, len(fields) - 2, 3):
            text, eol = out.get(fields[i], ("unspecified", "unspecified"))
            if fields[i + 1] == "text":
                text = fields[i + 2]
            else:
                eol = fields[i + 2]
            out[fields[i]] = (text, eol)
    return out


def rule_for(path: str, text: str, eol: str) -> str:
    """A .gitattributes line that reproduces one effective attribute pair."""
    if text == "unset":
        return f"{path} -text"
    if text == "set":
        return f"{path} text eol={eol}" if eol in ("crlf", "lf") else f"{path} text"
    return f"{path} !text !eol"


def cmd_attrs_save(args: argparse.Namespace) -> int:
    """Record the line-ending attributes of every mapped file before the move.

    Attributes live in .gitattributes, not in the file, so a path change can
    alter how a file is checked out while its blob stays identical."""
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    attrs = attributes(list(doc["files"]))
    Path(args.out).write_text(json.dumps(attrs, ensure_ascii=False, indent=1) + "\n",
                              encoding="utf-8", newline="\n")
    explicit = sum(1 for pair in attrs.values() if pair != ("unspecified", "unspecified"))
    print(f"saved attributes for {len(attrs)} files ({explicit} with explicit text/eol)")
    return 0


def cmd_attrs_check(args: argparse.Namespace) -> int:
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    before = {k: tuple(v) for k, v in json.loads(Path(args.baseline).read_text(encoding="utf-8")).items()}
    mapping = doc["files"]

    def drifted() -> dict[str, tuple[str, str]]:
        now = attributes(list(mapping.values()))
        return {new: before[old] for old, new in mapping.items()
                if old in before and now.get(new) != before[old]}

    bad = drifted()
    print(f"checked={len(mapping)} attribute-drift={len(bad)}")
    for new in sorted(bad)[:20]:
        print(f"  {new}: want {bad[new]}")
    if bad and args.write_attributes:
        target = REPO_ROOT / ".gitattributes"
        existing = target.read_text(encoding="utf-8")
        present = {line.strip() for line in existing.splitlines()}
        rules = [rule_for(new, *bad[new]) for new in sorted(bad)]
        rules = [rule for rule in rules if rule not in present]
        if rules:
            note = "# ---- line-ending attributes restored after a path_map move (tools/path_map.py) ----"
            target.write_text(existing.rstrip("\n") + "\n" + note + "\n" + "\n".join(rules) + "\n",
                              encoding="utf-8", newline="\n")
        print(f"appended {len(rules)} attribute rule(s); remaining attribute-drift={len(drifted())}")
        return 1 if drifted() else 0
    return 1 if bad else 0


def cmd_map_attributes(args: argparse.Namespace) -> int:
    """Carry the path of every .gitattributes rule along with the move.

    A rule is rewritten only when every file it matches is mapped and the
    rewrite comes out the same for all of them.  Global rules and rules that
    match a mixture of moved and unmoved files are left alone and reported."""
    doc = json.loads(Path(args.map).read_text(encoding="utf-8"))
    mapping = doc["files"]
    unmoved = [p for p in tracked() if p not in mapping.values()]
    target = REPO_ROOT / ".gitattributes"
    out: list[str] = []
    changed: list[tuple[str, str]] = []
    kept: list[str] = []
    for line in target.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            out.append(line)
            continue
        pattern = stripped.split()[0]
        new = None
        if "*" not in pattern:
            new = mapping.get(pattern)
            if new is None:
                new = next((dest + pattern[len(old):] for old, dest in doc["prefixes"]
                            if pattern.startswith(old + "/")), None)
        elif pattern.index("*") > 0:
            head = pattern[:pattern.index("*")]
            moved = [old for old in mapping if fnmatch.fnmatchcase(old, pattern)]
            stays = [p for p in unmoved if fnmatch.fnmatchcase(p, pattern)]
            heads = {mapping[old][:len(mapping[old]) - len(old) + len(head)] for old in moved}
            if moved and not stays and len(heads) == 1:
                new = heads.pop() + pattern[len(head):]
        if new is None:
            kept.append(pattern)
            out.append(line)
        else:
            changed.append((pattern, new))
            out.append(line.replace(pattern, new, 1))
    for old, new in changed:
        print(f"  {old}  ->  {new}")
    print(f"rules rewritten={len(changed)} left unchanged={len(kept)}")
    if not args.dry_run:
        target.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan")
    plan.add_argument("--spec", required=True)
    plan.add_argument("--out", required=True)
    apply_ = sub.add_parser("apply")
    apply_.add_argument("map")
    apply_.add_argument("--dry-run", action="store_true")
    rewrite = sub.add_parser("rewrite")
    rewrite.add_argument("map")
    rewrite.add_argument("--dry-run", action="store_true")
    rewrite.add_argument("--also", action="append", help="extra file to rewrite despite the suffix rules")
    verify = sub.add_parser("verify")
    verify.add_argument("map")
    verify.add_argument("--baseline", required=True, help="commit holding the pre-move tree")
    verify.add_argument("--allowlist")
    resolve = sub.add_parser("resolve")
    resolve.add_argument("map")
    resolve.add_argument("path")
    attrs_save = sub.add_parser("attrs-save", help="record line-ending attributes before the move")
    attrs_save.add_argument("map")
    attrs_save.add_argument("--out", required=True)
    attrs_check = sub.add_parser("attrs-check", help="compare line-ending attributes after the move")
    attrs_check.add_argument("map")
    attrs_check.add_argument("--baseline", required=True)
    attrs_check.add_argument("--write-attributes", action="store_true")
    map_attributes = sub.add_parser("map-attributes", help="carry .gitattributes rules along")
    map_attributes.add_argument("map")
    map_attributes.add_argument("--dry-run", action="store_true")
    leftovers = sub.add_parser("leftovers", help="list untracked files left behind at the old paths")
    leftovers.add_argument("map")
    leftovers.add_argument("--root", help="another checkout to look at (default: this repository)")
    leftovers.add_argument("--verbose", action="store_true", help="name every file")
    args = parser.parse_args()
    return {"plan": cmd_plan, "apply": cmd_apply, "rewrite": cmd_rewrite,
            "verify": cmd_verify, "resolve": cmd_resolve, "leftovers": cmd_leftovers,
            "attrs-save": cmd_attrs_save, "attrs-check": cmd_attrs_check,
            "map-attributes": cmd_map_attributes}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
