#!/usr/bin/env python3
"""Analyze 3D MAPPO protocol runs: final metrics, sample-efficiency AUC,
paired permutation tests with Holm correction, 3-seed subset stability,
and late-phase LLM intervention audit.

Supports both layouts:
  <dir>/<method>_seed<seed>/results.json
  <dir>/02_逐run文本/<method>_seed<seed>/results.json.gz
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


METHODS = ["baseline", "random_matched", "uniform_matched", "rule_based", "phase_aware"]
RUN_RE = re.compile(r"^(?P<method>[a-z_]+)_seed(?P<seed>\d+)$")


def load_results(run_dir: Path) -> dict:
    plain = run_dir / "results.json"
    if plain.exists():
        return json.loads(plain.read_text(encoding="utf-8"))
    gz = run_dir / "results.json.gz"
    if gz.exists():
        with gzip.open(gz, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    raise FileNotFoundError(run_dir)


def find_runs(root: Path) -> dict[tuple[str, int], Path]:
    runs: dict[tuple[str, int], Path] = {}
    for path in root.rglob("*_seed*"):
        if not path.is_dir():
            continue
        m = RUN_RE.match(path.name)
        if m:
            runs[(m.group("method"), int(m.group("seed")))] = path
    return runs


def final_metrics(r: dict) -> dict:
    w = int(r.get("final_window", 100))
    hist = {
        "success": r.get("success_history", []),
        "acquisition": r.get("acquisition_history", []),
        "follow": r.get("follow_error_history", []),
        "pairwise": r.get("pairwise_error_history", []),
        "collision": r.get("collision_history", []),
    }

    def tail(key):
        seq = hist[key]
        return float(np.mean(seq[-w:])) if seq else float("nan")

    n_auc = min(1000, len(hist["success"]))
    return {
        "first_success_episode": r.get("first_success_episode"),
        "stable_breakthrough_episode": r.get("stable_breakthrough_episode"),
        "final_success_rate": tail("success") * 100.0,
        "final_acquisition_rate": tail("acquisition") * 100.0,
        "final_follow_error": tail("follow"),
        "final_pairwise_error": tail("pairwise"),
        "final_collision_rate": tail("collision") * 100.0,
        "auc_window": n_auc,
        "auc_success": float(np.mean(hist["success"][:n_auc])) if n_auc else float("nan"),
        "auc_acquisition": float(np.mean(hist["acquisition"][:n_auc])) if n_auc else float("nan"),
        "auc_follow_error": float(np.mean(hist["follow"][:n_auc])) if n_auc else float("nan"),
        "auc_pairwise_error": float(np.mean(hist["pairwise"][:n_auc])) if n_auc else float("nan"),
        "llm_consultations": r.get("llm_consultation_count"),
        "parameter_updates": r.get("parameter_update_count"),
        "episodes_by_phase": r.get("episodes_by_phase"),
    }


def permutation_p(a: np.ndarray, b: np.ndarray, n_perm: int, rng: np.random.Generator) -> float:
    d = a - b
    obs = abs(float(np.mean(d)))
    if np.allclose(d, 0.0):
        return 1.0
    count = 0
    for _ in range(n_perm):
        signs = rng.choice([-1.0, 1.0], size=len(d))
        if abs(float(np.mean(d * signs))) >= obs:
            count += 1
    return (count + 1) / (n_perm + 1)


def holm(pvals: list[float]) -> list[float]:
    order = np.argsort(pvals)
    m = len(pvals)
    adjusted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, (m - rank) * pvals[idx])
        running = max(running, val)
        adjusted[idx] = running
    return adjusted.tolist()


def audit_llm(runs: dict[tuple[str, int], Path]) -> dict:
    rows = []
    for (method, seed), path in sorted(runs.items()):
        if method != "phase_aware":
            continue
        f = path / "llm_calls.jsonl"
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            call = json.loads(line)
            rows.append(
                {
                    "seed": seed,
                    "phase": call.get("monitor_phase"),
                    "reason": call.get("reason"),
                    "n_parsed": len(call.get("parsed_suggestions_raw") or []),
                    "n_selected": len(call.get("selected_suggestions") or []),
                    "n_applied": len(call.get("applied_updates") or []),
                    "unauthorized": [
                        u.get("param_name") for u in (call.get("unauthorized_suggestions") or [])
                    ],
                }
            )
    if not rows:
        return {}
    df = pd.DataFrame(rows)
    out = {
        "calls": int(len(df)),
        "calls_with_update": int((df.n_applied > 0).sum()),
        "applied_updates": int(df.n_applied.sum()),
    }
    for phase in ["early", "mid", "late"]:
        sub = df[df.phase == phase]
        out[f"{phase}_calls"] = int(len(sub))
        out[f"{phase}_applied"] = int(sub.n_applied.sum())
    late = df[df.phase == "late"]
    out["late_unauthorized_params"] = (
        pd.Series([p for xs in late.unauthorized for p in xs]).value_counts().to_dict()
        if len(late)
        else {}
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", required=True, help="Directory containing run folders")
    parser.add_argument(
        "--extra-dir",
        action="append",
        default=[],
        help="Additional directory with run folders (e.g. baseline) merged into the analysis",
    )
    parser.add_argument("--out-dir", default=None, help="Output directory (default: results-dir/analysis)")
    parser.add_argument("--n-perm", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=20261024)
    parser.add_argument(
        "--metrics",
        default=None,
        help="Comma-separated metric subset for paired tests (default: all)",
    )
    parser.add_argument(
        "--methods",
        default=None,
        help="Comma-separated method subset to keep (default: all)",
    )
    args = parser.parse_args()

    root = Path(args.results_dir)
    out = Path(args.out_dir) if args.out_dir else root / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    runs = find_runs(root)
    if not runs:
        raise SystemExit(f"No runs found under {root}")
    for extra in args.extra_dir:
        extra_runs = find_runs(Path(extra))
        if not extra_runs:
            raise SystemExit(f"No runs found under extra dir {extra}")
        for key, path in extra_runs.items():
            if key in runs:
                print(f"WARNING: {key} exists in both dirs, keeping {runs[key]}")
                continue
            runs[key] = path
    if args.methods:
        keep = {m.strip() for m in args.methods.split(",") if m.strip()}
        unknown = keep - set(METHODS)
        if unknown:
            raise SystemExit(f"Unknown methods: {sorted(unknown)}")
        runs = {key: path for key, path in runs.items() if key[0] in keep}
    print(f"Found {len(runs)} runs")

    rows = []
    for (method, seed), path in sorted(runs.items()):
        r = load_results(path)
        rec = {"method": method, "seed": seed}
        rec.update(final_metrics(r))
        rows.append(rec)
    per = pd.DataFrame(rows).sort_values(["method", "seed"])
    per.to_csv(out / "per_seed_extended.csv", index=False, encoding="utf-8-sig")

    metrics = [
        "final_pairwise_error",
        "final_follow_error",
        "first_success_episode",
        "stable_breakthrough_episode",
        "auc_success",
        "auc_acquisition",
        "auc_follow_error",
        "auc_pairwise_error",
    ]
    if args.metrics:
        requested = [m.strip() for m in args.metrics.split(",") if m.strip()]
        unknown = [m for m in requested if m not in metrics]
        if unknown:
            raise SystemExit(f"Unknown metrics: {unknown}; choose from {metrics}")
        metrics = requested
    present = sorted({m for m in per.method.unique()})
    tests = []
    for metric in metrics:
        piv = per.pivot(index="seed", columns="method", values=metric)
        for a, b in combinations([m for m in METHODS if m in piv.columns], 2):
            pair = piv[[a, b]].dropna()
            if len(pair) < 2:
                continue
            delta = float((pair[a] - pair[b]).mean())
            p = permutation_p(pair[a].to_numpy(), pair[b].to_numpy(), args.n_perm, rng)
            a_vals = pair[a].to_numpy()
            b_vals = pair[b].to_numpy()
            t_res = stats.ttest_rel(a_vals, b_vals)
            diff = a_vals - b_vals
            sd = float(diff.std(ddof=1))
            dz = float(diff.mean() / sd) if sd > 0 else float("nan")
            tests.append(
                {
                    "metric": metric,
                    "a": a,
                    "b": b,
                    "n": len(pair),
                    "delta": delta,
                    "t_stat": float(t_res.statistic),
                    "t_p": float(t_res.pvalue),
                    "cohen_dz": dz,
                    "p_raw": p,
                }
            )
    tests_df = pd.DataFrame(tests)
    if len(tests_df):
        tests_df["p_holm"] = holm(tests_df.p_raw.tolist())
        tests_df = tests_df.sort_values(["metric", "p_holm"])
    tests_df.to_csv(out / "pairwise_tests.csv", index=False, encoding="utf-8-sig")

    # 3-seed subset stability for phase_aware vs baseline
    subset_lines = []
    if {"phase_aware", "baseline"}.issubset(per.method.unique()):
        piv = per.pivot(index="seed", columns="method", values="final_pairwise_error")
        d = (piv["phase_aware"] - piv["baseline"]).dropna().to_numpy()
        if len(d) >= 3:
            means = np.array([d[list(idx)].mean() for idx in combinations(range(len(d)), 3)])
            subset_lines = [
                f"3-seed 子集数: {len(means)}",
                f"Δ 范围: [{means.min():.3f}, {means.max():.3f}] m",
                f"Δ 中位数: {np.median(means):.3f} m",
                f"Δ<0 的子集比例: {float((means < 0).mean()):.1%}",
            ]

    audit = audit_llm(runs)
    lines = ["# 3D protocol analysis", ""]
    lines.append(f"- runs: {len(per)}")
    lines.append(f"- methods: {', '.join(present)}")
    lines.append("")
    lines.append("## Summary (mean ± sample std)")
    for method in present:
        sub = per[per.method == method]
        lines.append(
            f"- **{method}**: pair {sub.final_pairwise_error.mean():.3f}±{sub.final_pairwise_error.std(ddof=1):.3f} m, "
            f"follow {sub.final_follow_error.mean():.3f}±{sub.final_follow_error.std(ddof=1):.3f} m, "
            f"AUC-success {sub.auc_success.mean():.3f}, AUC-pair {sub.auc_pairwise_error.mean():.2f}"
        )
    lines.append("")
    lines.append("## Paired tests (Holm-corrected)")
    if len(tests_df):
        sig = tests_df[tests_df.p_holm < 0.05]
        lines.append(f"- total tests: {len(tests_df)}, significant after Holm: {len(sig)}")
        for _, r in tests_df.head(12).iterrows():
            lines.append(
                f"- {r.metric}: {r.a} − {r.b} = {r.delta:+.3f}, p_raw={r.p_raw:.4f}, p_holm={r.p_holm:.4f}"
            )
    lines.append("")
    if subset_lines:
        lines.append("## 3-seed subset stability (phase − baseline, pairwise error)")
        lines.extend(f"- {s}" for s in subset_lines)
        lines.append("")
    if audit:
        lines.append("## Late-phase LLM audit")
        for k, v in audit.items():
            lines.append(f"- {k}: {v}")
    (out / "analysis_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out/'per_seed_extended.csv'}, {out/'pairwise_tests.csv'}, {out/'analysis_summary.md'}")
    if audit:
        print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
