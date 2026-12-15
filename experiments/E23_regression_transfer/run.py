"""E23 - parameterized OB regression: within-view vs cross-view/cross-camera (R5-E5).

Uses the 100 E19 joint samples (same canopy parameters, both cameras and six
views).  Fits OB on canopy parameters (leaf_scale, internode_scale, leaf_pitch,
branch_angle, topping, LAI) and compares within-view R^2 with transfer to other
views/cameras.  This is a diagnostic for parameterized correction, not a
deployable RGB regressor (the features are canopy measurements).

    python experiments/E23_regression_transfer/run.py
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, in_row_spacing
from cotton.render import pose_grid, render_id, openness_metrics

E19 = os.path.join(ROOT, "experiments", "E19_camera_model", "out")
FEATURES = ["leaf_scale", "internode_scale", "leaf_pitch", "branch_angle", "topping", "LAI"]


def lai_for(f, r):
    p = field_params(f, topping=int(r["topping"]))
    p.defoliation = 0.0
    p.seed = 0
    base = field_params(f, topping=15)
    p.leaf_len = base.leaf_len * float(r["leaf_scale"])
    p.internode_len = base.internode_len * float(r["internode_scale"])
    p.leaf_pitch = float(r["leaf_pitch"])
    p.branch_angle_u = float(r["branch_angle"])
    org = build_canopy(p, 1150.0)
    leaf = sum(o.area for o in org if o.kind == "leaf")
    ground = p.n_rows * p.n_per_row * p.row_spacing * in_row_spacing(p)
    return leaf / ground


def fit_predict(train, test, target):
    X = train[FEATURES].to_numpy(float)
    Xt = test[FEATURES].to_numpy(float)
    y = train[target].to_numpy(float)
    yt = test[target].to_numpy(float)
    A = np.column_stack([np.ones(len(X)), X])
    beta = np.linalg.lstsq(A, y, rcond=None)[0]
    pred_tr = A @ beta
    pred = np.column_stack([np.ones(len(Xt)), Xt]) @ beta
    r2_tr = 1 - ((y - pred_tr) ** 2).sum() / max(((y - y.mean()) ** 2).sum(), 1e-12)
    r2_te = 1 - ((yt - pred) ** 2).sum() / max(((yt - yt.mean()) ** 2).sum(), 1e-12)
    return dict(n_train=len(y), n_test=len(yt),
                r2_train=float(r2_tr),
                rmse_train=float(np.sqrt(((y - pred_tr) ** 2).mean())),
                r2_test=float(r2_te),
                rmse_test=float(np.sqrt(((yt - pred) ** 2).mean())),
                bias_test=float((pred - yt).mean()))


def main():
    f = read_field(DATA)
    d = pd.read_csv(os.path.join(E19, "camera_joint_raw.csv"))
    # One row per sample for the canopy covariates.
    cov = d.drop_duplicates("sample")[["sample", "topping", "leaf_scale",
                                       "internode_scale", "leaf_pitch",
                                       "branch_angle"]].copy()
    cov["LAI"] = [lai_for(f, r) for _, r in cov.iterrows()]
    d = d.merge(cov[["sample", "LAI"]], on="sample", how="left")

    views = sorted(set(zip(d["camera"], d["az"], d["el"])))
    # Wide table with OB per view for easier transfer fits.
    w = d.pivot_table(index="sample", columns=["camera", "az", "el"], values="OB").reset_index()
    w.columns = ["sample"] + [f"{c}_{int(a)}_{int(e)}" for c, a, e in w.columns[1:]]
    w = w.merge(cov, on="sample")
    w.to_csv(os.path.join(OUT, "regression_data.csv"), index=False)

    # Within-view fits.
    fits = []
    for c, a, e in views:
        target = f"{c}_{int(a)}_{int(e)}"
        res = fit_predict(w, w, target)
        fits.append(dict(camera=c, az=a, el=e, target=target,
                         n=res["n_train"], r2=res["r2_train"], rmse=res["rmse_train"]))
    fitdf = pd.DataFrame(fits)
    fitdf.to_csv(os.path.join(OUT, "regression_fit_by_view.csv"), index=False)

    # Cross-view / cross-camera transfer from selected source views.
    sources = [("close", 0.0, 90.0), ("close", 0.0, 45.0),
               ("far", 0.0, 45.0), ("far", 0.0, 30.0)]
    tr = []
    for sc, sa, se in sources:
        src = f"{sc}_{int(sa)}_{int(se)}"
        for oc, oa, oe in views:
            if (sc, sa, se) == (oc, oa, oe):
                continue
            dst = f"{oc}_{int(oa)}_{int(oe)}"
            # fit on source, test on destination
            X = w[FEATURES].to_numpy(float)
            ysrc = w[src].to_numpy(float)
            ydst = w[dst].to_numpy(float)
            A = np.column_stack([np.ones(len(X)), X])
            beta = np.linalg.lstsq(A, ysrc, rcond=None)[0]
            p_src = A @ beta
            p_dst = A @ beta
            r2_src = 1 - ((ysrc - p_src) ** 2).sum() / max(((ysrc - ysrc.mean()) ** 2).sum(), 1e-12)
            r2_dst = 1 - ((ydst - p_dst) ** 2).sum() / max(((ydst - ydst.mean()) ** 2).sum(), 1e-12)
            tr.append(dict(source=src, target=dst, n=len(w),
                           r2_source=float(r2_src),
                           r2_target=float(r2_dst),
                           rmse_source=float(np.sqrt(((ysrc - p_src) ** 2).mean())),
                           rmse_target=float(np.sqrt(((ydst - p_dst) ** 2).mean())),
                           bias_target=float((p_dst - ydst).mean())))
    trdf = pd.DataFrame(tr)
    trdf.to_csv(os.path.join(OUT, "regression_transfer.csv"), index=False)

    print("within-view R2:")
    print(fitdf[["camera", "el", "az", "r2", "rmse"]].round(3).to_string(index=False))
    print("\ntransfer R2 (source -> target):")
    print(trdf[["source", "target", "r2_source", "r2_target", "rmse_target"]]
          .round(3).to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
