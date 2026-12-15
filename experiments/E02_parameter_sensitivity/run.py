import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Parameter sensitivity around the field-calibrated baseline (E06: 384 px ok)."""
import numpy as np
import pandas as pd
from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
ELS = (90.0, 60.0)
def variants(p):
    """Perturbations expressed relative to the calibrated baseline of this run."""
    return {
        "baseline": {},
        "leaf_len -20%": dict(leaf_len=p.leaf_len * 0.8),
        "leaf_len +20%": dict(leaf_len=p.leaf_len * 1.2),
        "leaf_pitch -15": dict(leaf_pitch=p.leaf_pitch - 15),
        "leaf_pitch +15": dict(leaf_pitch=p.leaf_pitch + 15),
        "internode -20%": dict(internode_len=p.internode_len * 0.8),
        "internode +20%": dict(internode_len=p.internode_len * 1.2),
        "branch_angle -15": dict(branch_angle_u=p.branch_angle_u - 15),
        "branch_angle +15": dict(branch_angle_u=p.branch_angle_u + 15),
        "no jitter": dict(jitter=False),
    }

if __name__ == "__main__":
    f = read_field(DATA)
    rows = []
    base = field_params(f, topping=15)
    for name, ov in variants(base).items():
        for topping in (12, 15, 18):
            p = field_params(f, topping=topping)
            p.defoliation = 0.0
            for k, v in ov.items():
                setattr(p, k, v)
            org = build_canopy(p, 1150.0)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            for el in ELS:
                cam = pose_grid([0.0], [el], [1.6], tgt)[0]
                _, _, cov = render_id(tris, tri, cam, RES, RES)
                m = openness_metrics(org, cov)
                rows.append(dict(variant=name, topping=topping, el=el,
                                 OB=m["OB"] if m else np.nan, height=h))
        print(" ", name)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "sensitivity.csv"), index=False)
    piv = df[df.el == 90].pivot_table(index="variant", columns="topping", values="OB")
    print(piv.round(2).to_string())
    print("\nrange by topping (nadir):")
    for t in (12, 15, 18):
        col = piv[t]
        print(f"  topping {t}: {col.min():.2f} - {col.max():.2f}")
