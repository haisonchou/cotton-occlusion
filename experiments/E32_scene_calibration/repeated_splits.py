"""Repeated stratified splits for the E32 cross-scene calibration.

The fourth-round review labels this optional check "E33++". It tests the
stability of the E32 geometry-advantage change under repeated 60/20/20 splits
of the same 150 base canopies, with the same feature set and no new rendering.
The original frozen 90/30/30 split remains the primary analysis.

Outputs:
  out/e32_repeated_splits.csv
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from analyze import fit_predict  # noqa: E402

OUT = os.path.join(HERE, "out")
DATA = os.path.join(OUT, "calibration_data.csv")
SPLITS = tuple(range(5))


def per_canopy_mae(test: pd.DataFrame, pred: np.ndarray) -> pd.Series:
    err = np.abs(np.asarray(pred, float) - test["T_count"].to_numpy(float)) * 100.0
    return pd.Series(err, index=test["sample"].to_numpy()).groupby(level=0).mean()


def main():
    d = pd.read_csv(DATA)
    samples = (d[["sample", "topping"]].drop_duplicates()
               .sort_values("sample").reset_index(drop=True))
    rows = []
    for seed in SPLITS:
        rng = np.random.default_rng(seed)
        train, val, test = [], [], []
        for _, g in samples.groupby("topping"):
            ids = g["sample"].to_numpy().copy()
            rng.shuffle(ids)
            n = len(ids)
            n_tr, n_va = int(round(n * 0.6)), int(round(n * 0.2))
            train += list(ids[:n_tr])
            val += list(ids[n_tr:n_tr + n_va])
            test += list(ids[n_tr + n_va:])
        train, val, test = set(train), set(val), set(test)

        tr_s = d[(d.scene == "small") & d["sample"].isin(train)].reset_index(drop=True)
        te_s = d[(d.scene == "small") & d["sample"].isin(test)].reset_index(drop=True)
        tr_l = d[(d.scene == "large") & d["sample"].isin(train)].reset_index(drop=True)
        te_l = d[(d.scene == "large") & d["sample"].isin(test)].reset_index(drop=True)

        ps_s = fit_predict(tr_s, te_s)
        ps_l = fit_predict(tr_s, te_l)
        pl_l = fit_predict(tr_l, te_l)

        g_s = per_canopy_mae(te_s, ps_s["geometry"])
        v_s = per_canopy_mae(te_s, ps_s["multiview"])
        g_l = per_canopy_mae(te_l, ps_l["geometry"])
        v_l = per_canopy_mae(te_l, ps_l["multiview"])
        g_lr = per_canopy_mae(te_l, pl_l["geometry"])

        rows.append(dict(
            split=int(seed), n_train=len(train), n_val=len(val), n_test=len(test),
            MAE_geometry_small=float(g_s.mean()),
            MAE_Vonly_small=float(v_s.mean()),
            MAE_geometry_large=float(g_l.mean()),
            MAE_Vonly_large=float(v_l.mean()),
            MAE_geometry_large_retrained=float(g_lr.mean()),
            advantage_change=float(((g_l - v_l) - (g_s - v_s)).mean()),
            cross_scale_degradation=float((g_l - g_s).mean()),
            retrain_recovery=float((g_lr - g_l).mean()),
        ))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUT, "e32_repeated_splits.csv"), index=False)
    print(out.round(2).to_string(index=False))
    print("\nmean:", out[[
        "advantage_change", "cross_scale_degradation", "retrain_recovery"
    ]].mean().round(2).to_dict())


if __name__ == "__main__":
    main()
