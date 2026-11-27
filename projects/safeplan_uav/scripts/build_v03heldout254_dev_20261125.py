#!/usr/bin/env python3
"""Audit (2026-11-25): build v0.3-heldout-254 dev files in the v0.4 prompt format.

Purpose: let the v0.4 adapters (fields vs nofields, 3 seeds) be evaluated on the
same 254 rows that the v0.3 SLM was evaluated on, so that the 11/24 attribution
("RC-A is a training-distribution gap") can be separated from the alternative
("the task_type=repair shortcut field misleads the model").

ID handling matches v0.4 training: task_id / session_id are neutralized the
same way build_repair_pilot_a_v04_20261120.py does for training rows.  (The
11/25 disjoint dev files skipped this step; that inconsistency is recorded in
the audit report.)

Read-only on frozen inputs.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "scripts" / "build_repair_pilot_a_v04_20261120.py"
V03 = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
OUT_DIR = ROOT / "datasets" / "audit_week_20261125"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("v04gen", GEN)
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)

    rows = [json.loads(l) for l in V03.open(encoding="utf-8") if l.strip()]
    heldout = [r for r in rows if r["split"]["split"] == "heldout"]
    assert len(heldout) == 254, len(heldout)
    assert len({r["repair_id"] for r in heldout}) == 254

    frozen = sum(1 for r in heldout if r["provenance"].get("final_eval_exclusion"))
    summary = {
        "rows": len(heldout),
        "final_eval_exclusion_rows": frozen,
        "id_neutralization": "same as v0.4 training rows (T-V04/S-V04)",
        "files": {},
    }
    for include, name in ((True, "fields"), (False, "nofields")):
        path = OUT_DIR / f"dev_v03heldout254_{name}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as fh:
            for src in heldout:
                row = copy.deepcopy(src)
                old_session = row["session_context"].get("session_id")
                row["session_context"]["session_id"] = gen.neutral_id(
                    "S-V04", f"{row['split']['split_group']}:{old_session}"
                )
                row["task_context"]["task_id"] = gen.neutral_id("T-V04", row["repair_id"])
                prompt = gen.prompt_text(row, include)
                if not include and ('"task_type"' in prompt or '"scenario_family"' in prompt):
                    raise RuntimeError(f"field leaked into nofields prompt: {row['repair_id']}")
                item = {
                    "repair_id": row["repair_id"],
                    "split_group": row["split"]["split_group"],
                    "source_kind": row["source_kind"],
                    "error_level": row["error_level"],
                    "task_type": row["task_context"].get("task_type"),
                    "scenario_family": row["session_context"].get("scenario_family"),
                    "leaky_task_type": row["task_context"].get("task_type") in gen.LEAKY_TASK_TYPES,
                    "gold_operator": row["repair"]["gold_operator"],
                    "expected": row["expected"],
                    "user": row["input"].get("user"),
                    "phase_label": row["input"].get("phase_label"),
                    "fleet_ids": row["session_context"].get("fleet_ids"),
                    "final_eval_exclusion": bool(row["provenance"].get("final_eval_exclusion")),
                    "prompt": prompt,
                }
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
        summary["files"][name] = {"rows": len(heldout), "sha256": sha(path.read_bytes())}

    summary["error_level"] = dict(Counter(r["error_level"] for r in heldout))
    summary["gold_operator"] = dict(Counter(r["repair"]["gold_operator"] for r in heldout))
    (OUT_DIR / "dev_v03heldout254_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
