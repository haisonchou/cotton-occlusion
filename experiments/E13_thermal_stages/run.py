import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Thermal-time stages (20/50/60/80% open) and decision-level conversion (B5/B6)."""

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params, read_weather, thermal_time
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
VIEWS = [(0.0, 90.0), (0.0, 45.0), (90.0, 45.0)]
STAGES = {"20pct": 1000.0, "50pct": 1150.0, "60pct": 1200.0, "80pct": 1300.0}


def open_fraction(org):
    b = [o for o in org if o.kind == "boll"]
    return sum(o.stage == 3 for o in b) / max(len(b), 1)


def date_for_tt(w, tt):
    off = float(w.loc[w.date < pd.Timestamp("2024-04-20"), "tt"].iloc[-1])
    sub = w[w.tt - off >= tt]
    return sub.date.iloc[0] if len(sub) else pd.NaT


def main():
    f = read_field(DATA)
    rows = []
    for name, tt in STAGES.items():
        p = field_params(f, topping=15)
        p.defoliation = 0.0
        org = build_canopy(p, tt)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for az, el in VIEWS:
            cam = pose_grid([az], [el], [1.6], tgt)[0]
            _, _, cov = render_id(tris, tri, cam, RES, RES)
            m = openness_metrics(org, cov)
            rows.append(dict(stage=name, tt=tt, az=az, el=el, T_count=m["T_count"],
                             T=m["T"], V=m["V"], OB=m["OB"]))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "thermal_stages.csv"), index=False)

    # Decision-level translation at 40% and 60% open (TT 1100 and 1200).
    w = read_weather(DATA)
    dec_tt = {"40pct": 1100.0, "60pct": 1200.0}
    # T_count slope near the thresholds (model: 0.2 at 1000, 0.8 at 1300).
    slope = (0.8 - 0.2) / (1300.0 - 1000.0)
    dec = []
    for name, tt in dec_tt.items():
        p = field_params(f, topping=15)
        p.defoliation = 0.0
        org = build_canopy(p, tt)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        base_t = date_for_tt(w, tt)
        for az, el in VIEWS:
            cam = pose_grid([az], [el], [1.6], tgt)[0]
            _, _, cov = render_id(tris, tri, cam, RES, RES)
            m = openness_metrics(org, cov)
            err = m["V"] - m["T_count"]
            # If V underestimates T_count, the reading reaches a threshold later:
            # the true target must be raised by -err, i.e. TT must move by -err/slope.
            dtt = -err / slope
            shifted_t = date_for_tt(w, max(0.0, tt + dtt))
            days = (shifted_t - base_t).days if pd.notna(shifted_t) and pd.notna(base_t) else np.nan
            dec.append(dict(threshold=name, tt=tt, date=str(base_t.date()) if pd.notna(base_t) else "",
                            az=az, el=el, T_count=m["T_count"], V=m["V"],
                            err_pp=err * 100.0, tt_shift=dtt, days_shift=days))
    dd = pd.DataFrame(dec)
    dd.to_csv(os.path.join(OUT, "decision_conversion.csv"), index=False)
    print(df.round(3).to_string(index=False))
    print("\ndecision conversion:")
    print(dd.round(2).to_string(index=False))
    print("-> thermal_stages.csv, decision_conversion.csv")


if __name__ == "__main__":
    main()
