"""Paired 15-deg vs 30-deg bootstrap intervals for E27.

The second review asks not to infer non-identifiability from overlapping
marginal seed intervals.  For 2-row plots we pair the same seed at 15 and 30
degrees, report the mean difference and a 95% bootstrap CI (5000 resamples of
the 10 seeds), for both the locked target and full-frame reads.

    python experiments/E27_scene_convergence/angle_pairwise.py
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
RAW = os.path.join(OUT, "convergence_raw.csv")


def bootstrap_ci(x, seed=7, B=5000):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    vals = np.empty(B, float)
    for i in range(B):
        vals[i] = rng.choice(x, size=len(x), replace=True).mean()
    return float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))


def main():
    d = pd.read_csv(RAW)
    rows = []
    for metric in ("target_OB", "full_OB"):
        for camera in ("close", "far"):
            for n in sorted(d.n_per_row.unique()):
                g = d[(d.n_rows == 2) & (d.n_per_row == n) &
                      (d.camera == camera) & (d.el.isin([15.0, 30.0]))]
                p = g.pivot_table(index="seed", columns="el", values=metric)
                if 15.0 not in p or 30.0 not in p:
                    continue
                diff = (p[15.0] - p[30.0]).dropna()
                lo, hi = bootstrap_ci(diff)
                rows.append(dict(
                    camera=camera, metric=metric, n_rows=2, n_per_row=int(n),
                    el_a=15.0, el_b=30.0, n_seeds=int(len(diff)),
                    mean_a=float(p[15.0].mean()),
                    mean_b=float(p[30.0].mean()),
                    mean_diff_a_minus_b=float(diff.mean()),
                    ci_lo=lo, ci_hi=hi,
                    contains_zero=bool(lo <= 0 <= hi),
                    percent_change=float((p[15.0].mean() / p[30.0].mean() - 1) * 100),
                ))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUT, "angle_pairwise.csv"), index=False)
    print(out[out.metric == "target_OB"].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
