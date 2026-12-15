"""Self-drawn site locator (Fig. 2), replacing the dataset's satellite map.

Boundaries are Natural Earth (public domain); the figure is explicitly a
schematic location map, not an official boundary map.  Run from the repo root:

    python experiments/E07_visual_assets/make_site_locator.py
"""

from __future__ import annotations

import json
import math
import os
import sys

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))

from cotton.plotstyle import use_paper_style, W_COL  # noqa: E402

use_paper_style()

GEO = os.path.join(ROOT, "data", "geo", "site_locator.geojson")
OUT = os.path.join(ROOT, "results", "figures", "fig02_site_locator.png")

SITE_LON, SITE_LAT = 87.3, 44.2
XLIM = (72.5, 97.5)
YLIM = (33.5, 49.8)
MEAN_LAT = 42.0


def rings(geom):
    t = geom["type"]
    c = geom["coordinates"]
    if t == "Polygon":
        yield c[0]
    elif t == "MultiPolygon":
        for poly in c:
            yield poly[0]
    else:
        raise ValueError(t)


def draw(ax, geom, **kw):
    for ring in rings(geom):
        ax.add_patch(MplPolygon(ring, closed=True, **kw))


def main():
    with open(GEO, encoding="utf-8") as fh:
        data = json.load(fh)

    fig = plt.figure(figsize=(W_COL, 2.55))
    ax = fig.add_axes([0.005, 0.02, 0.99, 0.96])

    for f in data["features"]:
        if f["properties"].get("role") == "site_province":
            continue
        draw(ax, f["geometry"], facecolor="#f0f0f0", edgecolor="#bdbdbd",
             linewidth=0.45, zorder=1)

    xj = next(f for f in data["features"]
              if f["properties"].get("role") == "site_province")
    draw(ax, xj["geometry"], facecolor="#e9dfcd", edgecolor="#4d4d4d",
         linewidth=0.7, zorder=2)

    ax.plot(SITE_LON, SITE_LAT, marker="*", ms=10, mfc="#c0392b",
            mec="#7b241c", mew=0.5, zorder=6)
    ax.annotate("Huaxing Farm\nChangji", xy=(SITE_LON, SITE_LAT),
                xytext=(12, -26), textcoords="offset points",
                fontsize=7.2, ha="left", va="top", zorder=7,
                arrowprops=dict(arrowstyle="-", lw=0.5, color="#555555",
                                shrinkA=1, shrinkB=3))

    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_aspect(1.0 / math.cos(math.radians(MEAN_LAT)))

    xt = list(range(75, 100, 5))
    yt = list(range(35, 50, 5))
    ax.set_xticks(xt)
    ax.set_yticks(yt)
    ax.set_xticklabels([f"{v}°E" for v in xt])
    ax.set_yticklabels([f"{v}°N" for v in yt])
    ax.tick_params(labelsize=6.3, length=2.0, width=0.4, pad=1.5,
                   color="#777777")
    ax.grid(color="#bdbdbd", lw=0.35, ls=(0, (2, 2)), zorder=0)

    for s in ax.spines.values():
        s.set_linewidth(0.6)
        s.set_color("#555555")

    # 500 km scale bar at the latitude of the site
    km = 500.0
    dlon = km / (111.32 * math.cos(math.radians(SITE_LAT)))
    x0, y0 = 74.0, 34.3
    ax.plot([x0, x0 + dlon], [y0, y0], color="#333333", lw=1.2, zorder=8,
            solid_capstyle="butt")
    ax.plot([x0, x0], [y0 - 0.25, y0 + 0.25], color="#333333", lw=1.0, zorder=8)
    ax.plot([x0 + dlon, x0 + dlon], [y0 - 0.25, y0 + 0.25],
            color="#333333", lw=1.0, zorder=8)
    ax.text(x0 + dlon / 2, y0 + 0.55, "500 km", fontsize=6.3, ha="center",
            va="bottom", color="#333333", zorder=8)

    ax.text(0.02, 0.98, "Xinjiang, China", transform=ax.transAxes,
            fontsize=7.8, ha="left", va="top", color="#333333")
    ax.text(0.02, 0.92, "schematic location", transform=ax.transAxes,
            fontsize=6.3, ha="left", va="top", color="#777777", style="italic")

    fig.savefig(OUT, dpi=400)
    plt.close(fig)
    print("->", OUT)


if __name__ == "__main__":
    main()
