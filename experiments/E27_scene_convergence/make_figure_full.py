"""Figures for E27: scene-size convergence of OB with a locked central target."""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))
from cotton.plotstyle import use_paper_style, save, W_FULL  # noqa: E402

use_paper_style()

OUT = os.path.join(HERE, "out")
FIG = os.path.join(ROOT, "results", "figures")
os.makedirs(FIG, exist_ok=True)

ELS = [15.0, 30.0, 45.0, 60.0, 90.0]
COLORS = {15.0: "#b2182b", 30.0: "#ef8a62", 45.0: "#4d4d4d",
          60.0: "#67a9cf", 90.0: "#2166ac"}


def main():
    s = pd.read_csv(os.path.join(OUT, "convergence_summary.csv"))
    s = s[s.n_rows == 2]
    t32 = pd.read_csv(os.path.join(ROOT, "results", "tables",
                                   "T32_boundary_seeds.csv"))
    fig, axes = plt.subplots(2, 2, figsize=(W_FULL, 4.6), sharex=True,
                             sharey="row", constrained_layout=True)
    for col, cam in enumerate(("close", "far")):
        for row, (metric, label) in enumerate((("target", "central 2$\\times$2 target"),
                                               ("full", "full frame"))):
            ax = axes[row, col]
            for el in ELS:
                d = s[(s.camera == cam) & (s.el == el)].sort_values("n_per_row")
                ax.plot(d.n_per_row, d[f"{metric}_OB_mean"], marker="o",
                        color=COLORS[el], label=f"{el:g}°")
            ax.axhline(1.0, ls="--", c="k", lw=0.7)
            if metric == "full":
                for el in ELS:
                    r = t32[(t32.camera == cam) & (t32.n_rows == 2) &
                            (t32.n_per_row == 7) & (t32.el == el)]
                    if len(r):
                        ax.plot([7], [r.OB_mean.iloc[0]], marker="o",
                                mfc="none", mec=COLORS[el], ls="none",
                                markersize=4.5)
            ax.set_xscale("log")
            ax.set_xticks([8, 14, 20, 28, 40, 56, 80])
            ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
            ax.set_xlabel("plants per row (two rows)")
            if col == 0:
                ax.set_ylabel("OB")
            ax.text(0.02, 0.94, f"({'abcdef'[col + 2 * row]}) {label}, {cam}",
                    transform=ax.transAxes, va="top", fontsize=8)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=5, loc="lower center",
               bbox_to_anchor=(0.5, -0.04), frameon=False)
    fig.savefig(os.path.join(FIG, "fig12_e27_full.png"))
    plt.close(fig)
    print("->", os.path.join(FIG, "fig12_e27_full.png"))


if __name__ == "__main__":
    main()
