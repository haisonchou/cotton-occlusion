import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Plot-size / periodic-boundary check: 2x7 vs 4x7, 4x14 and 2x14 (C2).

R5 extension (E18): 10 seeds and both camera models are added.  The original
single-seed close table (boundary.csv) is kept for T22; the extended raw and
summary go to boundary_seeds.csv / boundary_seeds_summary.csv.
"""

import math

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
ELS = (90.0, 60.0, 45.0, 30.0, 15.0)
CONFIGS = [(2, 7), (4, 7), (2, 14), (4, 14)]
SEEDS = tuple(range(10))
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))


def main():
    f = read_field(DATA)
    rows = []
    for n_rows, n_per_row in CONFIGS:
        p = field_params(f, topping=15)
        p.defoliation = 0.0
        p.seed = 0
        p.n_rows = n_rows
        p.n_per_row = n_per_row
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for el in ELS:
            cam = pose_grid([0.0], [el], [1.6], tgt)[0]
            _, _, cov = render_id(tris, tri, cam, RES, RES)
            m = openness_metrics(org, cov)
            rows.append(dict(n_rows=n_rows, n_per_row=n_per_row,
                             n_plants=n_rows * n_per_row,
                             el=el, OB=m["OB"], T=m["T"], V=m["V"],
                             T_count=m["T_count"]))
            print(n_rows, n_per_row, el, round(m["OB"], 3))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "boundary.csv"), index=False)

    # R5 extension: 10 seeds x both cameras.
    ext = []
    for n_rows, n_per_row in CONFIGS:
        for seed in SEEDS:
            p = field_params(f, topping=15)
            p.defoliation = 0.0
            p.seed = seed
            p.n_rows = n_rows
            p.n_per_row = n_per_row
            org = build_canopy(p, 1150.0)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            for cam, dist, fov in CAMS:
                for el in ELS:
                    pcam = pose_grid([0.0], [el], [dist], tgt, fov_y_deg=fov)[0]
                    _, _, cov = render_id(tris, tri, pcam, RES, RES)
                    m = openness_metrics(org, cov)
                    ext.append(dict(n_rows=n_rows, n_per_row=n_per_row,
                                    n_plants=n_rows * n_per_row, seed=seed,
                                    camera=cam, el=el, OB=m["OB"], T=m["T"],
                                    V=m["V"], T_count=m["T_count"]))
        print("  extended config", n_rows, n_per_row)
    ext = pd.DataFrame(ext)
    ext.to_csv(os.path.join(OUT, "boundary_seeds.csv"), index=False)
    summ = []
    for keys, g in ext.groupby(["n_rows", "n_per_row", "camera", "el"]):
        sd = g.OB.std(ddof=1)
        summ.append(dict(n_rows=keys[0], n_per_row=keys[1], camera=keys[2],
                         el=keys[3], n=len(g), OB_mean=g.OB.mean(), OB_sd=sd,
                         OB_lo=g.OB.mean() - 1.96 * sd / math.sqrt(len(g)),
                         OB_hi=g.OB.mean() + 1.96 * sd / math.sqrt(len(g))))
    pd.DataFrame(summ).to_csv(os.path.join(OUT, "boundary_seeds_summary.csv"), index=False)
    print("-> boundary.csv, boundary_seeds.csv, boundary_seeds_summary.csv")


if __name__ == "__main__":
    main()
