#!/usr/bin/env python3
"""Validate research-agent artifacts under a workspace root.

Supports multiple workspaces:
    python scripts/validate_research_artifacts.py --root research
    python scripts/validate_research_artifacts.py --root research_safeplan

Checks schema, claim/evidence links, experiment attribution, paper matrix,
decision log, agents, manuscript forbidden wording (context-aware), manifest
integrity, and run_meta provenance consistency.  Read-only; exits 1 on errors.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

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

# Phrases that must not appear in manuscript prose for each workspace.
# Context-aware: an occurrence is allowed when its sentence carries a limiting
# marker (e.g. "不能声称 oracle-free" is a legitimate boundary statement).
FORBIDDEN_EXTRAS: dict[str, list[str]] = {
    "research": [
        "Q4 悬崖",
        "Q4 稳定伤 z 约 5pp",
        "3D phase-aware 优于 baseline",
        "3v3 六机已验证",
        "实机飞行",
        "完全可复现",
        "SOTA",
        "优于现有方法",
    ],
    "research_safeplan": [
        "oracle-free",
        "加兜底就 unsafe=0",
        "hybrid_safety 可单独部署",
        "hybrid_safety 可部署",
        "hybrid_oracle recovery 显著",
        "hybrid_oracle 显著",
        "v0.4 已证明自然语言泛化",
        "自然语言泛化",
        "98.13% 可直接对比 76.38%",
        "v0.4 unsafe=0 是严格口径",
        "3v3 已验证",
        "3v3 可作主实验",
        "3 seeds × 200 eval",
        "零捕获事件",
        "字段对任务必要",
        "任务本质上需要这些字段",
        "所有 adapter 均存在相同依赖",
        "实机飞行",
        "完全可复现",
        "SOTA",
    ],
}

# Manuscript globs scanned for forbidden wording (README/outline are planning
# artifacts that legitimately quote forbidden phrases in "禁用写法" tables).
MANUSCRIPT_GLOBS: dict[str, list[str]] = {
    "research": [],
    "research_safeplan": ["methods_*.md", "experiments_*.md"],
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


def validate_experiments(root: Path, claim_ids: set[str], errors, warnings, check_manifests: bool):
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
            validate_manifest(d, errors, warnings)
        for m in metas:
            validate_run_meta(m, errors, warnings)
    return ids


def validate_manifest(dir_path: Path, errors, warnings):
    man = dir_path / "MANIFEST.sha256"
    if not man.exists():
        warnings.append(f"no MANIFEST.sha256 in {dir_path.relative_to(ROOT)}")
        return
    try:
        proc = subprocess.run(
            ["sha256sum", "-c", "MANIFEST.sha256"],
            cwd=dir_path,
            capture_output=True,
            timeout=180,
        )
    except Exception as exc:  # noqa: BLE001
        warnings.append(f"manifest check failed in {dir_path.relative_to(ROOT)}: {exc}")
        return
    # Decode bytes with fallback: sha256sum output may contain non-ASCII file
    # names that don't decode under the console's default code page (e.g. GBK).
    # Success/failure is judged by returncode only; decoded text is for logging.
    raw = proc.stdout or b""
    try:
        out_text = raw.decode("utf-8")
    except UnicodeDecodeError:
        out_text = raw.decode("utf-8", errors="replace")
    if proc.returncode != 0:
        failed = [l for l in out_text.splitlines() if "FAILED" in l]
        errors.append(
            f"manifest verify failed in {dir_path.relative_to(ROOT)} "
            f"(rc={proc.returncode}): {failed[:3] if failed else out_text.strip()[:200]}"
        )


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
    papers = json.loads(KB_PAPERS.read_text(encoding="utf-8"))
    paper_ids = {p["id"] for p in papers.get("papers", [])}
    with m2.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row.get("claim_id") not in claim_ids:
                errors.append(f"paper matrix: unknown claim {row.get('claim_id')}")
            if row.get("paper_id") not in paper_ids:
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


def validate_manuscript(root_name: str, root: Path, forbidden: list[str], errors, warnings):
    files: list[Path] = []
    for glob in MANUSCRIPT_GLOBS.get(root_name, []):
        files.extend(sorted((root / "manuscript").glob(glob)))
    phrases = [p for p in dict.fromkeys(forbidden + FORBIDDEN_EXTRAS.get(root_name, [])) if p]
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
    args = parser.parse_args()

    root = ROOT / args.root
    if not root.is_dir():
        fail(f"workspace not found: {root}")
        return 1

    errors: list[str] = []
    warnings: list[str] = []

    claims, claim_forbidden = validate_claims(root, errors, warnings)
    claim_ids = {c.get("id") for c in claims.get("claims", [])} if claims else set()
    evidence_ids = validate_ledger(root, claim_ids, errors, warnings)
    if claims:
        validate_claims_evidence_links(claims, evidence_ids, errors)
    exp_ids = validate_experiments(root, claim_ids, errors, warnings, not args.no_manifest)
    validate_matrices(root, claim_ids, evidence_ids, errors, warnings)
    validate_decisions(root, errors)
    agent_names = validate_agents(errors)
    validate_manuscript(args.root, root, claim_forbidden, errors, warnings)

    print(
        f"root={args.root} | claims: {len(claim_ids)} | evidence: {len(evidence_ids)} | "
        f"experiments: {len(exp_ids)} | agents: {len(agent_names)}"
    )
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
