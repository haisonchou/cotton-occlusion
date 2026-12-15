import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Vertical distribution of open/closed bolls and their visibility (B10)."""

import math

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id
from cotton.detect import boll_geometry

RES = 384
STAGES = {"20pct": 1000.0, "50pct": 1150.0, "80pct": 1300.0}
VIEWS = {"nadir": (0.0, 90.0), "along45": (0.0, 45.0)}


def main():
    f = read_field(DATA)
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    rows = []
    for stage, tt in STAGES.items():
        org = build_canopy(p, tt)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        bolls = [(i, o) for i, o in enumerate(org) if o.kind == "boll"]
        vis = {}
        for name, (az, el) in VIEWS.items():
            cam = pose_grid([az], [el], [1.6], tgt)[0]
            _, _, cov = render_id(tris, tri, cam, RES, RES)
            geo = {i: a for i, z, r, a, st in boll_geometry(org, cam, f_px=0.5 * RES / math.tan(math.radians(45) / 2))}
            vis[name] = {i: (cov[i] / max(geo.get(i, 1), 1e-6) > 0.01) for i, _ in bolls}
        for i, o in bolls:
            z = float(o.verts[:, 2].mean())
            rows.append(dict(stage=stage, tt=tt, organ=i, height=z,
                             open=int(o.stage == 3),
                             bin=int(min(3, max(0, math.floor(z / 0.2)))),
                             vis_nadir=bool(vis["nadir"].get(i, False)),
                             vis_along45=bool(vis["along45"].get(i, False))))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "bolls_long.csv"), index=False)
    s = (df.groupby(["stage", "bin", "open"])
         .agg(n=("organ", "size"), vis_nadir=("vis_nadir", "sum"),
              vis_along45=("vis_along45", "sum"))
         .reset_index())
    s.to_csv(os.path.join(OUT, "boll_distribution.csv"), index=False)
    print(s.to_string(index=False))
    print("-> bolls_long.csv, boll_distribution.csv")


if __name__ == "__main__":
    main()
