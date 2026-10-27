#!/usr/bin/env python3
"""Summarize the 3-seed x 5-tier quantization matrix.

Discovers files with a fixed glob under evaluation/results_v2/, parses labels
v5_s<seed>-<tier>_<testset>, and prints a Markdown summary to stdout. The caller
redirects stdout to evaluation/quant_3seeds_summary.md. No files are written by
this script.
"""
from __future__ import annotations

import glob
import json
import math
import os
import re
import statistics
from collections import defaultdict
from pathlib import Path

SEEDS = ("20261027", "20261028", "20261029")
TIERS = ("FP16", "Q8_0", "Q6_K", "Q5_K_M", "Q4_K_M")
TESTSETS = ("basic", "phase", "robust")
PATTERN = "evaluation/results_v2/v5_s*_results.jsonl"
NAME_RE = re.compile(r"^v5_s(\d+)-(.+)_(basic|phase|robust)_results\.jsonl$")


def read_rows(path: str) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def main() -> None:
    rows = []
    phase_by_seed_tier: dict[tuple[str, str], dict[str, bool]] = {}
    for path in sorted(glob.glob(PATTERN)):
        m = NAME_RE.match(os.path.basename(path))
        if not m:
            continue
        seed, tier, ts = m.group(1), m.group(2), m.group(3)
        if seed not in SEEDS or tier not in TIERS:
            continue
        data = read_rows(path)
        n = len(data)
        acc = sum(1 for r in data if r.get("correct")) / n if n else 0.0
        schema = sum(1 for r in data if r.get("schema_ok")) / n if n else 0.0
        lat = statistics.mean([r.get("latency_ms", 0.0) for r in data]) if n else 0.0
        rows.append({"seed": seed, "tier": tier, "testset": ts,
                     "n": n, "accuracy": acc, "schema": schema, "latency_ms": lat})
        if ts == "phase":
            phase_by_seed_tier[(seed, tier)] = {
                r["id"]: bool(r.get("correct")) for r in data
            }

    agg = defaultdict(list)
    for r in rows:
        if r["accuracy"] is not None:
            agg[(r["tier"], r["testset"])].append(r["accuracy"])

    print("# 3-seed quantization summary", "")
    print("| tier | testset | n seeds | accuracy mean | sample std |")
    print("|---|---|---|---|---|")
    for tier in TIERS:
        for ts in TESTSETS:
            vals = agg.get((tier, ts), [])
            if not vals:
                note = "— (FP16 只跑 phase)" if tier == "FP16" and ts != "phase" else "[待补]"
                print("| %s | %s | 0 | %s | %s |" % (tier, ts, note, note))
                continue
            mean = statistics.mean(vals)
            sd = statistics.pstdev(vals) if len(vals) == 1 else statistics.stdev(vals)
            print("| %s | %s | %d | %.3f | %.3f |" % (tier, ts, len(vals), mean, sd))
    print("\n## Q4 vs Q8 McNemar (phase, paired by item id)\n")
    print("| seed | Q8 acc | Q4 acc | b (Q8 right/Q4 wrong) | c (Q8 wrong/Q4 right) | exact p |")
    print("|---|---|---|---|---|---|")
    for seed in SEEDS:
        q8 = phase_by_seed_tier.get((seed, "Q8_0"), {})
        q4 = phase_by_seed_tier.get((seed, "Q4_K_M"), {})
        common = sorted(set(q8) & set(q4))
        if not common:
            print("| %s | [待补] | [待补] | - | - | - |" % seed)
            continue
        b = sum(1 for i in common if q8[i] and not q4[i])
        c = sum(1 for i in common if (not q8[i]) and q4[i])
        p = mcnemar_exact(b, c)
        acc8 = sum(q8[i] for i in common) / len(common)
        acc4 = sum(q4[i] for i in common) / len(common)
        print("| %s | %.3f | %.3f | %d | %d | %.4g |" % (seed, acc8, acc4, b, c, p))


if __name__ == "__main__":
    main()
