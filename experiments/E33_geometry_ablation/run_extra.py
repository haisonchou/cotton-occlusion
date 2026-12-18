"""E33+ eight-parameter ec model and separated leave-out diagnostics.

Uses the E28 grouped data (150 base canopies, 60/20/20 split; no new render).
Adds the `elevation x camera` term to the seven-parameter geometry model and
reports leave-one-camera-elevation and leave-both-cameras-elevation results
separately, with endpoint vs interior held-out elevations flagged.

Outputs:
  out/e33_extra_models.csv
  out/e33_leaveout.csv
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "experiments", "E28_bounded_calibration", "out",
                    "calibration_data.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CAM = {"close": 0.0, "far": 1.0}


def fit(X, y):
    return np.linalg.lstsq(np.column_stack([np.ones(len(X)), X]),
                           np.asarray(y, float), rcond=None)[0]


def pred(beta, X):
    return np.clip(np.column_stack([np.ones(len(X)), X]) @ beta, 0.0, 1.0)


def feat(df, ec=False):
    V = df["V"].to_numpy(float)
    e = df["el"].to_numpy(float) / 90.0
    c = df["camera"].map(CAM).to_numpy(float)
    cols = [V, e, c, V * e, V * c, V * e * c]
    if ec:
        cols.insert(3, e * c)
    return np.column_stack(cols)


def metrics(y, p):
    err = (np.asarray(p, float) - np.asarray(y, float)) * 100.0
    return dict(mae_pp=float(np.abs(err).mean()),
                bias_pp=float(err.mean()),
                p95_pp=float(np.quantile(np.abs(err), 0.95)))


def main():
    d = pd.read_csv(DATA)
    tr = d[d.split == "train"].copy()
    va = d[d.split == "val"].copy()
    te = d[d.split == "test"].copy()

    rows = []
    for name, ec in (("geometry_D_7param", False), ("geometry_ec_8param", True)):
        beta = fit(feat(tr, ec), tr["T_count"])
        vm = metrics(va["T_count"], pred(beta, feat(va, ec)))
        tm = metrics(te["T_count"], pred(beta, feat(te, ec)))
        rows.append(dict(model=name, n_parameters=(8 if ec else 7),
                         **{f"val_{k}": v for k, v in vm.items()},
                         **{f"test_{k}": v for k, v in tm.items()}))
    extra = pd.DataFrame(rows)
    extra.to_csv(os.path.join(OUT, "e33_extra_models.csv"), index=False)

    leave = []
    # Single camera x elevation held out.
    for cam in ("close", "far"):
        for el in (90.0, 45.0, 30.0, 15.0):
            train = tr[~((tr.camera == cam) & (tr.el == el))]
            test = te[(te.camera == cam) & (te.el == el)]
            if not len(test) or not len(train):
                continue
            for model in ("geometry", "V_only"):
                Xtr = feat(train) if model == "geometry" else train[["V"]].to_numpy(float)
                Xte = feat(test) if model == "geometry" else test[["V"]].to_numpy(float)
                beta = fit(Xtr, train["T_count"])
                p = pred(beta, Xte)
                mm = metrics(test["T_count"], p)
                leave.append(dict(
                    scenario="single_camera_elevation",
                    heldout="camera_elevation", camera=cam, el=el,
                    kind=("endpoint" if el in (90.0, 15.0) else "interior"),
                    model=model, n_views=len(test),
                    mae_pp=mm["mae_pp"], p95_pp=mm["p95_pp"],
                ))
    # Both cameras at one elevation held out.
    for el in (90.0, 45.0, 30.0, 15.0):
        train = tr[tr.el != el]
        test = te[te.el == el]
        if not len(test) or not len(train):
            continue
        for model in ("geometry", "V_only"):
            Xtr = feat(train) if model == "geometry" else train[["V"]].to_numpy(float)
            Xte = feat(test) if model == "geometry" else test[["V"]].to_numpy(float)
            beta = fit(Xtr, train["T_count"])
            p = pred(beta, Xte)
            mm = metrics(test["T_count"], p)
            leave.append(dict(
                scenario="both_cameras_elevation",
                heldout="elevation", camera="both", el=el,
                kind=("endpoint" if el in (90.0, 15.0) else "interior"),
                model=model, n_views=len(test),
                mae_pp=mm["mae_pp"], p95_pp=mm["p95_pp"],
            ))
    leave_df = pd.DataFrame(leave)
    leave_df.to_csv(os.path.join(OUT, "e33_leaveout.csv"), index=False)

    print(extra.round(2).to_string(index=False))
    print("\nleave-out means:")
    print(leave_df.groupby(["scenario", "model"])[["mae_pp", "p95_pp"]].mean().round(2).to_string())


if __name__ == "__main__":
    main()
