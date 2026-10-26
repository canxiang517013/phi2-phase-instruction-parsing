#!/usr/bin/env python3
"""Print late-phase consultation/effect counts for a results dir."""
from __future__ import annotations

import glob
import json
import sys


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: python check_late.py <results_dir>")
    root = sys.argv[1].rstrip("/\\")
    files = sorted(glob.glob(f"{root}/phase_aware_seed*/llm_calls.jsonl"))
    if not files:
        raise SystemExit(f"No llm_calls.jsonl under {root}")
    total_calls = total_applied = 0
    for path in files:
        rows = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
        late = [r for r in rows if r.get("monitor_phase") == "late"]
        late_applied = sum(len(r.get("applied_updates") or []) for r in late)
        all_applied = sum(len(r.get("applied_updates") or []) for r in rows)
        total_calls += len(rows)
        total_applied += all_applied
        seed = path.split("_seed")[-1].split("/")[0].split("\\")[0]
        print(
            f"seed {seed}: calls={len(rows)} applied={all_applied} | "
            f"late_calls={len(late)} late_applied={late_applied}"
        )
    print(f"TOTAL: calls={total_calls} applied={total_applied}")


if __name__ == "__main__":
    main()
