import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Three readouts on identical renders, with the masks that produce them.

Besides the CSV, this saves one three-panel figure: the same frame seen as
pixel share, as a count of visible bolls, and as a detector would report it.
"""

import math

import argparse

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from cotton.plotstyle import use_paper_style, panel_title, W_FULL

use_paper_style()

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics
from cotton.detect import detection_metrics, boll_geometry

RES = 384
ELS = (90.0, 60.0, 45.0, 30.0, 15.0)
AZ = (0.0, 90.0)
DEFOL = (0.0, 0.3, 0.6, 0.9)
PHI_MIN, A_MIN = 0.2, 80.0


def masks(org, idb, cov, cam, f_px):
    """Return (area, count, detector) RGB masks for one frame."""
    res = idb.shape[0]
    area = np.zeros((res, res, 3))
    count = np.zeros((res, res, 3))
    det = np.zeros((res, res, 3))
    geo = {i: (z, r, a, st) for i, z, r, a, st in boll_geometry(org, cam, f_px)}
    for i, o in enumerate(org[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        if o.kind == "boll":
            openb = o.stage == 3
            if openb:
                area[m] = (1.0, 0.78, 0.25)
            count[m] = (1.0, 0.55, 0.10) if openb else (0.45, 0.62, 0.30)
            z, r, a_full, st = geo.get(i, (1, 0, 1, o.stage))
            avis = float(cov[i]) if i < len(cov) else 0.0
            phi = min(1.0, avis / max(a_full, 1e-6))
            if phi > 0.01 and a_full >= A_MIN and phi >= PHI_MIN:
                det[m] = (1.0, 0.55, 0.10) if openb else (0.45, 0.62, 0.30)
        else:
            grey = (0.16, 0.36, 0.12) if o.kind == "leaf" else (0.42, 0.31, 0.18)
            for img in (count, det):
                img[m] = np.array(grey) * 0.35
    return area, count, det


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure-only", action="store_true")
    args = ap.parse_args()

    f = read_field(DATA)
    f_px = 0.5 * RES / math.tan(math.radians(45.0) / 2.0)
    rows = []
    for topping in ((12, 15, 18) if not args.figure_only else ()):
        for defol in DEFOL:
            p = field_params(f, topping=topping)
            p.defoliation = defol
            org = build_canopy(p, 1150.0)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            for az in AZ:
                for el in ELS:
                    cam = pose_grid([az], [el], [1.6], tgt)[0]
                    _, _, cov = render_id(tris, tri, cam, RES, RES)
                    ma = openness_metrics(org, cov)
                    md = detection_metrics(org, cov, cam, f_px, PHI_MIN, A_MIN)
                    rows.append(dict(topping=topping, defoliation=defol, az=az, el=el,
                                     OB_area=ma["OB"], OB_count=md["OB_count"],
                                     OB_det=md["OB_det"], n_det=md["n_detected"],
                                     n_boll=md["n_boll"]))
        print("  topping", topping)
    if not args.figure_only:
        pd.DataFrame(rows).to_csv(os.path.join(OUT, "readouts.csv"), index=False)

    # three-panel mask figure for one illustrative frame
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    org = build_canopy(p, 1150.0)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    cam = pose_grid([0.0], [60.0], [1.6], np.array([0.0, 0.0, h * 0.55]))[0]
    idb, _, cov = render_id(tris, tri, cam, RES, RES)
    ma = openness_metrics(org, cov)
    md = detection_metrics(org, cov, cam, f_px, PHI_MIN, A_MIN)
    a, c, d = masks(org, idb, cov, cam, f_px)

    fig, axes = plt.subplots(1, 3, figsize=(W_FULL, 2.4),
                             gridspec_kw=dict(wspace=0.03))
    titles = ["(a) pixel share", "(b) boll count", "(c) detector"]
    for ax, img, t in zip(axes, (a, c, d), titles):
        ax.imshow(img)
        panel_title(ax, t, fontsize=17)
        ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.02)
    fig.savefig(os.path.join(OUT, "readout_masks.png"))

    if args.figure_only:
        print("-> readout_masks.png")
        return
    df = pd.DataFrame(rows)
    print("\nnadir means by topping:")
    print(df[df.el == 90].groupby("topping")[["OB_area", "OB_count", "OB_det"]]
          .mean().round(2).to_string())
    print("-> readouts.csv, readout_masks.png")


if __name__ == "__main__":
    main()
