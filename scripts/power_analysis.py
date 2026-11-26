#!/usr/bin/env python3
"""Required paired-sample size for the 3D protocol effects.

Exact two-sided paired t power is computed with scipy's noncentral t
distribution, so statsmodels is not required in the runtime environment.
"""
from __future__ import annotations

import argparse

import pandas as pd
from scipy.stats import nct, t

DEFAULT_EFFECTS = {
    "F10_pair_error_dz": 0.583,
    "ArmE_pair_error_dz": 1.006,
    "F10_follow_error_dz": 1.105,
    "ArmE_follow_error_dz": 0.832,
}
ALPHAS = [0.05]
POWERS = [0.80, 0.90]


def power_two_sided(n: int, dz: float, alpha: float) -> float:
    df = n - 1
    ncp = dz * (n ** 0.5)
    crit = t.ppf(1 - alpha / 2, df)
    return float(nct.sf(crit, df, ncp) + nct.cdf(-crit, df, ncp))


def required_n(dz: float, alpha: float, target: float, max_n: int = 10000) -> int:
    for n in range(2, max_n + 1):
        if power_two_sided(n, dz, alpha) >= target:
            return n
    raise ValueError(f"no n <= {max_n} reaches power {target} for dz={dz}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dz", nargs="*", type=float, default=None, help="Override effect sizes")
    parser.add_argument("--out", default="evaluation/power_analysis_3d.csv")
    args = parser.parse_args()

    effects = {f"dz_{i}": d for i, d in enumerate(args.dz)} if args.dz else DEFAULT_EFFECTS
    rows = []
    for name, dz in effects.items():
        for alpha in ALPHAS:
            for target in POWERS:
                n = required_n(dz, alpha, target)
                rows.append(
                    {
                        "effect": name,
                        "dz": dz,
                        "alpha_two_sided": alpha,
                        "target_power": target,
                        "required_pairs": n,
                        "power_at_n": round(power_two_sided(n, dz, alpha), 4),
                    }
                )
    df = pd.DataFrame(rows)
    df.to_csv(args.out, index=False, encoding="utf-8-sig")
    print(df.to_string(index=False))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
