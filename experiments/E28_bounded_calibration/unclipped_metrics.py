"""Unclipped-vs-clipped diagnostics for E28 fitted OLS models.

The main E28 table reports out-of-range after clipping.  This script records
the raw OLS out-of-range rate and raw MAE before clipping for the trained OLS
models, so the clipping operation is auditable.

    python experiments/E28_bounded_calibration/unclipped_metrics.py
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
DATA = os.path.join(OUT, "calibration_data.csv")


def fit(X, y):
    return np.linalg.lstsq(np.column_stack([np.ones(len(X)), X]),
                           np.asarray(y, float), rcond=None)[0]


def pred(beta, X):
    return np.column_stack([np.ones(len(X)), X]) @ beta


def geo(df):
    V = df["V"].to_numpy(float)
    el = df["el"].to_numpy(float) / 90.0
    cam = (df["camera"] == "far").astype(float).to_numpy()
    return np.column_stack([V, el, cam, V * el, V * cam, V * el * cam])


def main():
    d = pd.read_csv(DATA)
    tr, te = d[d.split == "train"], d[d.split == "test"]
    y = te["T_count"].to_numpy(float)
    rows = []
    specs = {
        "geometry": (geo(tr), geo(te)),
    }
    Xtr, Xte = specs["geometry"]
    rows.append(("geometry", pred(fit(Xtr, tr.T_count), Xte)))
    rows.append(("multiview", pred(
        fit(tr[["V"]].to_numpy(float), tr.T_count),
        te[["V"]].to_numpy(float))))
    p = np.empty(len(te))
    for (cam, el), idx in te.groupby(["camera", "el"]).groups.items():
        gtr = tr[(tr.camera == cam) & (tr.el == el)]
        p[te.index.get_indexer(idx)] = pred(
            fit(gtr[["V"]].to_numpy(float), gtr.T_count),
            te.loc[idx, ["V"]].to_numpy(float))
    rows.append(("sameview", p))

    out = []
    for model, raw in rows:
        raw = np.asarray(raw, float)
        clipped = np.clip(raw, 0.0, 1.0)
        out.append(dict(
            model=model, n_test=len(raw),
            raw_mae_pp=float(np.abs(raw - y).mean() * 100.0),
            raw_outside_n=int(((raw < 0) | (raw > 1)).sum()),
            raw_outside_pct=float(((raw < 0) | (raw > 1)).mean() * 100.0),
            clipped_mae_pp=float(np.abs(clipped - y).mean() * 100.0),
        ))
    df = pd.DataFrame(out)
    df.to_csv(os.path.join(OUT, "unclipped_metrics.csv"), index=False)
    print(df.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
