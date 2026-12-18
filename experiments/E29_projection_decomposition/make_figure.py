"""Figure: projection-occlusion phase plane (E29, all 300 views)."""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))
from cotton.plotstyle import use_paper_style, W_FULL  # noqa: E402

use_paper_style()
OUT = os.path.join(HERE, "out")
FIG = os.path.join(ROOT, "results", "figures")
os.makedirs(FIG, exist_ok=True)


def main():
    d = pd.read_csv(os.path.join(OUT, "decomposition_raw.csv"))
    ctrl = pd.read_csv(os.path.join(OUT, "identity_check.csv"))
    iso = ctrl[ctrl.scene == "isolated bolls"].iloc[0]

    fig, ax = plt.subplots(figsize=(W_FULL, 3.15), constrained_layout=True)
    norm = Normalize(vmin=0.0, vmax=1.6)
    # Shade the characteristic cancellation quadrant (P/T > 1, V/P < 1).
    ax.add_patch(Rectangle((1.0, 0.0), 0.55, 1.0, facecolor="#f4e5dd",
                           edgecolor="none", zorder=0))
    ax.text(1.028, 1.17,
            "cancellation zone\n$P/T>1$, $V/P<1$",
            fontsize=7.2, color="#8c4f36", va="top", ha="left")
    sc = ax.scatter(d.factor_proj, d.factor_occ, c=d.OB, cmap="RdYlBu_r",
                    norm=norm, s=24, alpha=0.92, edgecolor="white",
                    linewidth=0.35, zorder=3)
    xs = np.linspace(0.85, 1.45, 400)
    for lev, ls, lw in ((0.5, ":", 0.8), (1.0, "--", 1.0),
                        (1.5, ":", 0.8)):
        ax.plot(xs, lev / xs, ls=ls, lw=lw, color="0.38", zorder=2)
    # Isolated-boll control.
    ax.scatter([iso.factor_proj], [iso.factor_occ], marker="D", s=64,
               facecolor="white", edgecolor="black", linewidth=0.9, zorder=6)
    ax.annotate("isolated bolls\n$V/P=1$",
                (iso.factor_proj, iso.factor_occ),
                xytext=(0.915, 1.10), fontsize=7.0,
                arrowprops=dict(arrowstyle="-", lw=0.55, color="0.25"))
    # Highlight the close 45 deg / 50% condition (mean of 10 seeds).
    g = d[(d.stage == "50pct") & (d.camera == "close") & (d.el == 45.0)]
    mx, my = g.factor_proj.mean(), g.factor_occ.mean()
    ax.errorbar(mx, my, xerr=g.factor_proj.std(), yerr=g.factor_occ.std(),
                fmt="*", ms=15, color="#111111", mfc="#ffe08a",
                mec="#111111", mew=0.8, ecolor="#555555", elinewidth=0.7,
                capsize=2.0, zorder=7)
    ax.annotate(f"close 45°, 50%\n${mx:.2f}\\times{my:.2f}="
                f"{g.OB.mean():.2f}$",
                (mx, my), xytext=(1.12, 0.33), fontsize=7.2,
                arrowprops=dict(arrowstyle="-", lw=0.6, color="0.25"))
    ax.axhline(1.0, color="0.55", lw=0.55, zorder=1)
    ax.axvline(1.0, color="0.55", lw=0.55, zorder=1)
    ax.set_xlim(0.85, 1.45)
    ax.set_ylim(0.0, 1.25)
    ax.set_xlabel("projection factor  $P/T$")
    ax.set_ylabel("occlusion factor  $V/P$")
    ax.set_title("300 views; color = $OB$", loc="left", fontsize=8.2, pad=4)
    ax.grid(alpha=0.15, lw=0.35)
    # Summary of the opposite-and-both-deviation count.
    n_opp = int(((d.factor_proj - 1) * (d.factor_occ - 1) < 0).sum())
    n_both = int(((d.factor_proj - 1).abs().gt(0.05) &
                  (d.factor_occ - 1).abs().gt(0.05)).sum())
    n_opp_both = int((((d.factor_proj - 1) * (d.factor_occ - 1) < 0) &
                      (d.factor_proj - 1).abs().gt(0.05) &
                      (d.factor_occ - 1).abs().gt(0.05)).sum())
    ax.text(0.985, 0.025,
            f"opposite: {n_opp}/{len(d)}; both dev >5%: {n_both}/{len(d)}\n"
            f"opposite & both: {n_opp_both}/{len(d)}",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.8,
            bbox=dict(facecolor="white", edgecolor="0.8", lw=0.4,
                      alpha=0.9, pad=2.0))
    cb = fig.colorbar(sc, ax=ax, pad=0.01, fraction=0.045)
    cb.set_label("OB")
    fig.savefig(os.path.join(FIG, "fig11_projection_occlusion.png"))
    plt.close(fig)
    print("->", os.path.join(FIG, "fig11_projection_occlusion.png"))


if __name__ == "__main__":
    main()
