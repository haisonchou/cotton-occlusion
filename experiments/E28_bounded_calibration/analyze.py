"""E28 analysis: bounded vs unbounded calibration with grouped splits.

Reads out/calibration_data.csv (from run.py) and evaluates:
  * nadir-fit linear / truncated / fractional-logit / isotonic models;
  * multi-view (V only) and geometry-conditioned models;
  * same-view dedicated fits;
  * leave-one-view, cross-camera and leave-one-management splits;
  * grouped (base-canopy) bootstrap of model differences.

The split unit is the base canopy: every stage, view and camera copy of a
sample is in exactly one of train/val/test.  The validation split selects the
geometry feature set only; the test split is touched once.

Outputs (experiments/E28_bounded_calibration/out/):
  calibration_metrics.csv, calibration_overall.csv,
  calibration_thresholds.csv, calibration_splits.csv,
  calibration_bootstrap.csv, calibration_model_selection.csv,
  calibration_fit.csv, calibration_predictions.csv
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

EPS = 1e-3
CAMS = ("close", "far")


def logit(p):
    p = np.clip(np.asarray(p, float), EPS, 1 - EPS)
    return np.log(p / (1 - p))


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.asarray(z, float)))


def fit_ols(X, y):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    beta = np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]
    return beta


def pred_ols(beta, X):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return A @ beta


def geom_features(df, spec):
    V = df["V"].to_numpy(float)
    el = df["el"].to_numpy(float) / 90.0
    cam = (df["camera"].to_numpy() == "far").astype(float)
    if spec == "A":
        return np.column_stack([V, el, cam])
    if spec == "B":
        return np.column_stack([V, el, cam, V * el])
    if spec == "C":
        return np.column_stack([V, el, cam, V * el, V * cam])
    if spec == "D":
        return np.column_stack([V, el, cam, V * el, V * cam, V * el * cam])
    raise ValueError(spec)


def metrics_row(g):
    err = g["pred"] - g["T_count"]
    outside = ((g["V"] < g["train_v_min"]) | (g["V"] > g["train_v_max"])).mean()
    return dict(
        n=len(g),
        mae_pp=100.0 * err.abs().mean(),
        bias_pp=100.0 * err.mean(),
        p95_pp=100.0 * err.abs().quantile(0.95),
        out_of_range=float(((g["pred"] < 0) | (g["pred"] > 1)).mean()),
        frac_v_outside=float(outside),
    )


def add_pred(store, model, te, pred, scenario="new_canopy", fit_src="",
             vmin=None, vmax=None, extra=None):
    d = te[["sample", "stage", "camera", "el", "topping", "V", "T_count"]].copy()
    d["model"] = model
    d["pred"] = np.asarray(pred, float)
    d["scenario"] = scenario
    d["fit_src"] = fit_src
    d["train_v_min"] = vmin if vmin is not None else np.nan
    d["train_v_max"] = vmax if vmax is not None else np.nan
    if extra:
        for k, v in extra.items():
            d[k] = v
    store.append(d)


def main():
    df = pd.read_csv(os.path.join(OUT, "calibration_data.csv"))
    splits = pd.read_csv(os.path.join(OUT, "splits.csv"))
    tr = df[df.split == "train"].copy()
    va = df[df.split == "val"].copy()
    te = df[df.split == "test"].copy()
    store = []
    fits = []

    # ---- 1. nadir-trained models, per camera ----------------------------
    for cam in CAMS:
        trn = tr[(tr.camera == cam) & (tr.el == 90.0)]
        ten = te[te.camera == cam]
        valn = va[va.camera == cam]
        beta = fit_ols(trn[["V"]], trn["T_count"])
        p_tr = pred_ols(beta, trn[["V"]])
        add_pred(store, "linear_nadir", ten, pred_ols(beta, ten[["V"]]),
                 vmin=trn.V.min(), vmax=trn.V.max())
        add_pred(store, "trunc_nadir",
                 ten, np.clip(pred_ols(beta, ten[["V"]]), 0, 1),
                 vmin=trn.V.min(), vmax=trn.V.max())
        # fractional logit (OLS on logit T_count)
        beta_l = fit_ols(trn[["V"]], logit(trn["T_count"]))
        add_pred(store, "logit_nadir", ten,
                 sigmoid(pred_ols(beta_l, ten[["V"]])),
                 vmin=trn.V.min(), vmax=trn.V.max())
        # isotonic with endpoint clipping
        iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
        iso.fit(trn["V"].to_numpy(), trn["T_count"].to_numpy())
        add_pred(store, "iso_nadir", ten,
                 iso.predict(ten["V"].to_numpy()),
                 vmin=trn.V.min(), vmax=trn.V.max())
        fits.append(dict(model="linear_nadir", camera=cam, el=90.0,
                         n=len(trn), intercept=beta[0], slope=beta[1],
                         x_min=trn.V.min(), x_max=trn.V.max()))
        fits.append(dict(model="logit_nadir", camera=cam, el=90.0,
                         n=len(trn), intercept=beta_l[0], slope=beta_l[1],
                         x_min=trn.V.min(), x_max=trn.V.max()))

    # ---- 2. multi-view, V only ------------------------------------------
    beta = fit_ols(tr[["V"]], tr["T_count"])
    add_pred(store, "multiview", te,
             np.clip(pred_ols(beta, te[["V"]]), 0, 1),
             vmin=tr.V.min(), vmax=tr.V.max())
    fits.append(dict(model="multiview", camera="all", el=np.nan,
                     n=len(tr), intercept=beta[0], slope=beta[1],
                     x_min=tr.V.min(), x_max=tr.V.max()))

    # ---- 3. geometry-conditioned: select feature set on validation -------
    sel_rows = []
    for spec in ("A", "B", "C", "D"):
        Xtr = geom_features(tr, spec)
        b = fit_ols(Xtr, tr["T_count"])
        pv = np.clip(pred_ols(b, geom_features(va, spec)), 0, 1)
        sel_rows.append(dict(spec=spec, val_mae_pp=100.0 * np.abs(pv - va.T_count).mean(),
                             val_bias_pp=100.0 * (pv - va.T_count).mean(),
                             val_p95_pp=100.0 * np.quantile(np.abs(pv - va.T_count), 0.95)))
    sel = pd.DataFrame(sel_rows)
    chosen = sel.sort_values("val_mae_pp").iloc[0]["spec"]
    sel["selected"] = sel["spec"] == chosen
    sel.to_csv(os.path.join(OUT, "calibration_model_selection.csv"), index=False)
    b = fit_ols(geom_features(tr, chosen), tr["T_count"])
    p_g = np.clip(pred_ols(b, geom_features(te, chosen)), 0, 1)
    add_pred(store, "geometry", te, p_g, vmin=tr.V.min(), vmax=tr.V.max())
    fits.append(dict(model=f"geometry_{chosen}", camera="all", el=np.nan,
                     n=len(tr), intercept=b[0],
                     slope=",".join(f"{x:.4f}" for x in b[1:]),
                     x_min=tr.V.min(), x_max=tr.V.max()))

    # ---- 4. same-view dedicated fits -------------------------------------
    for cam in CAMS:
        for el in (90.0, 45.0, 30.0, 15.0):
            trv = tr[(tr.camera == cam) & (tr.el == el)]
            tev = te[(te.camera == cam) & (te.el == el)]
            bv = fit_ols(trv[["V"]], trv["T_count"])
            add_pred(store, "sameview", tev,
                     np.clip(pred_ols(bv, tev[["V"]]), 0, 1),
                     vmin=trv.V.min(), vmax=trv.V.max())
            fits.append(dict(model="sameview", camera=cam, el=el, n=len(trv),
                             intercept=bv[0], slope=bv[1],
                             x_min=trv.V.min(), x_max=trv.V.max()))

    # ---- 5. leave-one-view (geometry and V-only) -------------------------
    for cam in CAMS:
        for el in (90.0, 45.0, 30.0, 15.0):
            trv = tr[~((tr.camera == cam) & (tr.el == el))]
            tev = te[(te.camera == cam) & (te.el == el)]
            bg = fit_ols(geom_features(trv, chosen), trv["T_count"])
            add_pred(store, "lov_geometry", tev,
                     np.clip(pred_ols(bg, geom_features(tev, chosen)), 0, 1),
                     scenario="leave_one_view", vmin=trv.V.min(),
                     vmax=trv.V.max())
            bv = fit_ols(trv[["V"]], trv["T_count"])
            add_pred(store, "lov_vonly", tev,
                     np.clip(pred_ols(bv, tev[["V"]]), 0, 1),
                     scenario="leave_one_view", vmin=trv.V.min(),
                     vmax=trv.V.max())

    # ---- 6. cross-camera nadir transfer ----------------------------------
    for src in CAMS:
        for dst in CAMS:
            if src == dst:
                continue
            trn = tr[(tr.camera == src) & (tr.el == 90.0)]
            ted = te[te.camera == dst]
            b = fit_ols(trn[["V"]], trn["T_count"])
            add_pred(store, "crosscam_nadir", ted,
                     np.clip(pred_ols(b, ted[["V"]]), 0, 1),
                     scenario="cross_camera", fit_src=src,
                     vmin=trn.V.min(), vmax=trn.V.max())

    # ---- 7. leave-one-management ----------------------------------------
    for t in (12, 15, 18):
        trm = tr[tr.topping != t]
        tem = te[te.topping == t]
        bg = fit_ols(geom_features(trm, chosen), trm["T_count"])
        add_pred(store, "lom_geometry", tem,
                 np.clip(pred_ols(bg, geom_features(tem, chosen)), 0, 1),
                 scenario="leave_one_management", vmin=trm.V.min(),
                 vmax=trm.V.max())
        for cam in CAMS:
            trn = trm[(trm.camera == cam) & (trm.el == 90.0)]
            ten = tem[tem.camera == cam]
            if not len(ten) or not len(trn):
                continue
            b = fit_ols(trn[["V"]], trn["T_count"])
            add_pred(store, "lom_nadir", ten,
                     np.clip(pred_ols(b, ten[["V"]]), 0, 1),
                     scenario="leave_one_management", vmin=trn.V.min(),
                     vmax=trn.V.max())

    preds = pd.concat(store, ignore_index=True)
    preds.to_csv(os.path.join(OUT, "calibration_predictions.csv"), index=False)
    pd.DataFrame(fits).to_csv(os.path.join(OUT, "calibration_fit.csv"), index=False)

    # ---- summaries -------------------------------------------------------
    new = preds[preds.scenario == "new_canopy"]
    rows = []
    for (model, cam, el), g in new.groupby(["model", "camera", "el"]):
        rows.append(dict(model=model, camera=cam, el=el, **metrics_row(g)))
    m = pd.DataFrame(rows)
    m.to_csv(os.path.join(OUT, "calibration_metrics.csv"), index=False)

    overall = []
    for model, g in new.groupby("model"):
        overall.append(dict(model=model, **metrics_row(g)))
    pd.DataFrame(overall).to_csv(os.path.join(OUT, "calibration_overall.csv"),
                                 index=False)

    # thresholds: true <= 0.4 predicted > 0.4 (early), true >= 0.6 predicted < 0.6 (late)
    thr_rows = []
    groups = list(new.groupby(["model", "camera", "el"])) + \
        [((model, "all", 0.0), g) for model, g in new.groupby("model")]
    for (model, cam, el), g in groups:
        low = g.T_count <= 0.40
        high = g.T_count >= 0.60
        thr_rows.append(dict(
            model=model, camera=cam, el=el,
            n_low=int(low.sum()),
            n_early=int(((g.pred > 0.40) & low).sum()),
            rate_early=float(((g.pred > 0.40) & low).mean()) if low.any() else np.nan,
            n_high=int(high.sum()),
            n_late=int(((g.pred < 0.60) & high).sum()),
            rate_late=float(((g.pred < 0.60) & high).mean()) if high.any() else np.nan,
        ))
    pd.DataFrame(thr_rows).to_csv(os.path.join(OUT, "calibration_thresholds.csv"),
                                  index=False)

    # split scenarios
    split_rows = []
    for scenario in ("leave_one_view", "cross_camera", "leave_one_management"):
        sub = preds[preds.scenario == scenario]
        if scenario == "leave_one_view":
            keys = ["model", "camera", "el"]
        elif scenario == "cross_camera":
            keys = ["model", "fit_src", "camera", "el"]
        else:
            keys = ["model", "topping"]
        for k, g in sub.groupby(keys):
            rec = dict(scenario=scenario)
            if isinstance(k, tuple):
                for name, val in zip(keys, k):
                    rec[name] = val
            else:
                rec[keys[0]] = k
            rec.update(metrics_row(g))
            split_rows.append(rec)
    pd.DataFrame(split_rows).to_csv(os.path.join(OUT, "calibration_splits.csv"),
                                    index=False)

    # ---- paired bootstrap over test canopies -----------------------------
    ref = "trunc_nadir"
    rng = np.random.default_rng(7)
    samples = np.sort(te["sample"].unique())
    B = 2000
    maes = {}
    for model in sorted(new.model.unique()):
        sub = new[new.model == model].copy()
        sub["abs_err"] = (sub.pred - sub.T_count).abs()
        stats = sub.groupby("sample")["abs_err"].agg(["sum", "size"])
        stat = stats.reindex(samples).fillna(0.0)
        sums = stat["sum"].to_numpy()
        ns = stat["size"].to_numpy()
        vals = np.empty(B)
        for b in range(B):
            pick = rng.integers(0, len(samples), size=len(samples))
            vals[b] = 100.0 * sums[pick].sum() / max(ns[pick].sum(), 1)
        maes[model] = vals
    rows = []
    for model, vals in maes.items():
        if model == ref:
            continue
        d = vals - maes[ref]
        rows.append(dict(model=model, reference=ref,
                         mean_diff_pp=float(d.mean()),
                         lo_pp=float(np.quantile(d, 0.025)),
                         hi_pp=float(np.quantile(d, 0.975))))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "calibration_bootstrap.csv"),
                              index=False)

    print("test rows:", len(te), "models:", sorted(new.model.unique()))
    print(pd.DataFrame(overall).round(2).to_string(index=False))

    # ---- diagnostic: the published E20 nadir calibration on the new test --
    e20 = os.path.join(ROOT, "experiments", "E20_calibration_transfer", "out")
    stage = os.path.join(e20, "calibration_stage_raw.csv")
    calfit = os.path.join(e20, "calibration_fit.csv")
    rows = []
    if os.path.exists(stage) and os.path.exists(calfit):
        st = pd.read_csv(stage)
        cf = pd.read_csv(calfit)
        for cam in CAMS:
            trn = st[(st.camera == cam) & (st.el == 90.0)]
            ten = te[te.camera == cam]
            f = cf[(cf.camera == cam) & (cf.anchor == "nadir")].iloc[0]
            p_lin = f.intercept + f.slope * ten["V"].to_numpy()
            models = {
                "e20_linear": p_lin,
                "e20_trunc": np.clip(p_lin, 0, 1),
            }
            bl = fit_ols(trn[["V"]], logit(trn["T_count"]))
            models["e20_logit"] = sigmoid(pred_ols(bl, ten[["V"]]))
            iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
            iso.fit(trn["V"].to_numpy(), trn["T_count"].to_numpy())
            models["e20_iso"] = iso.predict(ten["V"].to_numpy())
            for name, pred in models.items():
                d = ten[["sample", "stage", "camera", "el", "V", "T_count"]].copy()
                d["model"] = name
                d["pred"] = pred
                rows.append(d)
        e20pred = pd.concat(rows, ignore_index=True)
        recs = []
        for model, g in e20pred.groupby("model"):
            err = g.pred - g.T_count
            recs.append(dict(model=model, camera="all", el=0.0, n=len(g),
                             mae_pp=100 * err.abs().mean(),
                             bias_pp=100 * err.mean(),
                             p95_pp=100 * err.abs().quantile(0.95),
                             out_of_range=float(((g.pred < 0) | (g.pred > 1)).mean()),
                             max_abs_pp=100 * err.abs().max()))
        for (model, cam, el), g in e20pred.groupby(["model", "camera", "el"]):
            err = g.pred - g.T_count
            recs.append(dict(model=model, camera=cam, el=el, n=len(g),
                             mae_pp=100 * err.abs().mean(),
                             bias_pp=100 * err.mean(),
                             p95_pp=100 * err.abs().quantile(0.95),
                             out_of_range=float(((g.pred < 0) | (g.pred > 1)).mean()),
                             max_abs_pp=100 * err.abs().max()))
        pd.DataFrame(recs).to_csv(os.path.join(OUT, "calibration_e20_transfer.csv"),
                                  index=False)
        print("E20 transfer (new test canopies):")
        print(pd.DataFrame(recs).query("camera == 'all'").round(1).to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
