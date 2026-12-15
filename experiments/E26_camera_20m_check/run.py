"""E26 - 20 m orthomosaic vs close/far camera predictions at three dates (R5-E10).

Uses the E25 image shares (plot strips, full resolution) and the same dates /
thermal times / defoliation settings as E05.  This is a nadir consistency check,
not an oblique validation.

    python experiments/E26_camera_20m_check/run.py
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
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
DATES = (("2024-06-30", 0.00), ("2024-07-30", 0.00), ("2024-09-30", 0.95))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))


def model_composition(p, tt, distance, fov):
    org = build_canopy(p, tt)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = [0.0, 0.0, h * 0.55]
    cam = pose_grid([0.0], [90.0], [distance], tgt, fov_y_deg=fov)[0]
    idb, _, cov = render_id(tris, tri, cam, RES, RES)
    pix = np.bincount(idb[idb >= 0].astype(int), minlength=len(org))
    op = sum(pix[i] for i, o in enumerate(org) if o.kind == "boll" and o.stage == 3)
    gr = sum(pix[i] for i, o in enumerate(org) if o.kind == "leaf")
    white, green = op / RES ** 2, gr / RES ** 2
    return dict(white=white, green=green,
                wg=white / max(white + green, 1e-12),
                T_count=openness_metrics(org, cov)["T_count"])


def main():
    f = read_field(DATA)
    img = pd.read_csv(os.path.join(
        ROOT, "experiments", "E25_uav_composition", "out", "e05_measured.csv"))
    img = img.set_index("date")
    rows = []
    for date, defol in DATES:
        tt = thermal_time(DATA, date)
        p = field_params(f)
        p.defoliation = defol
        p.seed = 0
        for cam, dist, fov in CAMS:
            m = model_composition(p, tt, dist, fov)
            iw = float(img.loc[date, "white"])
            ig = float(img.loc[date, "green"])
            rows.append(dict(
                date=date, camera=cam, tt=tt, model_white=m["white"],
                model_green=m["green"], model_wg=m["wg"],
                image_white=iw, image_green=ig,
                image_wg=iw / max(iw + ig, 1e-12),
                white_ratio=m["white"] / max(iw, 1e-12),
                green_ratio=m["green"] / max(ig, 1e-12),
                wg_ratio=m["wg"] / max(iw / max(iw + ig, 1e-12), 1e-12),
            ))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "camera_20m_check.csv"), index=False)
    print(df.round(3).to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
