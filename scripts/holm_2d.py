#!/usr/bin/env python3
"""Holm correction for the 2D five-tier quantization matrix.

Pre-registered family (10 tests):
  Q4_K_M / Q5_K_M / Q6_K vs Q8_0 on basic_240, phase_200, robust_160 (9)
  FP16 vs Q8_0 on phase_200 (1)

Per-seed McNemar exact is computed from the per-item results.jsonl files,
then the three seed p-values are combined with Fisher's method; Holm is
applied to the 10 combined p-values.
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import pandas as pd
from scipy.stats import binomtest, combine_pvalues

SEEDS = [20261027, 20261028, 20261029]
TESTSETS = ["basic", "phase", "robust"]
TIERS = ["Q4_K_M", "Q5_K_M", "Q6_K"]
REF = "Q8_0"
FILE_RE = re.compile(r"v5_s(?P<seed>\d+)-(?P<tier>[A-Za-z0-9_]+)_(?P<testset>basic|phase|robust)_results\.jsonl$")


def holm(pvals: list[float]) -> list[float]:
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    adjusted = [0.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        value = min(1.0, (m - rank) * pvals[idx])
        running = max(running, value)
        adjusted[idx] = running
    return adjusted


def load_correct(path: Path) -> dict[str, bool]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        out[str(row["id"])] = bool(row.get("correct"))
    return out


def mcnemar_exact(b: int, c: int) -> float:
    if b + c == 0:
        return 1.0
    return float(binomtest(min(b, c), b + c, 0.5).pvalue)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", default="results/quant_3seeds_server_20261027/results_v2")
    parser.add_argument("--out", default="evaluation/quant_3seeds_holm.csv")
    args = parser.parse_args()

    root = Path(args.results_dir)
    files = {}
    for path in root.glob("*_results.jsonl"):
        m = FILE_RE.search(path.name)
        if m:
            files[(int(m.group("seed")), m.group("tier"), m.group("testset"))] = path

    rows = []
    for tier in TIERS + ["FP16"]:
        for testset in TESTSETS:
            if tier == "FP16" and testset != "phase":
                continue
            pvals = []
            b_total = c_total = 0
            for seed in SEEDS:
                ref_path = files.get((seed, REF, testset))
                cur_path = files.get((seed, tier, testset))
                if ref_path is None or cur_path is None:
                    raise SystemExit(f"Missing files for seed={seed} tier={tier} testset={testset}")
                ref = load_correct(ref_path)
                cur = load_correct(cur_path)
                if set(ref) != set(cur):
                    raise SystemExit(
                        f"ID mismatch for seed={seed} tier={tier} testset={testset}: "
                        f"ref={len(ref)} cur={len(cur)}"
                    )
                ids = sorted(ref)
                b = sum(1 for i in ids if ref[i] and not cur[i])
                c = sum(1 for i in ids if not ref[i] and cur[i])
                b_total += b
                c_total += c
                pvals.append(mcnemar_exact(b, c))
            combined = float(combine_pvalues(pvals, method="fisher").pvalue)
            rows.append(
                {
                    "testset": testset,
                    "tier": tier,
                    "vs": REF,
                    "n_seeds": len(pvals),
                    "b_ref_right_cur_wrong": b_total,
                    "c_ref_wrong_cur_right": c_total,
                    "p_seed_20261027": pvals[0],
                    "p_seed_20261028": pvals[1],
                    "p_seed_20261029": pvals[2],
                    "p_fisher": combined,
                }
            )

    df = pd.DataFrame(rows)
    df["p_holm"] = holm(df.p_fisher.tolist())
    df["significant_holm_0.05"] = df.p_holm < 0.05
    df.to_csv(args.out, index=False, encoding="utf-8-sig")
    print(df[["testset", "tier", "p_fisher", "p_holm", "significant_holm_0.05"]].to_string(index=False))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
