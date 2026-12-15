"""Summarise a sweep: OB tables, the unbiased-elevation crossing, and a figure.

    python -m scripts.analyze out/sweep/metrics.csv --fig out/sweep/ob_map.png
"""

from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd


def unbiased_elevation(sub: pd.DataFrame, col="OB"):
    """Elevation where the binned OB crosses 1 (interpolated), per group."""
    binned = sub.groupby(pd.cut(sub.el, bins=np.arange(0, 91, 10)),
                         observed=False)[col].mean().dropna()
    xs = [iv.mid for iv in binned.index]
    ys = binned.values
    for i in range(len(ys) - 1):
        if (ys[i] - 1) * (ys[i + 1] - 1) <= 0 and ys[i] != ys[i + 1]:
            t = (1 - ys[i]) / (ys[i + 1] - ys[i])
            return xs[i] + t * (xs[i + 1] - xs[i])
    return float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--fig", default=None)
    ap.add_argument("--density", type=float, default=18.0)
    ap.add_argument("--col", default="OB")
    args = ap.parse_args()

    df = pd.read_csv(args.csv)
    print(f"{len(df)} views | densities {sorted(df.density.unique())} | "
          f"defoliation {sorted(df.defoliation.unique())}")

    d = df[(df.density == args.density) & (df.topping == 15)]
    piv = d.pivot_table(index="el", columns="defoliation", values=args.col,
                        aggfunc="mean").round(2)
    print(f"\n{args.col}  (density={args.density:g}, topping=15)")
    print(piv.to_string())

    print("\nunbiased elevation (deg, OB crosses 1):")
    for f, sub in d.groupby("defoliation"):
        print(f"  defoliation {f:.1f}: {unbiased_elevation(sub, args.col):5.1f}")

    tot = df.groupby("density")[args.col].mean()
    print("\nmean OB by density:", {k: round(v, 2) for k, v in tot.items()})

    if args.fig:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
        for ax, dens in zip(axes, sorted(df.density.unique())):
            sub = df[df.density == dens].pivot_table(
                index="el", columns="defoliation", values=args.col,
                aggfunc="mean")
            im = ax.imshow(sub.values, origin="lower", aspect="auto",
                           cmap="RdBu_r", vmin=0, vmax=2,
                           extent=[sub.columns.min(), sub.columns.max(),
                                   sub.index.min(), sub.index.max()])
            cs = ax.contour(sub.columns.values, sub.index.values, sub.values,
                            levels=[1.0], colors="k", linewidths=1.2)
            ax.clabel(cs, fmt="OB=1", fontsize=7)
            ax.set_title(f"density {dens:g} pl/m²")
            ax.set_xlabel("defoliation fraction")
            ax.set_ylabel("camera elevation (deg)")
        fig.colorbar(im, ax=axes, label="occlusion bias OB", shrink=0.85)
        fig.savefig(args.fig, dpi=200, bbox_inches="tight")
        print(f"\nfigure -> {os.path.abspath(args.fig)}")


if __name__ == "__main__":
    main()
