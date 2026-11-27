#!/usr/bin/env python3
"""Validate research-agent artifacts under a workspace root.

Supports multiple workspaces:
    python scripts/validate_research_artifacts.py --root research
    python scripts/validate_research_artifacts.py --root projects/safeplan_uav/research

A workspace may carry a workspace.json next to its README.  It names the
registry its claims and evidence belong to (so a workspace keeps its identity
when its directory moves), lists manifests that must be checked in addition to
the ones the experiment ledger points at, and holds the forbidden wording and
the manuscript globs of this workspace.

Checks schema, claim/evidence links, experiment attribution, paper matrix,
decision log, agents, manuscript forbidden wording (context-aware), manifest
integrity, and run_meta provenance consistency.  Read-only; exits 1 on errors.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
KB_PAPERS = ROOT / "knowledge_base" / "data" / "papers.json"
AGENT_DIR = ROOT / ".zcode" / "agents"

CLAIM_STATUS = {"proposed", "supported", "boundary", "retracted", "archived"}
EV_STATUS = {"current", "retracted", "pending"}
SUPPORTS = {"yes", "no", "partial"}
STRENGTH = {"strong", "medium", "weak"}
EV_TYPES = {"experiment", "result", "doc", "paper"}
AGENT_COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
REQUIRED_AGENTS = {
    "research-orchestrator",
    "lit-scout",
    "paper-reader",
    "experiment-auditor",
    "writer-reviewer",
    "archivist",
}

# Manifest verification has two explicit levels:
#   full       - every entry must exist and match its SHA-256 (default, strict)
#   repository - Git-archived entries must match; entries listed in the
#                declaration file may be absent from a clean checkout and are
#                reported as EXTERNAL_MISSING instead of ERROR.
MANIFEST_DECLARATIONS = ROOT / "configs" / "manifest_external_assets.json"
REPO_TOP_DIRS = {
    "archive", "configs", "datasets", "docs", "evaluation", "knowledge_base",
    "projects", "research", "results", "scripts", "src", "tests",
}
MANIFEST_LINE_RE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$")
_DECL_CACHE: dict[str, list[str]] | None = None
_TRACKED_CACHE: set[str] | None = None

# Phrases that must not appear in manuscript prose, and the manuscript files
# scanned for them, come from the workspace's own workspace.json.  The AST
# workspace (research/) has none yet, so its lists are kept here.
# Context-aware: an occurrence is allowed when its sentence carries a limiting
# marker (e.g. "不能声称 oracle-free" is a legitimate boundary statement).
# README/outline are planning artifacts that legitimately quote forbidden
# phrases in "禁用写法" tables, hence the globs.
WORKSPACE_DEFAULTS: dict[str, dict[str, list[str]]] = {
    "research": {
        "forbidden_extras": [
            "Q4 悬崖",
            "Q4 稳定伤 z 约 5pp",
            "3D phase-aware 优于 baseline",
            "3v3 六机已验证",
            "实机飞行",
            "完全可复现",
            "SOTA",
            "优于现有方法",
        ],
        "manuscript_globs": [],
    },
}

LIMITING_MARKERS = [
    "不能", "不得", "不是", "不等于", "不可", "不外推", "不再",
    "禁止", "禁写", "禁用", "避免",
    "只是", "仅为", "仅限", "仅支持", "仅覆盖", "仅作",
    "而非", "而不是", "没有", "未触发", "未实现", "缺少", "缺口",
    "boundary", "限制", "限定", "负对照",
    "not ", "only", "cannot", "must not", "no longer", "forbidden",
]


def fail(msg: str) -> None:
    print("ERROR:", msg)


def check_path(rel: str) -> bool:
    if not rel:
        return True
    if rel.startswith(("http://", "https://", "doi:", "zotero:")):
        return True
    return (ROOT / rel).exists()


def snippet_of(text: str, pos: int) -> str:
    """Return a window around pos for limiting-context judgement."""
    start = max(0, pos - 160)
    end = min(len(text), pos + 120)
    return text[start:end]


def is_limiting_context(snippet: str) -> bool:
    low = snippet.lower()
    return any(m in snippet or m in low for m in LIMITING_MARKERS)


def validate_claims(root: Path, errors: list[str], warnings: list[str]):
    path = root / "brief" / "claims.json"
    if not path.exists():
        errors.append(f"missing artifact: {path.relative_to(ROOT)}")
        return {}, []
    claims = json.loads(path.read_text(encoding="utf-8"))
    ids: set[str] = set()
    forbidden: list[str] = []
    for c in claims.get("claims", []):
        cid = c.get("id")
        if not cid:
            errors.append("claim without id")
            continue
        if cid in ids:
            errors.append(f"duplicate claim id: {cid}")
        ids.add(cid)
        for k in ("title", "status", "statement", "falsifier", "evidence_ids"):
            if not c.get(k):
                errors.append(f"{cid}: missing {k}")
        if c.get("status") not in CLAIM_STATUS:
            errors.append(f"{cid}: bad status {c.get('status')}")
        if c.get("status") == "supported" and len(c.get("evidence_ids", [])) < 2:
            warnings.append(f"{cid}: supported but <2 evidence ids")
        forbidden.extend(c.get("forbidden_wording", []))
    return claims, forbidden


def validate_ledger(root: Path, claim_ids: set[str], errors: list[str], warnings: list[str]):
    path = root / "evidence" / "evidence_ledger.jsonl"
    if not path.exists():
        errors.append(f"missing artifact: {path.relative_to(ROOT)}")
        return set()
    ids: set[str] = set()
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"ledger line {i}: invalid JSON ({exc})")
            continue
        eid = row.get("evidence_id")
        if not eid:
            errors.append(f"ledger line {i}: missing evidence_id")
            continue
        if eid in ids:
            errors.append(f"duplicate evidence_id: {eid}")
        ids.add(eid)
        if row.get("claim_id") not in claim_ids:
            errors.append(f"{eid}: unknown claim_id {row.get('claim_id')}")
        for k in ("type", "source", "locator", "value", "status", "supports", "strength"):
            if not row.get(k):
                errors.append(f"{eid}: missing {k}")
        if row.get("status") not in EV_STATUS:
            errors.append(f"{eid}: bad status {row.get('status')}")
        if row.get("supports") not in SUPPORTS:
            errors.append(f"{eid}: bad supports {row.get('supports')}")
        if row.get("strength") not in STRENGTH:
            errors.append(f"{eid}: bad strength {row.get('strength')}")
        if row.get("type") not in EV_TYPES:
            warnings.append(f"{eid}: unusual type {row.get('type')}")
        if not check_path(row.get("source")):
            errors.append(f"{eid}: source path does not exist: {row.get('source')}")
        if not str(row.get("locator", "")).strip():
            errors.append(f"{eid}: empty locator")
        if row.get("nominal_work_date") and not row.get("created_utc"):
            warnings.append(f"{eid}: nominal_work_date set but created_utc missing/approx")
    return ids


def validate_claims_evidence_links(claims, evidence_ids, errors):
    for c in claims.get("claims", []):
        for eid in c.get("evidence_ids", []):
            if eid not in evidence_ids:
                errors.append(f"{c.get('id')}: evidence id not in ledger: {eid}")


def validate_experiments(
    root: Path,
    claim_ids: set[str],
    errors,
    warnings,
    check_manifests: bool,
    manifest_mode: str,
    manifest_reports: list[str],
):
    path = root / "experiments" / "experiments.json"
    if not path.exists():
        errors.append(f"missing artifact: {path.relative_to(ROOT)}")
        return set()
    experiments = json.loads(path.read_text(encoding="utf-8")).get("experiments", [])
    ids = set()
    dirs: list[Path] = []
    metas: list[Path] = []
    for e in experiments:
        eid = e.get("id")
        if not eid:
            errors.append("experiment without id")
            continue
        if eid in ids:
            errors.append(f"duplicate experiment id: {eid}")
        ids.add(eid)
        for cid in e.get("claim_ids", []):
            if cid not in claim_ids:
                errors.append(f"{eid}: unknown claim {cid}")
        if not e.get("status"):
            errors.append(f"{eid}: missing status")
        if e.get("evidence_path"):
            p = ROOT / e["evidence_path"]
            if not p.exists():
                errors.append(f"{eid}: evidence path missing: {e['evidence_path']}")
            elif p.is_dir():
                dirs.append(p)
        if e.get("run_meta"):
            p = ROOT / e["run_meta"]
            if not p.exists():
                errors.append(f"{eid}: run_meta missing: {e['run_meta']}")
            else:
                metas.append(p)
    if check_manifests:
        for d in dirs:
            validate_manifest_file(
                d / "MANIFEST.sha256",
                manifest_mode,
                errors,
                warnings,
                manifest_reports,
                required=False,
            )
        for m in metas:
            validate_run_meta(m, errors, warnings)
    return ids


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_manifest(path: Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        match = MANIFEST_LINE_RE.match(line)
        if not match:
            raise ValueError(f"line {lineno}: cannot parse {line[:120]!r}")
        entries.append((match.group(1).lower(), match.group(2).replace("\\", "/")))
    return entries


def project_root_of(path: Path) -> Path | None:
    """The projects/<name> directory that ``path`` lives in, if any."""
    try:
        parts = path.resolve().relative_to(ROOT).parts
    except ValueError:
        return None
    return ROOT.joinpath(*parts[:2]) if len(parts) > 2 and parts[0] == "projects" else None


def manifest_base(manifest_path: Path, entries: list[tuple[str, str]]) -> Path:
    """Return the directory that manifest entries are relative to.

    Three conventions are in use: a manifest inside a result or evaluation
    directory lists its own files; a cross-directory manifest inside a project
    lists paths from that project's root (a project mirrors the repository
    layout, so these kept their bytes when the SafePlan line moved under
    projects/); a manifest elsewhere lists repository-relative paths.  The
    entries decide: the nearest directory under which they exist wins.
    """
    project = project_root_of(manifest_path)
    candidates = [manifest_path.parent, *([project] if project else []), ROOT]
    hits = [sum(1 for _, rel in entries if (base / rel).exists()) for base in candidates]
    if max(hits) == 0:
        first = entries[0][1].lstrip("./")
        if first.split("/", 1)[0] in REPO_TOP_DIRS:
            return project or ROOT
        return manifest_path.parent
    return candidates[hits.index(max(hits))]


def matches_patterns(rel: str, patterns: list[str]) -> bool:
    rel_path = PurePosixPath(rel)
    return any(rel_path.match(pat) for pat in patterns)


def load_manifest_declarations(warnings: list[str]) -> dict[str, list[str]]:
    global _DECL_CACHE
    if _DECL_CACHE is not None:
        return _DECL_CACHE
    if not MANIFEST_DECLARATIONS.exists():
        warnings.append(
            f"no external-asset declaration file: {MANIFEST_DECLARATIONS.relative_to(ROOT)}"
        )
        _DECL_CACHE = {}
        return _DECL_CACHE
    try:
        data = json.loads(MANIFEST_DECLARATIONS.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        warnings.append(f"invalid external-asset declaration file: {exc}")
        _DECL_CACHE = {}
        return _DECL_CACHE
    declarations: dict[str, list[str]] = {}
    for key, patterns in (data.get("manifests") or {}).items():
        rel_key = str(key).replace("\\", "/").strip("/")
        if not isinstance(patterns, list) or not all(isinstance(p, str) for p in patterns):
            warnings.append(f"external declaration for {rel_key}: patterns must be a list of strings")
            continue
        if not (ROOT / rel_key).exists():
            warnings.append(f"external declaration key has no manifest: {rel_key}")
        declarations[rel_key] = [p.replace("\\", "/") for p in patterns]
    _DECL_CACHE = declarations
    return declarations


def git_tracked_files() -> set[str] | None:
    global _TRACKED_CACHE
    if _TRACKED_CACHE is not None:
        return _TRACKED_CACHE
    try:
        proc = subprocess.run(
            ["git", "-c", "core.quotepath=false", "ls-files", "-z"],
            cwd=ROOT,
            capture_output=True,
            timeout=120,
        )
    except Exception:  # noqa: BLE001
        return None
    if proc.returncode != 0:
        return None
    _TRACKED_CACHE = {
        p for p in proc.stdout.decode("utf-8", errors="replace").split("\0") if p
    }
    return _TRACKED_CACHE


def validate_manifest_file(
    manifest_path: Path,
    mode: str,
    errors: list[str],
    warnings: list[str],
    reports: list[str],
    required: bool = True,
) -> None:
    try:
        rel_manifest = manifest_path.relative_to(ROOT).as_posix()
    except ValueError:
        rel_manifest = str(manifest_path)
    if not manifest_path.exists():
        message = f"missing MANIFEST: {rel_manifest}"
        (errors if required else warnings).append(message)
        return
    try:
        entries = parse_manifest(manifest_path)
    except ValueError as exc:
        errors.append(f"{rel_manifest}: invalid manifest ({exc})")
        return
    if not entries:
        errors.append(f"{rel_manifest}: manifest has no entries")
        return

    base = manifest_base(manifest_path, entries)
    project = project_root_of(manifest_path)
    base_name = "repo" if base == ROOT else "project" if project and base == project else "dir"
    declarations = load_manifest_declarations(warnings)
    patterns = declarations.get(rel_manifest, [])
    tracked = git_tracked_files() if mode == "repository" else None
    if tracked is not None and rel_manifest not in tracked:
        warnings.append(f"{rel_manifest}: manifest file is not Git-tracked")

    matched = external_missing = missing_undeclared = mismatched = untracked_present = 0
    for digest, entry in entries:
        entry_path = PurePosixPath(entry)
        if entry_path.is_absolute() or ".." in entry_path.parts:
            errors.append(f"{rel_manifest}: unsafe manifest path: {entry}")
            continue
        file_path = (base / entry).resolve()
        try:
            rel_root = file_path.relative_to(ROOT).as_posix()
        except ValueError:
            errors.append(f"{rel_manifest}: entry escapes repo root: {entry}")
            continue
        declared_external = matches_patterns(entry, patterns)
        if file_path.is_dir():
            mismatched += 1
            errors.append(f"{rel_manifest}: entry is a directory, not a file: {entry}")
        elif file_path.exists():
            actual = sha256_file(file_path)
            if actual != digest:
                mismatched += 1
                errors.append(
                    f"{rel_manifest}: hash mismatch for {entry}: "
                    f"expected {digest[:12]}..., got {actual[:12]}..."
                )
            else:
                matched += 1
            if (
                mode == "repository"
                and tracked is not None
                and rel_root not in tracked
                and not declared_external
            ):
                untracked_present += 1
        elif mode == "repository" and declared_external:
            external_missing += 1
        else:
            missing_undeclared += 1
            errors.append(f"{rel_manifest}: missing manifest entry: {entry}")

    if untracked_present:
        warnings.append(
            f"{rel_manifest}: {untracked_present} manifest entry/entries present "
            f"but not Git-tracked and not declared external"
        )
    if patterns and not any(matches_patterns(entry, patterns) for _, entry in entries):
        warnings.append(f"{rel_manifest}: external declaration matches no manifest entry (stale?)")
    if mode == "repository" and external_missing:
        warnings.append(
            f"EXTERNAL_MISSING {rel_manifest}: {external_missing} declared external "
            f"asset(s) absent from this checkout (patterns: {', '.join(patterns)})"
        )
    reports.append(
        f"{rel_manifest} [{mode}] base={base_name} "
        f"entries={len(entries)} matched={matched} "
        f"external_missing={external_missing} missing={missing_undeclared} "
        f"mismatch={mismatched} untracked_present={untracked_present}"
    )


def load_workspace(root: Path, warnings: list[str]) -> dict:
    """Read <root>/workspace.json; absent or malformed means no overrides."""
    path = root / "workspace.json"
    if not path.is_file():
        if root.parent.name == "projects":
            warnings.append(
                f"no workspace.json in {root.relative_to(ROOT).as_posix()}: "
                "registry key and extra manifests are unknown"
            )
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        warnings.append(f"workspace.json is not valid JSON: {exc}")
        return {}
    return data if isinstance(data, dict) else {}


def validate_extra_manifests(
    root: Path,
    mode: str,
    errors: list[str],
    warnings: list[str],
    reports: list[str],
    extra_manifests: list[str],
) -> None:
    for rel in extra_manifests:
        validate_manifest_file(ROOT / rel, mode, errors, warnings, reports, required=True)



def validate_run_meta(path: Path, errors, warnings):
    rel = path.relative_to(ROOT)
    try:
        meta = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"{rel}: invalid JSON ({exc})")
        return
    missing: list[str] = list(meta.get("missing_metadata", []))
    git = meta.get("git") or {}
    if not git.get("commit"):
        if not any("git" in m for m in missing):
            errors.append(f"{rel}: no git commit and not declared missing")
    if git.get("dirty") and not any("diff" in m for m in missing):
        warnings.append(f"{rel}: dirty tree without diff patch in missing_metadata")
    created = meta.get("created_utc")
    if not created and not any("created_utc" in m for m in missing):
        errors.append(f"{rel}: created_utc missing and not declared missing")
    env = meta.get("environment") or {}
    has_versions = bool(env.get("torch") or env.get("versions") or env.get("python"))
    if not has_versions and not any("version" in m.lower() for m in missing):
        warnings.append(f"{rel}: no package versions and not declared missing")
    if env.get("verified") is True and not has_versions:
        errors.append(f"{rel}: environment verified=true but versions absent (provenance conflict)")
    if env.get("verified") is False:
        warnings.append(f"{rel}: environment versions unverified (provenance limitation)")


def validate_matrices(root: Path, claim_ids, evidence_ids, errors, warnings):
    m1 = root / "analysis" / "claim_evidence_matrix.csv"
    if not m1.exists():
        errors.append(f"missing artifact: {m1.relative_to(ROOT)}")
    else:
        with m1.open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                if row.get("claim_id") not in claim_ids:
                    errors.append(f"matrix: unknown claim {row.get('claim_id')}")
                if row.get("evidence_id") not in evidence_ids:
                    errors.append(f"matrix: unknown evidence {row.get('evidence_id')}")
                if row.get("supports") not in SUPPORTS:
                    errors.append(f"matrix: bad supports {row.get('supports')}")

    m2 = root / "analysis" / "claim_paper_matrix.csv"
    if not m2.exists():
        errors.append(f"missing artifact: {m2.relative_to(ROOT)}")
        return
    paper_ids: set[str] | None = None
    if not KB_PAPERS.exists():
        # knowledge_base/ is not part of the Git baseline; a clean checkout
        # must still be able to validate everything else.  Degrade explicitly.
        warnings.append(
            f"paper matrix paper-ID check skipped: missing {KB_PAPERS.relative_to(ROOT)}"
        )
    else:
        try:
            papers = json.loads(KB_PAPERS.read_text(encoding="utf-8"))
            paper_ids = {p["id"] for p in papers.get("papers", [])}
        except (json.JSONDecodeError, KeyError, TypeError) as exc:
            warnings.append(f"paper matrix paper-ID check skipped: invalid papers.json ({exc})")
    with m2.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("claim_id") not in claim_ids:
                errors.append(f"paper matrix: unknown claim {row.get('claim_id')}")
            if paper_ids is not None and row.get("paper_id") not in paper_ids:
                warnings.append(f"paper matrix: paper not in papers.json: {row.get('paper_id')}")


def validate_decisions(root: Path, errors):
    path = root / "brief" / "decisions.md"
    if not path.exists():
        errors.append(f"missing artifact: {path.relative_to(ROOT)}")
        return
    text = path.read_text(encoding="utf-8")
    if not ("ADR-" in text or "SP-ADR" in text):
        errors.append("decisions.md has no ADR entry")


def validate_agents(errors):
    names = set()
    files = sorted(AGENT_DIR.glob("*.md")) if AGENT_DIR.exists() else []
    if not files:
        errors.append("no agent definitions under .zcode/agents")
        return names
    for p in files:
        text = p.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
        if not m:
            errors.append(f"agent {p.name}: missing frontmatter")
            continue
        fm: dict[str, str] = {}
        for line in m.group(1).splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip()
        name = fm.get("name", "")
        if not name or not fm.get("description"):
            errors.append(f"agent {p.name}: missing name/description")
        if name != p.stem:
            errors.append(f"agent {p.name}: name '{name}' != filename")
        if fm.get("color") not in AGENT_COLORS:
            errors.append(f"agent {p.name}: bad color {fm.get('color')}")
        tools = fm.get("tools", "")
        if not (tools.startswith("[") and tools.endswith("]") and tools[1:-1].strip()):
            errors.append(f"agent {p.name}: tools must be a non-empty inline list")
        if name in names:
            errors.append(f"duplicate agent name: {name}")
        names.add(name)
    missing = REQUIRED_AGENTS - names
    if missing:
        errors.append(f"missing required agents: {', '.join(sorted(missing))}")
    return names


def string_list(workspace: dict, field: str, errors: list[str]) -> list[str] | None:
    """A workspace.json field that must be a list of non-empty strings; None when absent."""
    value = workspace.get(field)
    if value is None:
        return None
    if not isinstance(value, list) or not all(isinstance(x, str) and x for x in value):
        errors.append(f"workspace.json: {field} must be a list of non-empty strings")
        return []
    return value


def validate_manuscript(
    root: Path,
    globs: list[str],
    forbidden: list[str],
    extras: list[str],
    errors: list[str],
    warnings: list[str],
) -> None:
    files: list[Path] = []
    for pattern in globs:
        files.extend(sorted((root / "manuscript").glob(pattern)))
    phrases = [p for p in dict.fromkeys(forbidden + extras) if p]
    for p in files:
        text = p.read_text(encoding="utf-8")
        for phrase in phrases:
            start = 0
            while True:
                pos = text.find(phrase, start)
                if pos == -1:
                    break
                window = snippet_of(text, pos)
                if not is_limiting_context(window):
                    errors.append(
                        f"{p.relative_to(ROOT)}: forbidden wording without limiting context: "
                        f"'{phrase}' near: {window[:80]!r}"
                    )
                else:
                    warnings.append(
                        f"{p.relative_to(ROOT)}: forbidden phrase in limiting context (allowed): "
                        f"'{phrase}'"
                    )
                start = pos + len(phrase)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="research", help="workspace dir name under repo root")
    parser.add_argument("--no-manifest", action="store_true", help="skip sha256 manifest checks")
    parser.add_argument(
        "--manifest-mode",
        choices=["full", "repository"],
        default="full",
        help=(
            "full (default): every MANIFEST entry must exist and hash-match; "
            "repository: verify Git-archived entries and report declared external "
            "assets as EXTERNAL_MISSING"
        ),
    )
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    manifest_reports: list[str] = []

    root = ROOT / args.root
    if not root.is_dir():
        fail(f"workspace not found: {root}")
        return 1
    workspace = load_workspace(root, warnings)
    root_name = str(workspace.get("registry_key") or args.root)
    extra_manifests = workspace.get("extra_manifests") or []
    if not isinstance(extra_manifests, list) or not all(isinstance(x, str) for x in extra_manifests):
        errors.append("workspace.json: extra_manifests must be a list of strings")
        extra_manifests = []
    defaults = WORKSPACE_DEFAULTS.get(root_name, {})
    forbidden_extras = string_list(workspace, "forbidden_extras", errors)
    manuscript_globs = string_list(workspace, "manuscript_globs", errors)
    forbidden_extras = defaults["forbidden_extras"] if forbidden_extras is None else forbidden_extras
    manuscript_globs = defaults["manuscript_globs"] if manuscript_globs is None else manuscript_globs

    claims, claim_forbidden = validate_claims(root, errors, warnings)
    claim_ids = {c.get("id") for c in claims.get("claims", [])} if claims else set()
    evidence_ids = validate_ledger(root, claim_ids, errors, warnings)
    if claims:
        validate_claims_evidence_links(claims, evidence_ids, errors)
    exp_ids = validate_experiments(
        root,
        claim_ids,
        errors,
        warnings,
        not args.no_manifest,
        args.manifest_mode,
        manifest_reports,
    )
    if not args.no_manifest:
        validate_extra_manifests(root, args.manifest_mode, errors, warnings, manifest_reports, extra_manifests)
    validate_matrices(root, claim_ids, evidence_ids, errors, warnings)
    validate_decisions(root, errors)
    agent_names = validate_agents(errors)
    validate_manuscript(root, manuscript_globs, claim_forbidden, forbidden_extras, errors, warnings)

    key_note = "" if root_name == args.root else f" | registry={root_name}"
    print(
        f"root={args.root}{key_note} | claims: {len(claim_ids)} | evidence: {len(evidence_ids)} | "
        f"experiments: {len(exp_ids)} | agents: {len(agent_names)}"
    )
    for report in manifest_reports:
        print("MANIFEST:", report)
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        fail(e)
    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"OK: {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
