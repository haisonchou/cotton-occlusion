"""Figure for E28: calibration scatter and model comparison (supplement)."""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))
from cotton.plotstyle import use_paper_style, W_FULL  # noqa: E402

use_paper_style()
OUT = os.path.join(HERE, "out")
FIG = os.path.join(ROOT, "results", "figures")
os.makedirs(FIG, exist_ok=True)

NAMES = {
    "linear_nadir": "linear, nadir",
    "trunc_nadir": "truncated, nadir",
    "logit_nadir": "logit, nadir",
    "iso_nadir": "isotonic, nadir",
    "multiview": "multi-view (V)",
    "geometry": "geometry",
    "sameview": "same-view",
}
COLORS = {
    "linear_nadir": "#c98a2e",
    "trunc_nadir": "#e0b04a",
    "logit_nadir": "#8c8c8c",
    "iso_nadir": "#b5b5b5",
    "multiview": "#2a9d8f",
    "geometry": "#2b7a3d",
    "sameview": "#6ab04c",
}


def main():
    pred = pd.read_csv(os.path.join(OUT, "calibration_predictions.csv"))
    pred = pred[(pred.scenario == "new_canopy") &
                (pred.model == "geometry")]
    ov = pd.read_csv(os.path.join(OUT, "calibration_overall.csv"))
    ov = ov.sort_values("mae_pp")

    fig, axes = plt.subplots(1, 2, figsize=(W_FULL, 3.0),
                             gridspec_kw={"width_ratios": [1.0, 1.22]},
                             constrained_layout=True)
    ax = axes[0]
    for cam, col in (("close", "#2166ac"), ("far", "#b2182b")):
        d = pred[pred.camera == cam]
        ax.scatter(d.T_count, d.pred, s=11, alpha=0.55, color=col,
                   edgecolor="white", linewidth=0.2,
                   label=f"{cam} camera")
    ax.plot([0, 1], [0, 1], ls="--", lw=0.75, color="0.25")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("observed $T_{\\mathrm{count}}$")
    ax.set_ylabel("predicted $T_{\\mathrm{count}}$")
    ax.set_title("(a) geometry model, 720 test views", loc="left",
                 fontsize=8.2, pad=3)
    ax.legend(loc="upper left", frameon=False, fontsize=7.0,
              handletextpad=0.4, borderaxespad=0.3)
    ax.grid(alpha=0.16, lw=0.35)

    ax = axes[1]
    y = range(len(ov))
    ax.barh(y, ov.mae_pp, height=0.62,
            color=[COLORS.get(m, "0.6") for m in ov.model],
            edgecolor="white", linewidth=0.4, zorder=2)
    ax.scatter(ov.p95_pp, y, marker="D", s=18, color="0.15",
               edgecolor="white", linewidth=0.4, zorder=3)
    ax.set_yticks(list(y))
    ax.set_yticklabels([NAMES.get(m, m) for m in ov.model], fontsize=7.3)
    ax.set_xlabel("error (percentage points)")
    ax.set_xlim(0, 52)
    ax.set_title("(b) test MAE (bars) and P95 (diamonds)", loc="left",
                 fontsize=8.2, pad=3)
    for yi, mae in zip(y, ov.mae_pp):
        ax.text(mae + 1.0, yi, f"{mae:.1f}", va="center", fontsize=6.8,
                color="0.2")
    ax.grid(axis="x", alpha=0.16, lw=0.35)
    ax.invert_yaxis()
    fig.savefig(os.path.join(FIG, "fig14_e28_calibration.png"))
    plt.close(fig)
    print("->", os.path.join(FIG, "fig14_e28_calibration.png"))


if __name__ == "__main__":
    main()
