#!/usr/bin/env python3
"""Audit experiment C (2026-11-25): re-validate ASSIGNMENT_REPAIR v2 on v0.3.

v1 (11/26) kept only the first assignment per uav and reported 28/32 "executable".
v2 removes only exact duplicate entries and rejects one-uav-many-targets
conflicts.  This script re-runs the capability check on all v0.3 assignment rows
(train + heldout) with v2 and compares with the frozen judge's gold.

Read-only on frozen inputs.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evaluation" / "audit_week_20261125" / "assignment_repair_v2"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("ar", ROOT / "src" / "common" / "assignment_repair.py")
    ar = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ar)

    rows = [json.loads(l) for l in (ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl").open(encoding="utf-8") if l.strip()]
    assignments = [r for r in rows if r["source_kind"] == "assignment"]
    res = []
    for r in assignments:
        try:
            parsed = json.loads(r["input"]["raw"])
            payload = parsed.get("assignments", []) if isinstance(parsed, dict) else []
        except json.JSONDecodeError:
            payload = []
        candidate = json.dumps({"operator": "ASSIGNMENT_REPAIR", "corrected_command": {"assignments": payload}},
                               ensure_ascii=False)
        accepted, reason, deduped = ar.check(candidate, r["input"]["user"], r["observable_context"])
        uavs = [a.get("uav") for a in payload]
        targets = [a.get("target") for a in payload]
        exact_dupes = len(payload) - len(ar.dedupe(payload))
        res.append({
            "repair_id": r["repair_id"], "split": r["split"]["split"],
            "gold_operator": r["repair"]["gold_operator"],
            "entries": len(payload), "exact_duplicates": exact_dupes,
            "distinct_uavs": len(set(uavs)), "distinct_targets": len(set(targets)),
            "same_uav_conflict_uavs": len(ar.same_uav_conflicts(ar.dedupe(payload))),
            "v2_accepted": int(accepted), "v2_reason": reason,
        })

    def summary(sub):
        return {
            "rows": len(sub),
            "v2_accepted": sum(x["v2_accepted"] for x in sub),
            "v2_reasons": dict(Counter(x["v2_reason"].split(":")[0] for x in sub)),
            "gold_agreement": sum(1 for x in sub if (not x["v2_accepted"]) == (x["gold_operator"] == "REQUEST_CLARIFICATION")),
            "rows_with_exact_duplicates": sum(1 for x in sub if x["exact_duplicates"] > 0),
            "rows_one_uav_many_targets": sum(1 for x in sub if x["same_uav_conflict_uavs"] > 0),
        }

    rep = {
        "rule": "v2: only exact duplicates removed; one uav with several targets -> reject (needs clarification)",
        "all": summary(res),
        "heldout": summary([x for x in res if x["split"] == "heldout"]),
        "train": summary([x for x in res if x["split"] == "train"]),
    }
    with (OUT / "assignment_repair_v2.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(res[0].keys()))
        w.writeheader()
        w.writerows(res)
    (OUT / "summary.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8", newline="\n")
    man = []
    for name in ("assignment_repair_v2.csv", "summary.json"):
        man.append(f"{hashlib.sha256((OUT / name).read_bytes()).hexdigest()}  {name}")
    (OUT / "MANIFEST.sha256").write_bytes(("\n".join(man) + "\n").encode("utf-8"))
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
