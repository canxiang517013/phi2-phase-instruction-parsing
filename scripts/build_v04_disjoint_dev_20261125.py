#!/usr/bin/env python3
"""Build the v0.4 template-disjoint dev set (2026-11-25).

Selects v0.3-heldout rows whose template_id does NOT appear in the v0.4 train
split (the v0.4 fresh heldout reused only templates that also exist in train,
so a disjoint subset must come from the v0.3 heldout).  Emits fields/nofields
dev files in the exact schema consumed by eval_qwen_ablation_dev_20261120.py.

Read-only on frozen inputs; audits: template overlap 0, exact user/pair
overlap 0 vs v0.4 train, group/session overlap 0.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "scripts" / "build_repair_pilot_a_v04_20261120.py"
V03 = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
V04 = ROOT / "datasets" / "repair_pilot_a_v0.4.jsonl"
OUT_DIR = ROOT / "datasets" / "qwen05b_v04_sft_20261125"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def norm(u: str) -> str:
    return re.sub(r"\s+", " ", u).strip().lower()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spec = importlib.util.spec_from_file_location("v04gen", GEN)
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)

    v03 = [json.loads(l) for l in V03.open(encoding="utf-8") if l.strip()]
    v04 = [json.loads(l) for l in V04.open(encoding="utf-8") if l.strip()]
    train4 = [r for r in v04 if r["split"]["split"] == "train"]
    train_templates = {r["provenance"]["template_id"] for r in train4}
    held3 = [r for r in v03 if r["split"]["split"] == "heldout"]

    disjoint = [r for r in held3 if r["provenance"]["template_id"] not in train_templates]

    # audits
    train_users = {norm(r["input"]["user"]) for r in train4}
    train_pairs = {(norm(r["input"]["user"]), r["input"]["raw"]) for r in train4}
    train_groups = {r["split"]["split_group"] for r in train4}
    train_sessions = {r["session_context"]["session_id"] for r in train4}
    audit = {
        "v04_train_templates": len(train_templates),
        "disjoint_rows": len(disjoint),
        "disjoint_templates": len({r["provenance"]["template_id"] for r in disjoint}),
        "exact_user_conflicts": sum(1 for r in disjoint if norm(r["input"]["user"]) in train_users),
        "exact_pair_conflicts": sum(
            1 for r in disjoint if (norm(r["input"]["user"]), r["input"]["raw"]) in train_pairs
        ),
        "group_conflicts": sum(1 for r in disjoint if r["split"]["split_group"] in train_groups),
        "session_conflicts": sum(
            1 for r in disjoint if r["session_context"]["session_id"] in train_sessions
        ),
        "error_level": dict(
            sorted(dict(__import__("collections").Counter(r["error_level"] for r in disjoint)).items())
        ),
        "gold_operator": dict(
            sorted(dict(__import__("collections").Counter(r["repair"]["gold_operator"] for r in disjoint)).items())
        ),
        "final_eval_exclusion_rows": sum(
            1 for r in disjoint if r["provenance"].get("final_eval_exclusion")
        ),
    }
    bad = [k for k in ("exact_user_conflicts", "exact_pair_conflicts", "group_conflicts", "session_conflicts") if audit[k]]
    if bad:
        print("AUDIT FAILURE:", {k: audit[k] for k in bad})
        return 1

    for include, name in ((True, "fields"), (False, "nofields")):
        path = OUT_DIR / f"dev_v04_disjoint_{name}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in disjoint:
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
                    "prompt": prompt,
                }
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")

    summary = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "v0.4 template-disjoint dev set (no template from v0.4 train)",
        "generator": "scripts/build_repair_pilot_a_v04_20261120.py::prompt_text",
        "audit": audit,
        "files": {
            name: {
                "rows": len(disjoint),
                "sha256": sha((OUT_DIR / f"dev_v04_disjoint_{name}.jsonl").read_bytes()),
            }
            for name in ("fields", "nofields")
        },
    }
    (OUT_DIR / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # CSV audit strip (readable record of the 22 templates)
    with (OUT_DIR / "template_audit.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["template_id", "rows"])
        counter = __import__("collections").Counter(
            r["provenance"]["template_id"] for r in disjoint
        )
        for t, n in sorted(counter.items(), key=lambda x: -x[1]):
            writer.writerow([t, n])

    print(json.dumps(audit, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
