#!/usr/bin/env python3
"""Rebuild a 3D run summary from all runs in <summary-dir>/<runs-subdir>.

The original summaries were written from a 7-seed subset. This script:
1. moves the existing summary/per-seed files to *_7seeds_legacy.*;
2. decompresses every run's results.json.gz into a temporary method/seed layout;
3. reuses experiment_core_3d.write_reports so the column names and sample-std
   semantics match the original format;
4. writes the new 10-seed summary/per-seed back to the summary directory.
"""
from __future__ import annotations

import argparse
import gzip
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "src" / "training" / "experiment_core_3d.py"


def load_module():
    spec = importlib.util.spec_from_file_location("experiment_core_3d", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["experiment_core_3d"] = module
    spec.loader.exec_module(module)
    return module


def move_legacy(summary_dir: Path) -> list[Path]:
    moved = []
    for name in ["summary_metrics.csv", "summary_metrics.json", "per_seed_metrics.csv"]:
        src = summary_dir / name
        if not src.exists():
            continue
        dst = summary_dir / name.replace(".", "_7seeds_legacy.", 1)
        if not dst.exists():
            src.replace(dst)
            moved.append(dst)
        else:
            moved.append(dst)
    return moved


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary-dir", required=True)
    parser.add_argument("--runs-subdir", default="runs")
    parser.add_argument("--method", default="phase_aware")
    parser.add_argument("--expected-pair-mean", type=float, default=None)
    args = parser.parse_args()

    summary_dir = Path(args.summary_dir)
    runs_dir = summary_dir / args.runs_subdir
    runs = sorted(runs_dir.glob(f"{args.method}_seed*"))
    if len(runs) != 10:
        raise SystemExit(f"Expected 10 {args.method} runs under {runs_dir}, found {len(runs)}")

    seeds = []
    results = {}
    for run in runs:
        seed = int(run.name.rsplit("_seed", 1)[1])
        plain = run / "results.json"
        gz = run / "results.json.gz"
        if plain.exists():
            result = json.loads(plain.read_text(encoding="utf-8"))
        elif gz.exists():
            with gzip.open(gz, "rt", encoding="utf-8") as fh:
                result = json.load(fh)
        else:
            raise FileNotFoundError(f"No results.json(.gz) in {run}")
        seeds.append(seed)
        results[seed] = result

    moved = move_legacy(summary_dir)

    old_pair_mean = None
    legacy_csv = summary_dir / "summary_metrics_7seeds_legacy.csv"
    if legacy_csv.exists():
        import csv
        with legacy_csv.open(encoding="utf-8-sig") as fh:
            row = next(csv.DictReader(fh))
        old_pair_mean = float(row["final_pairwise_formation_error_mean"])

    tmp = summary_dir / "_rebuild_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    for seed in seeds:
        run_dir = tmp / f"{args.method}_seed{seed}"
        run_dir.mkdir()
        (run_dir / "results.json").write_text(
            json.dumps(results[seed], ensure_ascii=False), encoding="utf-8"
        )

    module = load_module()
    module.write_reports({args.method: results}, [args.method], seeds, tmp)

    for name in ["summary_metrics.csv", "summary_metrics.json", "per_seed_metrics.csv"]:
        shutil.copy2(tmp / name, summary_dir / name)
    shutil.rmtree(tmp)

    new_pair_mean = None
    with (summary_dir / "summary_metrics.csv").open(encoding="utf-8-sig") as fh:
        import csv
        row = next(csv.DictReader(fh))
    new_pair_mean = float(row["final_pairwise_formation_error_mean"])

    print(f"seeds: {sorted(seeds)}")
    print(f"legacy moved: {[p.name for p in moved]}")
    print(f"final_pairwise_error mean: old={old_pair_mean} new={new_pair_mean}")
    if args.expected_pair_mean is not None:
        if abs(new_pair_mean - args.expected_pair_mean) > 2e-3:
            raise SystemExit(
                f"Pairwise mean mismatch: {new_pair_mean} vs expected {args.expected_pair_mean}"
            )
        print("pairwise mean matches expected value")


if __name__ == "__main__":
    main()
