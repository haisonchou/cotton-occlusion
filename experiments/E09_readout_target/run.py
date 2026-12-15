import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Three readouts scored against the same agronomic target T_count (B1).

Pixel share, oracle count and detector share are computed on identical renders
and compared in percentage points to T_count = n_open / n_boll.  A detector
threshold grid (visible fraction 10/20/40%, projected area 40/80/160 px2) is
written alongside the reference-threshold rows.
"""

import math

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics
from cotton.detect import detection_metrics

RES = 384
ELS = (90.0, 60.0, 45.0, 30.0, 15.0)
AZ = (0.0, 90.0)
DEFOL = (0.0, 0.3, 0.6, 0.9)
TOPPING = (12, 15, 18)
PHI = (0.1, 0.2, 0.4)
AMIN = (40.0, 80.0, 160.0)


def main():
    f = read_field(DATA)
    f_px = 0.5 * RES / math.tan(math.radians(45.0) / 2.0)
    rows = []
    thr_rows = []
    for topping in TOPPING:
        for defol in DEFOL:
            p = field_params(f, topping=topping)
            p.defoliation = defol
            org = build_canopy(p, 1150.0)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            for az in AZ:
                for el in ELS:
                    cam = pose_grid([az], [el], [1.6], tgt)[0]
                    _, _, cov = render_id(tris, tri, cam, RES, RES)
                    ma = openness_metrics(org, cov)
                    md = detection_metrics(org, cov, cam, f_px, 0.2, 80.0)
                    if ma is None or md is None:
                        continue
                    tcount = ma["T_count"]
                    rows.append(dict(
                        topping=topping, defoliation=defol, az=az, el=el,
                        T=ma["T"], T_count=tcount, V=ma["V"],
                        V_count=md["V_count"], V_det=md["V_det"],
                        OB_area=ma["OB"], OB_count=md["OB_count"], OB_det=md["OB_det"],
                        n_open=ma["n_open"], n_boll=ma["n_boll"],
                        n_detected=md["n_detected"],
                        err_area_vs_T_pp=(ma["V"] - ma["T"]) * 100.0,
                        err_area_vs_Tcount_pp=(ma["V"] - tcount) * 100.0,
                        err_count_vs_Tcount_pp=(md["V_count"] - tcount) * 100.0,
                        err_det_vs_Tcount_pp=(md["V_det"] - tcount) * 100.0,
                    ))
                    for phi in PHI:
                        for amin in AMIN:
                            mt = detection_metrics(org, cov, cam, f_px, phi, amin)
                            if mt is None:
                                continue
                            thr_rows.append(dict(
                                topping=topping, defoliation=defol, az=az, el=el,
                                phi_min=phi, a_min=amin,
                                V_det=mt["V_det"], OB_det=mt["OB_det"],
                                n_detected=mt["n_detected"],
                                err_det_vs_Tcount_pp=(mt["V_det"] - tcount) * 100.0,
                            ))
        print("  topping", topping)
    df = pd.DataFrame(rows)
    tf = pd.DataFrame(thr_rows)
    df.to_csv(os.path.join(OUT, "readout_target.csv"), index=False)
    tf.to_csv(os.path.join(OUT, "detector_thresholds.csv"), index=False)

    def summary(d, name):
        return dict(
            subset=name,
            n=len(d),
            area_vs_T_mean_pp=d["err_area_vs_T_pp"].mean(),
            area_vs_T_mae_pp=d["err_area_vs_T_pp"].abs().mean(),
            area_vs_Tcount_mean_pp=d["err_area_vs_Tcount_pp"].mean(),
            area_vs_Tcount_mae_pp=d["err_area_vs_Tcount_pp"].abs().mean(),
            count_vs_Tcount_mean_pp=d["err_count_vs_Tcount_pp"].mean(),
            count_vs_Tcount_mae_pp=d["err_count_vs_Tcount_pp"].abs().mean(),
            det_vs_Tcount_mean_pp=d["err_det_vs_Tcount_pp"].mean(),
            det_vs_Tcount_mae_pp=d["err_det_vs_Tcount_pp"].abs().mean(),
        )

    ref = df[(df.topping == 15) & (df.defoliation == 0.0) & (df.az == 0.0)]
    sums = pd.DataFrame([summary(df, "all_grid"), summary(ref, "reference_el"),
                         summary(ref[ref.el == 90.0], "reference_nadir"),
                         summary(ref[ref.el == 45.0], "reference_45"),
                         summary(ref[ref.el == 60.0], "reference_60")])
    sums.to_csv(os.path.join(OUT, "readout_summary.csv"), index=False)
    print("\nsummary (percentage points vs T_count):")
    print(sums[["subset", "n", "area_vs_Tcount_mean_pp", "area_vs_Tcount_mae_pp",
                "count_vs_Tcount_mean_pp", "det_vs_Tcount_mean_pp"]].round(2).to_string(index=False))
    print(f"-> {len(df)} view rows, {len(tf)} threshold rows")


if __name__ == "__main__":
    main()
