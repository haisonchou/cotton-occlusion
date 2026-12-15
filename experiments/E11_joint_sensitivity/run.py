import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Joint parameter sensitivity at 90/60/45/30 degrees, including 45-across (B3).

A 60-sample Latin hypercube over leaf length, internode length, leaf pitch and
branch angle, stratified over the three topping nodes.  The reference canopy is
topped at 15 and the intact canopy is used.
"""

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
N = 60
VIEWS = [(0.0, 90.0), (0.0, 60.0), (0.0, 45.0), (0.0, 30.0), (90.0, 45.0)]


def lhs(rng, n, lo, hi):
    edges = np.linspace(lo, hi, n + 1)
    vals = rng.uniform(edges[:-1], edges[1:])
    rng.shuffle(vals)
    return vals


def main():
    f = read_field(DATA)
    base = field_params(f, topping=15)
    rng = np.random.default_rng(0)
    lf = lhs(rng, N, 0.8, 1.2)
    inter = lhs(rng, N, 0.8, 1.2)
    pitch = lhs(rng, N, -15.0, 15.0)
    branch = lhs(rng, N, -15.0, 15.0)
    topping = np.tile([12, 15, 18], N // 3)
    rng.shuffle(topping)

    sample_rows = []
    for i in range(N):
        p = field_params(f, topping=int(topping[i]))
        p.defoliation = 0.0
        p.seed = 0
        p.leaf_len = base.leaf_len * lf[i]
        p.internode_len = base.internode_len * inter[i]
        p.leaf_pitch = base.leaf_pitch + pitch[i]
        p.branch_angle_u = base.branch_angle_u + branch[i]
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        sample_rows.append(dict(sample=i, topping=int(topping[i]),
                                leaf_scale=lf[i], internode_scale=inter[i],
                                leaf_pitch=p.leaf_pitch,
                                branch_angle=p.branch_angle_u))
        for az, el in VIEWS:
            cam = pose_grid([az], [el], [1.6], tgt)[0]
            _, _, cov = render_id(tris, tri, cam, RES, RES)
            m = openness_metrics(org, cov)
            sample_rows[-1].update({})
            if m is None:
                continue
            sample_rows.append  # no-op to keep structure explicit
            sample_rows[-1].setdefault("ob", {})
            sample_rows[-1]["ob"][f"{az:g}_{el:g}"] = m["OB"]
        if (i + 1) % 10 == 0:
            print("  sample", i + 1)
    # Flatten to one row per sample/view.
    rows = []
    for s in sample_rows:
        for k, v in s.pop("ob").items():
            az, el = (float(x) for x in k.split("_"))
            rows.append({**s, "az": az, "el": el, "OB": v})
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "joint_ob.csv"), index=False)
    pd.DataFrame(sample_rows).to_csv(os.path.join(OUT, "joint_samples.csv"), index=False)

    q = (df.groupby(["az", "el"])["OB"]
         .quantile([0.05, 0.25, 0.5, 0.75, 0.95]).unstack().reset_index())
    q.columns = ["az", "el", "p05", "p25", "p50", "p75", "p95"]
    q.to_csv(os.path.join(OUT, "joint_quantiles.csv"), index=False)
    print("\nquantiles:")
    print(q.round(2).to_string(index=False))
    print(f"-> {len(df)} view rows")


if __name__ == "__main__":
    main()
