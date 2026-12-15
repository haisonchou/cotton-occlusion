import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Repeat the reference 24 views with 10 plant-level seeds (B2)."""

import math

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics
from cotton.detect import detection_metrics

RES = 384
ELS = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
AZ = (0.0, 45.0, 90.0, 135.0)
SEEDS = tuple(range(10))


def main():
    f = read_field(DATA)
    f_px = 0.5 * RES / np.tan(np.radians(45.0) / 2.0)
    raw = []
    for seed in SEEDS:
        p = field_params(f, topping=15)
        p.defoliation = 0.0
        p.seed = seed
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for az in AZ:
            for el in ELS:
                cam = pose_grid([az], [el], [1.6], tgt)[0]
                _, _, cov = render_id(tris, tri, cam, RES, RES)
                m = openness_metrics(org, cov)
                md = detection_metrics(org, cov, cam, f_px, 0.2, 80.0)
                if m is None or md is None:
                    continue
                raw.append(dict(seed=seed, az=az, el=el, OB=m["OB"], T=m["T"],
                                V=m["V"], T_count=m["T_count"],
                                OBb=m["OBb"], V_count=md["V_count"], V_det=md["V_det"],
                                OB_count=md["OB_count"], OB_det=md["OB_det"],
                                n_open=m["n_open"], n_boll=m["n_boll"]))
        print("  seed", seed)
    r = pd.DataFrame(raw)
    r.to_csv(os.path.join(OUT, "seed_raw.csv"), index=False)

    met = ["OB", "OBb", "OB_count", "OB_det"]
    g = r.groupby(["az", "el"])[met]
    s = g.mean().add_suffix("_mean")
    s["n"] = g.size()
    for m in met:
        sd = g.std(ddof=1)[m]
        s[m + "_sd"] = sd
        s[m + "_lo"] = g.mean()[m] - 1.96 * sd / np.sqrt(g.size())
        s[m + "_hi"] = g.mean()[m] + 1.96 * sd / np.sqrt(g.size())
    s = s.reset_index()
    s.to_csv(os.path.join(OUT, "seed_intervals.csv"), index=False)

    # mirror check: 45 vs 135 at 60 degrees
    m = s[(s.el == 60.0) & (s.az.isin([45.0, 135.0]))]
    print("\nmirror check (60 deg):")
    print(m[["az", "OB_mean", "OB_lo", "OB_hi"]].round(3).to_string(index=False))
    print("\nnadir mean OB across seeds/headings:",
          round(float(r[r.el == 90.0]["OB"].mean()), 3))
    print("max per-view SD:", round(float(s["OB_sd"].max()), 3))
    print(f"-> {len(r)} rows, {len(s)} view intervals")


if __name__ == "__main__":
    main()
