#!/usr/bin/env python3
"""Write a reproducible run_meta.json for an experiment directory.

Usage:
  python scripts/write_run_meta.py --out projects/safeplan_uav/results/foo/run_meta.json \
      --config configs/game_3v3.json --dataset projects/safeplan_uav/datasets/repair_pilot_a_v0.2.1.jsonl \
      --seed 20261112 --note "3v3 smoke" --python -m src.training.train_game_3v3

Paths are taken as written, relative to the current directory; the example
assumes the repository root.

The script records the git commit/dirty state, SHA-256 of input files, the
command line, Python/platform, and the caller-supplied seed/note.  It does not
run the experiment; it is meant to be called at the start of a run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_meta() -> Dict[str, Any]:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=ROOT, text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        )
        return {"commit": commit, "dirty": dirty}
    except (OSError, subprocess.CalledProcessError):
        return {"commit": None, "dirty": None}


def file_meta(path: Optional[str]) -> Optional[Dict[str, str]]:
    if not path:
        return None
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    if not candidate.exists():
        return {"path": str(path), "exists": False, "sha256": None}
    return {
        "path": candidate.relative_to(ROOT).as_posix() if candidate.is_relative_to(ROOT) else str(candidate),
        "exists": True,
        "bytes": str(candidate.stat().st_size),
        "sha256": sha256_file(candidate),
    }


def parse_extra(values: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for item in values:
        key, sep, value = item.partition("=")
        if not sep:
            raise SystemExit(f"--extra expects key=value, got {item!r}")
        out[key] = value
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, help="output run_meta.json path")
    parser.add_argument("--config", default=None)
    parser.add_argument("--dataset", default=None, action="append")
    parser.add_argument("--seed", default=None, type=int)
    parser.add_argument("--note", default="")
    parser.add_argument("--extra", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="command after --")
    args = parser.parse_args()

    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    meta = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "command": command or [sys.executable] + sys.argv,
        "seed": args.seed,
        "note": args.note,
        "config": file_meta(args.config),
        "datasets": [file_meta(item) for item in (args.dataset or [])],
        "python": platform.python_version(),
        "platform": platform.platform(),
        "git": git_meta(),
        "extra": parse_extra(args.extra),
    }
    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
