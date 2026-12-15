"""Merge shard CSVs and produce the paper figures.

    python scripts/figures.py --glob "out/full/metrics_shard*.csv" --out out/figs
"""

from __future__ import annotations

import argparse
import glob
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load(pattern):
    files = sorted(glob.glob(pattern))
    if not files:
        raise SystemExit(f"no csv matching {pattern}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    return df.drop_duplicates(subset=["density", "defoliation", "topping", "seed",
                                      "az", "el", "dist"])


def fig_ob_maps(df, out, col="OB"):
    dens = sorted(df.density.unique())
    fig, axes = plt.subplots(1, len(dens), figsize=(4 * len(dens), 3.4),
                            sharey=True)
    axes = np.atleast_1d(axes)
    for ax, d in zip(axes, dens):
        sub = df[df.density == d].pivot_table(index="el", columns="defoliation",
                                              values=col, aggfunc="mean")
        im = ax.imshow(sub.values, origin="lower", aspect="auto", cmap="RdBu_r",
                       vmin=0, vmax=2,
                       extent=[sub.columns.min(), sub.columns.max(),
                               sub.index.min(), sub.index.max()])
        if sub.values.min() < 1 < sub.values.max():
            cs = ax.contour(sub.columns.values, sub.index.values, sub.values,
                            levels=[1.0], colors="k", linewidths=1.2)
            ax.clabel(cs, fmt="OB=1", fontsize=7)
        ax.set_title(f"{d:g} plants m$^{{-2}}$")
        ax.set_xlabel("defoliation")
    axes[0].set_ylabel("camera elevation (deg)")
    fig.colorbar(im, ax=axes, label="occlusion bias  OB", shrink=0.85)
    path = os.path.join(out, "fig_ob_map.png")
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("->", path)


def fig_topping(df, out):
    sub = df[df.el == 90]
    g = sub.groupby("topping")["OB"].agg(["mean", "std"])
    fig, ax = plt.subplots(figsize=(3.6, 2.8))
    ax.errorbar(g.index, g["mean"], yerr=g["std"], marker="o", capsize=3)
    ax.axhline(1.0, ls="--", c="k", lw=0.8)
    ax.set_xlabel("topping node (higher = later topping)")
    ax.set_ylabel("OB at nadir")
    ax.set_title("why topping matters")
    ax.grid(alpha=0.3)
    path = os.path.join(out, "fig_topping.png")
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("->", path)


def fig_curves(df, out, density=18.0):
    sub = df[df.density == density]
    tops = sorted(sub.topping.unique())
    fig, axes = plt.subplots(1, len(tops), figsize=(3.2 * len(tops), 2.9),
                            sharey=True)
    axes = np.atleast_1d(axes)
    for ax, t in zip(axes, tops):
        s = sub[sub.topping == t].groupby(["defoliation", "el"])["OB"].mean().reset_index()
        for f, g in s.groupby("defoliation"):
            ax.plot(g.el, g.OB, marker="o", ms=3, label=f"{f:.1f}")
        ax.axhline(1.0, ls="--", c="k", lw=0.8)
        ax.set_title(f"topping {t}")
        ax.set_xlabel("elevation (deg)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("OB")
    axes[-1].legend(title="defoliation", fontsize=7)
    path = os.path.join(out, "fig_curves.png")
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    print("->", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", default="out/full/metrics_shard*.csv")
    ap.add_argument("--out", default="out/figs")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    df = load(args.glob)
    print(f"{len(df)} unique views | densities {sorted(df.density.unique())} | "
          f"topping {sorted(df.topping.unique())}")
    fig_ob_maps(df, args.out)
    fig_topping(df, args.out)
    fig_curves(df, args.out)

    print("\nnadir OB by topping:")
    print(df[df.el == 90].groupby("topping")["OB"].mean().round(2).to_string())
    print("\nmean OB by (density, defoliation):")
    print(df.pivot_table(index="defoliation", columns="density", values="OB",
                         aggfunc="mean").round(2).to_string())


if __name__ == "__main__":
    main()
