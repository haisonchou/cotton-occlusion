"""E24 - leaf-area matching against the real images (R5-E6).

At the 30 July state the model green frame share is lower than the image, and
the W/(W+G) ratio is about 3.4.  Here we increase leaf length and ask how much
leaf area is needed to match the image green fraction, and how that changes
nadir / 45-along OB.  Both camera models are tested; leaf number and boll
number are held fixed (boll number is about 21% above the harvest-quadrat mean).

    python experiments/E24_leaf_area_match/run.py
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

from scripts.fieldcal import read_field, field_params, thermal_time
from cotton.model import build_canopy, to_triangles, in_row_spacing
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
SCALES = (1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0)
DATES = (("2024-06-30", 0.0), ("2024-07-30", 0.0))
VIEWS = ((0.0, 90.0), (0.0, 45.0))


def main():
    f = read_field(DATA)
    img = pd.read_csv(os.path.join(
        ROOT, "experiments", "E25_uav_composition", "out", "e05_measured.csv")
    ).set_index("date")
    rows = []
    for date, defol in DATES:
        tt = thermal_time(DATA, date)
        target_green = float(img.loc[date, "green"])
        target_white = float(img.loc[date, "white"])
        for scale in SCALES:
            p = field_params(f, topping=15)
            p.defoliation = defol
            p.seed = 0
            p.leaf_len = p.leaf_len * scale
            org = build_canopy(p, tt)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            leaf_area = sum(o.area for o in org if o.kind == "leaf")
            ground = p.n_rows * p.n_per_row * p.row_spacing * in_row_spacing(p)
            for cam, dist, fov in CAMS:
                for az, el in VIEWS:
                    cam_obj = pose_grid([az], [el], [dist], tgt, fov_y_deg=fov)[0]
                    idb, _, cov = render_id(tris, tri, cam_obj, RES, RES)
                    px = np.bincount(idb[idb >= 0].astype(int), minlength=len(org))
                    op = sum(px[i] for i, o in enumerate(org)
                             if o.kind == "boll" and o.stage == 3)
                    gr = sum(px[i] for i, o in enumerate(org) if o.kind == "leaf")
                    m = openness_metrics(org, cov)
                    w, g = op / RES ** 2, gr / RES ** 2
                    rows.append(dict(
                        date=date, tt=tt, defoliation=defol, camera=cam,
                        leaf_scale=scale, LAI=leaf_area / ground,
                        az=az, el=el, model_white=w, model_green=g,
                        model_wg=w / max(w + g, 1e-12), OB=m["OB"],
                        T=m["T"], T_count=m["T_count"],
                        image_white=target_white, image_green=target_green,
                        image_wg=target_white / max(target_white + target_green, 1e-12),
                    ))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "leaf_area_match.csv"), index=False)

    # For each date/camera, find the leaf scale whose nadir green fraction is
    # closest to the image green fraction and report the interpolated match.
    fit = []
    for (date, camera), g in df[df.el == 90.0].groupby(["date", "camera"]):
        g = g.sort_values("leaf_scale")
        target = g.image_green.iloc[0]
        best = g.loc[(g.model_green - target).abs().idxmin()]
        fit.append(dict(date=date, camera=camera, image_green=target,
                        best_leaf_scale=best.leaf_scale,
                        model_green=best.model_green, model_white=best.model_white,
                        model_wg=best.model_wg,
                        image_white=best.image_white, image_wg=best.image_wg,
                        wg_ratio=best.model_wg / best.image_wg,
                        OB_nadir=best.OB))
    fit = pd.DataFrame(fit)
    fit.to_csv(os.path.join(OUT, "leaf_area_match_fit.csv"), index=False)
    print(fit.round(3).to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
