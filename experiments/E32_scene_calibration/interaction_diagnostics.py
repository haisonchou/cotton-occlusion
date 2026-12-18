"""Exploratory E32++ camera x elevation interaction, V change and underestimation.

Reuses the existing E32 per-view predictions (no new rendering). All contrasts
are paired by base canopy (30 held-out test canopies), with 2000 bootstrap
resamples and seed 7, matching the direct paired tests.

Outputs:
  out/e32_interaction.csv
  out/e32_vchange.csv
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
ELS = (15.0, 30.0, 45.0, 90.0)


def boot(x: pd.Series):
    vals = x.to_numpy(float)
    rng = np.random.default_rng(SEED)
    out = np.empty(B)
    for i in range(B):
        out[i] = vals[rng.integers(0, len(vals), len(vals))].mean()
    return float(vals.mean()), float(np.quantile(out, 0.025)), float(np.quantile(out, 0.975))


def per_canopy_abs_err(test: pd.DataFrame, pred: np.ndarray) -> pd.Series:
    err = np.abs(np.asarray(pred, float) - test["T_count"].to_numpy(float)) * 100.0
    return pd.Series(err, index=test["sample"].to_numpy()).groupby(level=0).mean()


def main():
    d = pd.read_csv(DATA)
    tr_s = d[(d.scene == "small") & (d.split == "train")].reset_index(drop=True)
    te_s = d[(d.scene == "small") & (d.split == "test")].reset_index(drop=True)
    te_l = d[(d.scene == "large") & (d.split == "test")].reset_index(drop=True)

    ps_s = fit_predict(tr_s, te_s)
    ps_l = fit_predict(tr_s, te_l)

    # --- camera x elevation interaction (small-trained geometry on 2x80) ---
    g = {}
    for cam in ("close", "far"):
        for el in (15.0, 90.0):
            m = (te_l.camera == cam) & (te_l.el == el)
            g[(cam, el)] = per_canopy_abs_err(te_l[m].reset_index(drop=True), ps_l["geometry"][m])
    contrasts = {
        "camera_diff_15": (
            "Far minus close geometry MAE at 15 deg on 2x80",
            g[("far", 15.0)] - g[("close", 15.0)]),
        "camera_diff_90": (
            "Far minus close geometry MAE at 90 deg on 2x80",
            g[("far", 90.0)] - g[("close", 90.0)]),
        "elevation_effect_close": (
            "15 minus 90 deg geometry MAE for the close camera on 2x80",
            g[("close", 15.0)] - g[("close", 90.0)]),
        "elevation_effect_far": (
            "15 minus 90 deg geometry MAE for the far camera on 2x80",
            g[("far", 15.0)] - g[("far", 90.0)]),
        "interaction": (
            "(far15-far90) minus (close15-close90), paired by base canopy",
            (g[("far", 15.0)] - g[("far", 90.0)])
            - (g[("close", 15.0)] - g[("close", 90.0)])),
    }
    rows = []
    for q, (definition, x) in contrasts.items():
        mean, lo, hi = boot(x)
        rows.append(dict(quantity=q, definition=definition, mean_pp=mean,
                         lo_pp=lo, hi_pp=hi, n_base_canopies=int(len(x)),
                         n_views_per_cell=90))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "e32_interaction.csv"), index=False)
    print(pd.DataFrame(rows)[["quantity", "mean_pp", "lo_pp", "hi_pp"]].round(2).to_string(index=False))

    # --- same-canopy V change, error change and underestimation fraction ---
    vrows = []
    for cam in ("close", "far"):
        for el in ELS:
            ms = (te_s.camera == cam) & (te_s.el == el)
            ml = (te_l.camera == cam) & (te_l.el == el)
            s = te_s[ms].reset_index(drop=True)
            l = te_l[ml].reset_index(drop=True)
            err_s = (ps_s["geometry"][ms] - s["T_count"].to_numpy(float)) * 100.0
            err_l = (ps_l["geometry"][ml] - l["T_count"].to_numpy(float)) * 100.0
            # per-canopy means (same sample set in both scenes)
            cs = pd.DataFrame({"sample": s["sample"], "V": s["V"], "err": err_s})
            cl = pd.DataFrame({"sample": l["sample"], "V": l["V"], "err": err_l})
            gs = cs.groupby("sample").agg(V=("V", "mean"), mae=("err", lambda z: np.abs(z).mean()))
            gl = cl.groupby("sample").agg(V=("V", "mean"), mae=("err", lambda z: np.abs(z).mean()))
            j = gs.join(gl, lsuffix="_s", rsuffix="_l")
            dv = j["V_l"] - j["V_s"]
            dm = j["mae_l"] - j["mae_s"]
            corr = float(np.corrcoef(dv, dm)[0, 1]) if len(j) > 2 else float("nan")
            vrows.append(dict(
                camera=cam, el=el, n_views=int(len(s)),
                V_small=float(s["V"].mean()), V_large=float(l["V"].mean()),
                delta_V=float(dv.mean()),
                MAE_small=float(np.abs(err_s).mean()),
                MAE_large=float(np.abs(err_l).mean()),
                delta_MAE=float(dm.mean()),
                under_small=float((err_s < 0).mean()),
                under_large=float((err_l < 0).mean()),
                corr_dV_dMAE=corr,
            ))
    vdf = pd.DataFrame(vrows)
    vdf.to_csv(os.path.join(OUT, "e32_vchange.csv"), index=False)
    print("\nV change / underestimation:")
    print(vdf.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
