"""Compact three-elevation plate for Fig. 3 (fig02_sweep3.png).

Regenerates the figure from the current D9 canopy. The panels show only the
elevation, without OB labels; OB values are printed for reference and the full
elevation trend is plotted in Fig. 4(a). Run from the repository root:

    python experiments/E07_visual_assets/make_fig_sweep3.py
"""

import math
import os
import sys

import numpy as np
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))

from cotton.plotstyle import use_paper_style, panel_title, W_FULL  # noqa: E402
from scripts.fieldcal import read_field, field_params                # noqa: E402
from cotton.model import build_canopy, to_triangles                 # noqa: E402
from cotton.render import pose_grid, render_id, openness_metrics     # noqa: E402

use_paper_style()

DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
FIG = os.path.join(ROOT, "results", "figures", "fig02_sweep3.png")

RES = 512
CROP = 0.06
DIST = 1.60
PALETTE = {"stem": (0.42, 0.31, 0.18), "branch": (0.50, 0.37, 0.22),
           "leaf": (0.16, 0.36, 0.12)}


def paint(organs, idb, res):
    rgb = np.ones((res, res, 3)) * 0.88
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        if o.kind == "boll":
            rgb[m] = (0.95, 0.94, 0.89) if o.stage == 3 else (0.62, 0.72, 0.34)
        else:
            rgb[m] = PALETTE.get(o.kind, (0.5, 0.5, 0.5))
    return rgb


def crop(img):
    h = img.shape[0]
    a, b = int(h * CROP), int(h * (1 - CROP))
    return img[a:b, a:b]


def main():
    f = read_field(DATA)
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    org = build_canopy(p, 1150.0)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])

    fig, axes = plt.subplots(1, 3, figsize=(W_FULL, 2.45),
                             gridspec_kw=dict(wspace=0.03))
    for ax, el in zip(axes, (90.0, 60.0, 15.0)):
        cam = pose_grid([0.0], [el], [DIST], tgt)[0]
        idb, _, cov = render_id(tris, tri, cam, RES, RES)
        m = openness_metrics(org, cov)
        ax.imshow(crop(paint(org, idb, RES)))
        panel_title(ax, f"{el:.0f}$^\\circ$")
        ax.axis("off")
        print(f"el {el:.0f}: OB {m['OB']:.4f} (not shown)")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.93, bottom=0.01)
    fig.savefig(FIG, dpi=300)
    plt.close(fig)
    print("->", FIG)


if __name__ == "__main__":
    main()
