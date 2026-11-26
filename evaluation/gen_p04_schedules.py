#!/usr/bin/env python3
"""Build 20 fixed 6-command schedules for the P0-4 closed-loop experiment.

Each schedule has one item from each phase-200 category plus one basic-240 item.
The same schedules are reused for every model, so command-level comparisons are
paired. Coordinates come from the phase label, exactly as in phase_200.
Output is JSON on stdout (redirect to results/p04_sim_A/schedules.json).
"""
import json
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHASE_CATS = ["ASSEMBLE", "HOLD", "RECON", "RECONFIGURE", "OBSTACLE_AVOID"]
SEED = 20261029


def load(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def phase_of(item):
    text = item.get("system", "")
    if "Phase: " not in text:
        return None
    return text.split("Phase: ", 1)[1].split(".", 1)[0].strip()


def main():
    phase_rows = load(os.path.join(ROOT, "evaluation", "testsets", "phase_200.jsonl"))
    basic_rows = load(os.path.join(ROOT, "evaluation", "testsets", "basic_240.jsonl"))
    rng = np.random.default_rng(SEED)

    pools = {}
    for cat in PHASE_CATS:
        items = [r for r in phase_rows if r["category"] == cat]
        if cat == "RECONFIGURE":
            # SafetyLayer's formation whitelist has no "column"; keep the
            # closed-loop schedule inside the deployed contract.
            items = [r for r in items if "column" not in phase_of(r)]
        order = rng.permutation(len(items))
        pools[cat] = [items[i] for i in order]
        if len(items) < 20:
            raise SystemExit("not enough items for %s: %d" % (cat, len(items)))

    basic_order = rng.permutation(len(basic_rows))
    basic_pool = [basic_rows[i] for i in basic_order]

    episodes = []
    for ep in range(20):
        cmds = []
        for cat in PHASE_CATS:
            item = pools[cat][ep]
            cmds.append({
                "item_id": item["id"],
                "category": cat,
                "phase": phase_of(item),
                "user": item["user"],
                "expected": item["expected"],
            })
        b = basic_pool[ep]
        cmds.append({
            "item_id": b["id"],
            "category": "basic/" + b["category"],
            "phase": "ASSEMBLE@(0,0)",
            "user": b["user"],
            "expected": b["expected"],
        })
        head = cmds[:5]
        order = rng.permutation(5)
        cmds = [head[i] for i in order] + [cmds[5]]
        episodes.append({"episode": ep, "commands": cmds})

    print(json.dumps({"seed": SEED, "episodes": episodes}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
