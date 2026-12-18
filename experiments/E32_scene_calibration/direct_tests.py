"""Direct paired tests and exploratory tail diagnostics for E32.

Reuses the E32 per-view predictions (no new rendering). The direct test uses
per-base-canopy mean absolute errors, because the review's unit is a base
canopy (the 30 held-out E28 test canopies), not an individual view.

Outputs:
  out/e32_gain_change.csv
  out/e32_tail_summary.csv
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
SEED = 7
B = 2000


def per_canopy_error(test: pd.DataFrame, pred: np.ndarray) -> pd.Series:
    err = np.abs(np.asarray(pred, float) - test["T_count"].to_numpy(float)) * 100.0
    return pd.Series(err, index=test["sample"].to_numpy()).groupby(level=0).mean()


def boot(x: pd.Series):
    vals = x.to_numpy(float)
    rng = np.random.default_rng(SEED)
    out = np.empty(B)
    for i in range(B):
        out[i] = vals[rng.integers(0, len(vals), len(vals))].mean()
    return float(vals.mean()), float(np.quantile(out, 0.025)), float(np.quantile(out, 0.975))


def tail_rows(test: pd.DataFrame, pred: np.ndarray) -> list[dict]:
    df = test.copy()
    df["abs_err_pp"] = np.abs(np.asarray(pred, float) - df["T_count"].to_numpy(float)) * 100.0
    rows = []

    def add(dim, group, g):
        rows.append(dict(
            dimension=dim,
            group=str(group),
            n_views=int(len(g)),
            mae_pp=float(g["abs_err_pp"].mean()),
            p95_pp=float(g["abs_err_pp"].quantile(0.95)),
            bias_pp=float(((pred[g.index] - g["T_count"].to_numpy(float)) * 100.0).mean()),
        ))

    add("overall", "all", df)
    for dim, col in (("camera", "camera"), ("elevation", "el"),
                     ("stage", "stage"), ("topping", "topping")):
        for group, g in df.groupby(col):
            add(dim, group, g)
    df["camera_elevation"] = df["camera"] + "_" + df["el"].astype(int).astype(str)
    for group, g in df.groupby("camera_elevation"):
        add("camera_elevation", group, g)
    return rows


def main():
    d = pd.read_csv(DATA)
    tr_s = d[(d.scene == "small") & (d.split == "train")].reset_index(drop=True)
    tr_l = d[(d.scene == "large") & (d.split == "train")].reset_index(drop=True)
    te_s = d[(d.scene == "small") & (d.split == "test")].reset_index(drop=True)
    te_l = d[(d.scene == "large") & (d.split == "test")].reset_index(drop=True)

    ps_s = fit_predict(tr_s, te_s)
    ps_l = fit_predict(tr_s, te_l)
    pl_l = fit_predict(tr_l, te_l)

    g_s = per_canopy_error(te_s, ps_s["geometry"])
    v_s = per_canopy_error(te_s, ps_s["multiview"])
    g_l = per_canopy_error(te_l, ps_l["geometry"])
    v_l = per_canopy_error(te_l, ps_l["multiview"])
    g_l_retrain = per_canopy_error(te_l, pl_l["geometry"])

    specs = [
        ("geometry_advantage_change",
         "(G−V) on the 2x80 test minus (G−V) on the 2x7 test; same 2x7-trained models",
         (g_l - v_l) - (g_s - v_s)),
        ("geometry_cross_scale_degradation",
         "geometry MAE when the 2x7-trained model is tested on 2x80 minus 2x7",
         g_l - g_s),
        ("geometry_retrain_recovery",
         "geometry MAE on 2x80: retrained on 2x80 minus trained on 2x7",
         g_l_retrain - g_l),
    ]
    rows = []
    for quantity, definition, x in specs:
        mean, lo, hi = boot(x)
        rows.append(dict(
            quantity=quantity, definition=definition,
            mean_pp=mean, lo_pp=lo, hi_pp=hi,
            n_base_canopies=int(len(x)), n_bootstrap=B, seed=SEED,
        ))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "e32_gain_change.csv"), index=False)

    tail = pd.DataFrame(tail_rows(te_l, ps_l["geometry"]))
    tail.to_csv(os.path.join(OUT, "e32_tail_summary.csv"), index=False)

    print(pd.DataFrame(rows)[["quantity", "mean_pp", "lo_pp", "hi_pp"]].round(2).to_string(index=False))
    print("\nTop tail groups by P95:")
    print(tail.sort_values("p95_pp", ascending=False).head(8).round(1).to_string(index=False))


if __name__ == "__main__":
    main()
