#!/usr/bin/env python3
"""Recompute E06 command-level acceptance and paired McNemar from archived logs.

Reads results/p04_sim_A/schedules.json and logs/commander_A_*.jsonl.
Run from the repository root: python knowledge_base/notebooks/p04_replay.py
"""
import glob
import json
import math
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(ROOT, "results", "p04_sim_A")
MODELS = {"A_v5": "v5 Q5", "A_q4": "v5 Q4", "A_qwen": "Qwen Q8"}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n))


def main():
    with open(os.path.join(BASE, "schedules.json"), encoding="utf-8") as fh:
        sched = json.load(fh)["episodes"]
    records = {}
    for prefix, label in MODELS.items():
        by_ep = {}
        for ep in range(20):
            path = os.path.join(BASE, "logs", "commander_%s_e%02d.jsonl" % (prefix, ep))
            if not os.path.exists(path):
                continue
            saf = [r for r in load(path) if r.get("event") == "safety"]
            by_ep[ep] = [bool(r.get("accepted")) for r in saf[:6]]
        records[prefix] = by_ep
        total = sum(len(v) for v in by_ep.values())
        ok = sum(sum(v) for v in by_ep.values())
        print("%s: %d/%d = %.1f%%" % (label, ok, total, 100.0 * ok / max(total, 1)))

    print("\npaired McNemar (episode, command index):")
    keys = list(MODELS)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = keys[i], keys[j]
            both = aonly = bonly = neither = 0
            for ep in range(20):
                xa = records[a].get(ep, [])
                xb = records[b].get(ep, [])
                for k in range(min(len(xa), len(xb))):
                    if xa[k] and xb[k]:
                        both += 1
                    elif xa[k]:
                        aonly += 1
                    elif xb[k]:
                        bonly += 1
                    else:
                        neither += 1
            print("%s vs %s: both=%d, A only=%d, B only=%d, both reject=%d, p=%.3g" % (
                MODELS[a], MODELS[b], both, aonly, bonly, neither, mcnemar(aonly, bonly)))

    print("\nper-category (accepted / recorded):")
    for prefix, label in MODELS.items():
        cat = Counter()
        for ep in range(20):
            vals = records[prefix].get(ep, [])
            for k, ok in enumerate(vals):
                c = sched[ep]["commands"][k]["category"]
                cat[c + ("|ok" if ok else "|no")] += 1
        cats = sorted({x.split("|")[0] for x in cat})
        print(label, {c: (cat[c + "|ok"], cat[c + "|ok"] + cat[c + "|no"]) for c in cats})


if __name__ == "__main__":
    main()
