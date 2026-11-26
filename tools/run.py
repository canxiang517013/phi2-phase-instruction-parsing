#!/usr/bin/env python3
"""Run a project script with the repository root importable.

Experiment scripts resolve their inputs from ``Path(__file__).resolve().
parents[1]`` and import shared code as ``from src.common ...``.  Once a
project lives under ``projects/<name>/``, that root is the project
directory, so the repository root must be on ``sys.path`` for the
namespace packages ``src`` and ``scripts`` to resolve.  The script itself
is executed unchanged, which keeps hash-recorded scripts byte-identical.

Usage:
    python tools/run.py <project> <script> [args...]
    python tools/run.py safeplan_uav scripts/run_repair_pilot_a_v03_pipeline_20261118.py --help
"""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    project = REPO_ROOT / "projects" / argv[0]
    script = project / argv[1]
    if not project.is_dir():
        print(f"unknown project: {argv[0]} (expected under {REPO_ROOT / 'projects'})", file=sys.stderr)
        return 2
    if not script.is_file():
        print(f"script not found: {script}", file=sys.stderr)
        return 2
    sys.path[:0] = [str(REPO_ROOT), str(project)]
    sys.argv = [str(script), *argv[2:]]
    runpy.run_path(str(script), run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
