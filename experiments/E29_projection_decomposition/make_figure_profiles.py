"""Figure: projection and occlusion factors (E29, 50% stage)."""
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
from cotton.plotstyle import use_paper_style, W_FULL  # noqa: E402

use_paper_style()
OUT = os.path.join(HERE, "out")
FIG = os.path.join(ROOT, "results", "figures")
os.makedirs(FIG, exist_ok=True)


def main():
    s = pd.read_csv(os.path.join(OUT, "decomposition_summary.csv"))
    s = s[s.stage == "50pct"]
    fig, axes = plt.subplots(1, 2, figsize=(W_FULL, 2.7), sharey=True,
                             constrained_layout=True)
    for ax, cam in zip(axes, ("close", "far")):
        d = s[s.camera == cam].sort_values("el")
        ax.plot(d.el, d.proj_mean, marker="o", color="#b2182b", label="projection P/T")
        ax.plot(d.el, d.occ_mean, marker="s", color="#2166ac", label="occlusion V/P")
        ax.plot(d.el, d.OB_mean, marker="^", color="k", ls="--", label="OB = V/T")
        ax.axhline(1.0, color="0.6", lw=0.6)
        ax.set_xlabel("camera elevation (deg)")
        ax.set_xlim(95, 10)
        ax.set_xticks([90, 60, 45, 30, 15])
        ax.text(0.02, 0.95, f"({'ab'[0 if cam == 'close' else 1]}) {cam} camera, 50%",
                transform=ax.transAxes, va="top", fontsize=8)
        ax.legend(loc="lower right", frameon=False, fontsize=6.8,
                  handlelength=1.4, borderaxespad=0.4)
    axes[0].set_ylabel("factor (ratio of shares)")
    fig.savefig(os.path.join(FIG, "fig15_e29_profiles.png"))
    plt.close(fig)
    print("->", os.path.join(FIG, "fig15_e29_profiles.png"))


if __name__ == "__main__":
    main()
