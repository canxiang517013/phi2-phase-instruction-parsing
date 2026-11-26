#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Replay archived P0-4 RECONFIGURE outputs through the fixed SafetyLayer.

The archived commander logs contain the model raw output and the old safety
decision.  This script does not call a model or start simulation; it re-runs
the current SafetyLayer on the same raw text and reports before/after reasons.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.safety_layer import SafetyLayer

MODELS = [
    ("v5 Q5", "A_v5"),
    ("v5 Q4", "A_q4"),
    ("Qwen Q8", "A_qwen"),
]


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def parse_target(raw: str):
    try:
        obj = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(obj, dict):
        return None
    target = obj.get("target")
    if not isinstance(target, list) or len(target) != 3:
        return None
    try:
        return [float(v) for v in target]
    except (TypeError, ValueError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", default="results/p04_sim_A")
    parser.add_argument("--out-csv", default="evaluation/reconfigure_shadow_replay_20261106.csv")
    parser.add_argument("--out-md", default="evaluation/reconfigure_shadow_replay_20261106.md")
    args = parser.parse_args()

    base = ROOT / args.results_dir
    schedules = json.loads((base / "schedules.json").read_text(encoding="utf-8"))["episodes"]
    layer = SafetyLayer()
    rows = []

    for label, prefix in MODELS:
        for ep, episode in enumerate(schedules):
            path = base / "logs" / f"commander_{prefix}_e{ep:02d}.jsonl"
            if not path.exists():
                continue
            events = load_jsonl(path)
            slm = [r for r in events if r.get("event") == "slm_raw"]
            old_safety = [r for r in events if r.get("event") == "safety"]
            for i, command in enumerate(episode["commands"]):
                if command["category"] != "RECONFIGURE":
                    continue
                if i >= len(slm) or i >= len(old_safety):
                    continue
                raw = str(slm[i].get("raw") or "")
                old = old_safety[i]
                accepted_new, _action, reason_new = layer.check(
                    raw, command["user"], command["phase"]
                )
                target = parse_target(raw)
                rows.append(
                    {
                        "model": label,
                        "episode": ep,
                        "command_index": i,
                        "item_id": command["item_id"],
                        "user": command["user"],
                        "phase": command["phase"],
                        "raw": raw,
                        "old_accepted": bool(old.get("accepted")),
                        "old_reason": str(old.get("reason") or ""),
                        "new_accepted": bool(accepted_new),
                        "new_reason": reason_new,
                        "target": json.dumps(target, ensure_ascii=False) if target else "",
                        "target_is_contract": target == [15.0, 15.0, 8.0],
                        "latency_ms": slm[i].get("latency_ms"),
                    }
                )

    out_csv = ROOT / args.out_csv
    with out_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# RECONFIGURE shadow replay (2026-11-06)",
        "",
        "Input: archived 2026-10-29 P0-4 commander logs; no model or simulator was called.",
        "",
        "| model | n | old accepted | new accepted | contract target |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, _ in MODELS:
        sub = [r for r in rows if r["model"] == label]
        lines.append(
            f"| {label} | {len(sub)} | {sum(r['old_accepted'] for r in sub)} | "
            f"{sum(r['new_accepted'] for r in sub)} | "
            f"{sum(r['target_is_contract'] for r in sub)} |"
        )
    lines.extend(["", "## Old rejection reasons", "", "| model | reason | count |", "|---|---|---:|"])
    for label, _ in MODELS:
        counts = Counter(
            r["old_reason"] for r in rows if r["model"] == label and not r["old_accepted"]
        )
        for reason, count in counts.most_common():
            lines.append(f"| {label} | `{reason}` | {count} |")
    lines.extend(["", "## New rejection reasons", "", "| model | reason | count |", "|---|---|---:|"])
    for label, _ in MODELS:
        counts = Counter(
            r["new_reason"] for r in rows if r["model"] == label and not r["new_accepted"]
        )
        for reason, count in counts.most_common():
            lines.append(f"| {label} | `{reason}` | {count} |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The contract fix must make correct `(15,15,8)` outputs acceptable. These archived",
            "model outputs may still be rejected for model-level errors such as",
            "`phase-target-mismatch`, schema failures, or fabricated numbers; that is not a",
            "SafetyLayer contract failure.",
            "",
        ]
    )
    out_md = ROOT / args.out_md
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out_csv.relative_to(ROOT)}")
    print(f"wrote {out_md.relative_to(ROOT)}")
    print(f"records={len(rows)}")


if __name__ == "__main__":
    main()
