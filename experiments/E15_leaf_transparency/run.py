import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Normal render versus a leaf-transparent counterfactual (B8).

In the counterfactual, non-leaf organs are rendered first; leaf pixels are
added only where no non-leaf organ is present.  Leaves therefore stop occluding
bolls and stems, while leaf area still enters T and still occupies pixels where
it is the last thing seen before the background.
"""

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
VIEWS = [(0.0, 90.0), (0.0, 60.0), (0.0, 45.0), (0.0, 15.0), (90.0, 45.0)]


def transparent_leaf_cov(org, tris, tri, cam):
    tri = np.asarray(tri)
    leaf = np.array([i for i, o in enumerate(org) if o.kind == "leaf"])
    is_leaf = np.isin(tri, leaf)
    ida, _, _ = render_id(tris[~is_leaf], tri[~is_leaf], cam, RES, RES)
    idb, _, _ = render_id(tris[is_leaf], tri[is_leaf], cam, RES, RES)
    final = np.where(ida >= 0, ida, idb)
    return np.bincount(final[final >= 0].ravel(), minlength=len(org)).astype(np.int64)


def main():
    f = read_field(DATA)
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    org = build_canopy(p, 1150.0)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])
    rows = []
    for az, el in VIEWS:
        cam = pose_grid([az], [el], [1.6], tgt)[0]
        _, _, cov = render_id(tris, tri, cam, RES, RES)
        normal = openness_metrics(org, cov)
        covt = transparent_leaf_cov(org, tris, tri, cam)
        trans = openness_metrics(org, covt)
        rows.append(dict(az=az, el=el, OB_normal=normal["OB"], OB_leaf_transparent=trans["OB"],
                         OBb_normal=normal["OBb"], OBb_transparent=trans["OBb"],
                         V_normal=normal["V"], V_transparent=trans["V"],
                         T=normal["T"], T_count=normal["T_count"]))
        print(f"  el {el:5.1f} az {az:3.0f}: OB {normal['OB']:.3f} -> {trans['OB']:.3f}")
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "leaf_transparency.csv"), index=False)
    print("-> leaf_transparency.csv")


if __name__ == "__main__":
    main()
