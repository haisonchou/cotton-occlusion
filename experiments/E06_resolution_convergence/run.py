import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""OB versus render resolution for one configuration."""
import math
import numpy as np
import pandas as pd
from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = (128, 192, 256, 384, 512, 768)
ELS = (90.0, 45.0)

if __name__ == "__main__":
    f = read_field(DATA)
    rows = []
    for res in RES:
        p = field_params(f)
        p.defoliation = 0.0
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for el in ELS:
            cam = pose_grid([0.0], [el], [1.6], tgt)[0]
            _, _, cov = render_id(tris, tri, cam, res, res)
            m = openness_metrics(org, cov)
            rows.append(dict(res=res, el=el, OB=m["OB"] if m else np.nan))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "convergence.csv"), index=False)
    print(df.pivot(index="res", columns="el", values="OB").round(3).to_string())
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(3.8, 2.8))
    for el, g in df.groupby("el"):
        ax.plot(g.res, g.OB, marker="o", ms=4, label=f"elevation {el:g}")
    ax.axhline(1.0, ls="--", c="k", lw=0.8)
    ax.set_xlabel("render resolution (px)")
    ax.set_ylabel("occlusion bias OB")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_convergence.png"), dpi=220)
