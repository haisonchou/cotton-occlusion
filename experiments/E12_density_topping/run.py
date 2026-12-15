import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Density x topping effect, reusing the 864-view E03 bias surface (B4).

E03's bias_surface.csv has one row per (topping, density, defoliation, el) with
four azimuths; the azimuth label in that legacy CSV is unreliable (only the
0-degree rows carry a label), so all azimuths are pooled here.
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from cotton.plotstyle import use_paper_style, W_COL
use_paper_style()

SRC = os.path.join(ROOT, "experiments", "E03_bias_surface", "out", "bias_surface.csv")


def main():
    df = pd.read_csv(SRC)
    # Pool the four headings; keep the elevation detail in a second table.
    by = (df.groupby(["topping", "density", "defoliation"])
          .agg(OB_area=("OB_area", "mean"), n_views=("OB_area", "size"))
          .reset_index())
    by.to_csv(os.path.join(OUT, "density_topping.csv"), index=False)

    nad = (df[df.el == 90.0].groupby(["topping", "density", "defoliation"])
           ["OB_area"].mean().reset_index())
    nad.to_csv(os.path.join(OUT, "density_topping_nadir.csv"), index=False)

    fig, axes = plt.subplots(1, 2, figsize=(W_COL * 2, 2.6), sharey=True)
    for ax, d in zip(axes, (0.0, 0.9)):
        sub = by[by.defoliation == d]
        for t, g in sub.groupby("topping"):
            g = g.sort_values("density")
            ax.plot(g.density, g.OB_area, marker="o", label=f"topping {t}")
        ax.axhline(1.0, ls="--", c="k", lw=0.7)
        ax.set_xlabel("density (plants m$^{-2}$)")
        ax.set_title(f"(a) defoliation {d:g}" if d == 0 else f"(b) defoliation {d:g}",
                     loc="left", fontsize=9)
        ax.grid(alpha=0.25)
    axes[0].set_ylabel("mean OB (all elevations/headings)")
    axes[1].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_density_topping.png"), dpi=240)
    print(by.round(2).to_string(index=False))
    print("-> density_topping.csv / fig_density_topping.png")


if __name__ == "__main__":
    main()
