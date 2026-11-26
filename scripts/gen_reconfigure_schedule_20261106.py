#!/usr/bin/env python3
"""Generate the 2026-11-06 RECONFIGURE-only P0-4 schedule.

Collects the archived RECONFIGURE commands from results/p04_sim_A/schedules.json
and groups them five per episode to reduce takeoff count while preserving the
original user/phase/expected triplets.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="results/p04_sim_A/schedules.json")
    parser.add_argument("--out", default="results/p04_reconfigure_20261106/schedules.json")
    parser.add_argument("--group-size", type=int, default=5)
    args = parser.parse_args()

    source = ROOT / args.source
    out = ROOT / args.out
    data = json.loads(source.read_text(encoding="utf-8"))
    commands = [
        cmd
        for episode in data["episodes"]
        for cmd in episode["commands"]
        if cmd.get("category") == "RECONFIGURE"
    ]
    if not commands:
        raise SystemExit("No RECONFIGURE commands found in source schedule")

    episodes = [
        {"episode": new_index, "commands": commands[start : start + args.group_size]}
        for new_index, start in enumerate(range(0, len(commands), args.group_size))
    ]
    payload = {
        "seed": 20261106,
        "source_schedule": str(source.relative_to(ROOT)),
        "selection_rule": "all archived RECONFIGURE commands, original order",
        "episodes": episodes,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"commands={len(commands)} episodes={len(episodes)} wrote={out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
