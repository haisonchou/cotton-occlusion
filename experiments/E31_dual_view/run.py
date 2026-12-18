"""E31 - two-image acquisition decisions.

Uses the E28 grouped dataset (150 base canopies, 3 stages, 8 views) and the
geometry-conditioned calibration model.  Each "scene" is a base canopy at one
stage; a two-image budget selects two views out of 8 (close/far x 90/45/30/15).

Strategies compared:
  * single close-nadir, single far-nadir and the best single view on val;
  * random two views (expected value over all 28 pairs);
  * nadir + fixed 45 deg oblique (close 90 + far 45);
  * best fixed pair selected on val (min MAE);
  * robust pair selected on val (min P95);
  * for selected pairs: simple mean of per-view estimates vs a joint regression
    that uses both V values and their camera/elevation metadata.

Pair selection is frozen on val; test is used once.  A leave-one-management
retrain (topping 12/15/18) is reported for the frozen pairs.

Outputs (experiments/E31_dual_view/out/):
  dual_view_pairs.csv, dual_view_summary.csv, dual_view_selection.csv,
  dual_view_thresholds.csv, dual_view_lom.csv, dual_view_meta.csv

    python experiments/E31_dual_view/run.py
"""
from __future__ import annotations

import itertools
import math
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
E28 = os.path.join(ROOT, "experiments", "E28_bounded_calibration", "out")
os.makedirs(OUT, exist_ok=True)

VIEWS = [(cam, el) for cam in ("close", "far") for el in (90.0, 45.0, 30.0, 15.0)]
VIEW_IDS = [f"{cam}_{int(el)}" for cam, el in VIEWS]
PAIRS = list(itertools.combinations(VIEW_IDS, 2))


def fit_ols(X, y):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def pred_ols(beta, X):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return A @ beta


def geom_feature(V, el, cam):
    el = el / 90.0
    cam = (cam == "far").astype(float)
    return np.column_stack([V, el, cam, V * el, V * cam, V * el * cam])


def view_model(train, test_rows):
    """Per-view geometry model trained on all train views; predict test rows."""
    X = geom_feature(train.V.to_numpy(float), train.el.to_numpy(float),
                     train.camera.to_numpy())
    b = fit_ols(X, train.T_count.to_numpy(float))
    Xt = geom_feature(test_rows.V.to_numpy(float), test_rows.el.to_numpy(float),
                      test_rows.camera.to_numpy())
    return np.clip(pred_ols(b, Xt), 0, 1)


def metrics(df, pred, name, extra=None):
    err = (pred - df.T_count.to_numpy(float)) * 100.0
    low = df.T_count.to_numpy(float) <= 0.40
    high = df.T_count.to_numpy(float) >= 0.60
    rec = dict(method=name, n=len(df),
               mae_pp=float(np.abs(err).mean()),
               bias_pp=float(err.mean()),
               p95_pp=float(np.quantile(np.abs(err), 0.95)),
               rate_early=float((pred[low] > 0.40).mean()) if low.any() else np.nan,
               n_low=int(low.sum()),
               rate_late=float((pred[high] < 0.60).mean()) if high.any() else np.nan,
               n_high=int(high.sum()))
    if extra:
        rec.update(extra)
    return rec


def main():
    d = pd.read_csv(os.path.join(E28, "calibration_data.csv"))
    d["el"] = d["el"].astype(float)
    d["vid"] = [f"{c}_{int(e)}" for c, e in zip(d.camera, d.el)]
    # one row per (sample, stage) with the V of each view and the target
    obs = d.pivot_table(index=["sample", "stage", "split", "topping"],
                        columns="vid", values="V").reset_index()
    target = (d.drop_duplicates(["sample", "stage"])[
        ["sample", "stage", "T_count", "topping", "split"]])
    obs = obs.merge(target[["sample", "stage", "T_count"]], on=["sample", "stage"])
    train = d[d.split == "train"].copy()
    val = d[d.split == "val"].copy()
    test = d[d.split == "test"].copy()

    # per-view geometry predictions
    train["pred_view"] = view_model(train, train)
    val["pred_view"] = view_model(train, val)
    test["pred_view"] = view_model(train, test)

    # pair table: per observation predictions of the geometry model
    rows = []
    for split, df in (("train", train), ("val", val), ("test", test)):
        piv = df.pivot_table(index=["sample", "stage"], columns="vid",
                             values=["V", "pred_view"])
        piv.columns = [f"{a}_{b}" for a, b in piv.columns]
        piv = piv.reset_index().merge(
            df.drop_duplicates(["sample", "stage"])[
                ["sample", "stage", "T_count", "topping"]],
            on=["sample", "stage"])
        rows.append(piv.assign(split=split))
    allp = pd.concat(rows, ignore_index=True)
    valp = allp[allp.split == "val"].copy()
    testp = allp[allp.split == "test"].copy()
    alltrain = allp[allp.split == "train"].copy()

    pair_rows = []
    for a, b in PAIRS:
        for split, df in (("val", valp), ("test", testp)):
            pm = (df[f"pred_view_{a}"].to_numpy(float) +
                  df[f"pred_view_{b}"].to_numpy(float)) / 2.0
            rec = metrics(df, pm, f"{a}+{b}")
            rec["split"] = split
            rec["pair"] = f"{a}+{b}"
            pair_rows.append(rec)
    pairs = pd.DataFrame(pair_rows)
    pairs.to_csv(os.path.join(OUT, "dual_view_pairs.csv"), index=False)

    # selection on validation
    vals = pairs[pairs.split == "val"].copy()
    best_mae = vals.sort_values("mae_pp").iloc[0]["pair"]
    best_p95 = vals.sort_values("p95_pp").iloc[0]["pair"]
    single_val = []
    for v in VIEW_IDS:
        rec = metrics(val[val.vid == v].rename(columns={"pred_view": "pred"}),
                      val[val.vid == v]["pred_view"].to_numpy(float), v)
        single_val.append(rec)
    single_val = pd.DataFrame(single_val)
    best_single = single_val.sort_values("mae_pp").iloc[0]["method"]
    sel = pd.DataFrame([
        dict(kind="best_pair_val_mae", pair=best_mae,
             val_mae_pp=vals.loc[vals.pair == best_mae, "mae_pp"].iloc[0],
             val_p95_pp=vals.loc[vals.pair == best_mae, "p95_pp"].iloc[0]),
        dict(kind="robust_pair_val_p95", pair=best_p95,
             val_mae_pp=vals.loc[vals.pair == best_p95, "mae_pp"].iloc[0],
             val_p95_pp=vals.loc[vals.pair == best_p95, "p95_pp"].iloc[0]),
        dict(kind="best_single_val_mae", pair=best_single,
             val_mae_pp=float(single_val.loc[single_val.method == best_single,
                                             "mae_pp"].iloc[0]),
             val_p95_pp=float(single_val.loc[single_val.method == best_single,
                                             "p95_pp"].iloc[0])),
    ])
    sel.to_csv(os.path.join(OUT, "dual_view_selection.csv"), index=False)

    # joint regression for selected pairs (trained on train)
    joint_rows = []
    joint_pred_store = {}
    for pair in (best_mae, best_p95, "close_90+far_45"):
        a, b = pair.split("+")
        Xtr = np.column_stack([
            alltrain[f"V_{a}"], alltrain[f"V_{b}"],
            alltrain[f"pred_view_{a}"], alltrain[f"pred_view_{b}"],
        ])
        bt = fit_ols(Xtr, alltrain["T_count"].to_numpy(float))
        for split, df in (("val", valp), ("test", testp)):
            X = np.column_stack([df[f"V_{a}"], df[f"V_{b}"],
                                 df[f"pred_view_{a}"], df[f"pred_view_{b}"]])
            pj = np.clip(pred_ols(bt, X), 0, 1)
            rec = metrics(df, pj, f"joint::{pair}")
            rec["split"] = split
            rec["pair"] = pair
            joint_rows.append(rec)
            if split == "test":
                joint_pred_store[pair] = pj
    joint = pd.DataFrame(joint_rows)
    joint.to_csv(os.path.join(OUT, "dual_view_joint.csv"), index=False)

    # summary table
    test_rows = []
    # single baselines
    for v in VIEW_IDS:
        tv = test[test.vid == v]
        rec = metrics(tv, tv["pred_view"].to_numpy(float), f"single::{v}")
        test_rows.append(rec)
    # pairs: random expectation, fixed rules, selected
    tvals = pairs[pairs.split == "test"]
    rnd = tvals[tvals.pair != "close_90+far_45"]
    test_rows.append(dict(method="random_pair_expected", n=len(testp),
                          mae_pp=float(tvals.mae_pp.mean()),
                          bias_pp=float(tvals.bias_pp.mean()),
                          p95_pp=float(tvals.p95_pp.mean()),
                          rate_early=float(tvals.rate_early.mean()),
                          n_low=int(testp.T_count.le(0.4).sum()),
                          rate_late=float(tvals.rate_late.mean()),
                          n_high=int(testp.T_count.ge(0.6).sum())))
    for pair in (best_mae, best_p95, "close_90+far_45"):
        rec = tvals[tvals.pair == pair].iloc[0].to_dict()
        rec["method"] = f"pair::{pair}"
        test_rows.append(rec)
        jrow = joint[(joint.split == "test") & (joint.pair == pair)]
        if len(jrow):
            jr = jrow.iloc[0].to_dict()
            jr["method"] = f"joint::{pair}"
            test_rows.append(jr)
    summ = pd.DataFrame(test_rows)
    summ = summ[["method", "n", "mae_pp", "bias_pp", "p95_pp",
                 "rate_early", "n_low", "rate_late", "n_high"]]
    summ.to_csv(os.path.join(OUT, "dual_view_summary.csv"), index=False)

    # thresholds for selected methods (test)
    thr = []
    for v in VIEW_IDS:
        tv = test[test.vid == v]
        rec = metrics(tv, tv["pred_view"].to_numpy(float), f"single::{v}")
        thr.append({k: rec[k] for k in ("method", "mae_pp", "p95_pp",
                                        "rate_early", "n_low", "rate_late", "n_high")})
    for pair in (best_mae, best_p95, "close_90+far_45"):
        tv = testp
        pm = (tv[f"pred_view_{pair.split('+')[0]}"].to_numpy(float) +
              tv[f"pred_view_{pair.split('+')[1]}"].to_numpy(float)) / 2.0
        rec = metrics(tv, pm, f"pair::{pair}")
        thr.append({k: rec[k] for k in ("method", "mae_pp", "p95_pp",
                                        "rate_early", "n_low", "rate_late", "n_high")})
    pd.DataFrame(thr).to_csv(os.path.join(OUT, "dual_view_thresholds.csv"), index=False)

    # paired bootstrap over test canopies for selected methods
    pred_store = {}
    for v in VIEW_IDS:
        pred_store[f"single::{v}"] = testp[f"pred_view_{v}"].to_numpy(float)
    for a, b in PAIRS:
        pair = f"{a}+{b}"
        pred_store[f"pair::{pair}"] = (testp[f"pred_view_{a}"].to_numpy(float) +
                                       testp[f"pred_view_{b}"].to_numpy(float)) / 2.0
    for pair, pj in joint_pred_store.items():
        pred_store[f"joint::{pair}"] = pj
    pred_store["random_pair_expected"] = np.mean(
        [pred_store[f"pair::{a}+{b}"] for a, b in PAIRS], axis=0)
    best_single_method = best_single
    rng = np.random.default_rng(11)
    samples = np.sort(testp["sample"].unique())
    B = 2000
    boot = {}
    for method, pred in pred_store.items():
        e = np.abs(pred - testp["T_count"].to_numpy(float))
        s = pd.Series(e).groupby(testp["sample"].to_numpy()).agg(["sum", "size"])
        s = s.reindex(samples).fillna(0.0)
        sums = s["sum"].to_numpy()
        ns = s["size"].to_numpy()
        vals = np.empty(B)
        for b in range(B):
            pick = rng.integers(0, len(samples), size=len(samples))
            vals[b] = 100.0 * sums[pick].sum() / max(ns[pick].sum(), 1)
        boot[method] = vals
    base = boot[f"single::{best_single_method}"]
    rows = []
    for method, vals in boot.items():
        d = vals - base
        rows.append(dict(method=method, mae_pp=float(vals.mean()),
                         lo_pp=float(np.quantile(vals, 0.025)),
                         hi_pp=float(np.quantile(vals, 0.975)),
                         ref=f"single::{best_single_method}",
                         diff_pp=float(d.mean()),
                         diff_lo_pp=float(np.quantile(d, 0.025)),
                         diff_hi_pp=float(np.quantile(d, 0.975))))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "dual_view_bootstrap.csv"), index=False)

    # leave-one-management retrain for the frozen pairs
    lom_rows = []
    for t in (12, 15, 18):
        tr = train[train.topping != t]
        te = test[test.topping == t]
        te = te.copy()
        te["pred_view"] = view_model(tr, te)
        for v in VIEW_IDS:
            tv = te[te.vid == v]
            rec = metrics(tv, tv["pred_view"].to_numpy(float),
                          f"single::{v}", extra=dict(topping=t))
            lom_rows.append(rec)
        piv = te.pivot_table(index=["sample", "stage"], columns="vid",
                             values="pred_view").reset_index()
        tgt = te.drop_duplicates(["sample", "stage"])[["sample", "stage", "T_count"]]
        piv = piv.merge(tgt, on=["sample", "stage"])
        for pair in (best_mae, best_p95, "close_90+far_45"):
            a, b = pair.split("+")
            pm = (piv[a].to_numpy(float) + piv[b].to_numpy(float)) / 2.0
            rec = metrics(piv, pm, f"pair::{pair}", extra=dict(topping=t))
            lom_rows.append(rec)
    pd.DataFrame(lom_rows).to_csv(os.path.join(OUT, "dual_view_lom.csv"), index=False)

    meta = pd.DataFrame([dict(experiment="E31", data="E28 grouped dataset",
                              views=",".join(VIEW_IDS), n_pairs=len(PAIRS),
                              selection="val", test="new canopies",
                              pair_rule="mean of per-view geometry estimates",
                              joint="OLS on V1,V2,pred1,pred2; clip [0,1]")])
    meta.to_csv(os.path.join(OUT, "dual_view_meta.csv"), index=False)
    print(summ.round(2).to_string(index=False))
    print("selected:", sel.to_dict("records"))
    print("->", OUT)


if __name__ == "__main__":
    main()
