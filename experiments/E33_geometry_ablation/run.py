"""E33 - geometry feature ablation and sameview reference.

Reuses the E28 grouped dataset (150 canopies x 3 stages x 8 views; 60/20/20
split by base canopy).  No rendering is repeated.

Models compared on the same train/val/test split:
  V_only               one slope on V across all views
  V_plus_camera        V + camera main effect
  V_plus_elevation     V + elevation main effect
  metadata_additive    V + camera + elevation (E28 spec A)
  continuous_interactions  E28 geometry_D (validation-selected)
  categorical_full     full view-category intercepts and V slopes
  sameview             8 separate fits (per camera x elevation)

Outputs (experiments/E33_geometry_ablation/out/):
  calibration_feature_ablation.csv
  calibration_geometry_compare.csv
  calibration_geometry_coefs.csv
  geometry_predictions.csv
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E28 = os.path.join(ROOT, "experiments", "E28_bounded_calibration", "out")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

CAM = {"close": 0.0, "far": 1.0}


def fit_ols(X, y):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def pred_ols(beta, X, add_intercept=True):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)]) if add_intercept else np.asarray(X, float)
    return A @ beta


def features(df, spec):
    V = df["V"].to_numpy(float)
    el = df["el"].to_numpy(float) / 90.0
    cam = df["camera"].map(CAM).to_numpy(float)
    if spec == "V_only":
        return V[:, None]
    if spec == "V_plus_camera":
        return np.column_stack([V, cam])
    if spec == "V_plus_elevation":
        return np.column_stack([V, el])
    if spec == "metadata_additive":
        return np.column_stack([V, el, cam])
    if spec == "continuous_interactions":
        return np.column_stack([V, el, cam, V * el, V * cam, V * el * cam])
    raise ValueError(spec)


def view_id(df):
    return df["camera"].astype(str) + "_" + df["el"].astype(int).astype(str)


def fit_predict(df, train_mask, test_mask, spec):
    tr = df[train_mask]
    te = df[test_mask]
    Xtr = features(tr, spec)
    b = fit_ols(Xtr, tr["T_count"].to_numpy(float))
    pred = np.clip(pred_ols(b, features(te, spec)), 0.0, 1.0)
    return te, pred, b


def metrics(df, pred, split):
    err = (pred - df["T_count"].to_numpy(float)) * 100.0
    return dict(
        split=split, n=int(len(df)),
        mae_pp=float(np.abs(err).mean()),
        bias_pp=float(err.mean()),
        p95_pp=float(np.quantile(np.abs(err), 0.95)),
    )


def fit_categorical(train, test):
    """Full view-category intercept + V slope model (same parameter count as sameview)."""
    views = sorted(set(view_id(train)))
    base = views[0]
    tr_v = view_id(train)
    te_v = view_id(test)
    def design(df, v):
        V = df["V"].to_numpy(float)
        cols = [V]
        for vv in views[1:]:
            d = (v == vv).astype(float)
            cols.append(d)
        for vv in views[1:]:
            d = (v == vv).astype(float)
            cols.append(V * d)
        return np.column_stack(cols)
    b = fit_ols(design(train, tr_v), train["T_count"].to_numpy(float))
    return np.clip(pred_ols(b, design(test, te_v)), 0.0, 1.0), b, views


def fit_sameview(train, test):
    out = np.empty(len(test), float)
    for (cam, el), gte_idx in test.groupby(["camera", "el"]).groups.items():
        gtr = train[(train.camera == cam) & (train.el == el)]
        b = fit_ols(gtr[["V"]].to_numpy(float), gtr["T_count"].to_numpy(float))
        gte = test.loc[gte_idx]
        out[test.index.get_indexer(gte_idx)] = np.clip(
            pred_ols(b, gte[["V"]].to_numpy(float)), 0.0, 1.0)
    return out


def paired_bootstrap(df, err_a, err_b, model_a, model_b, seed=7, B=2000):
    s = pd.DataFrame({"sample": df["sample"].to_numpy(),
                      "a": np.asarray(err_a, float) * 100.0,
                      "b": np.asarray(err_b, float) * 100.0})
    g = s.groupby("sample").agg(a=("a", "mean"), b=("b", "mean"), n=("a", "size"))
    diff = (g["a"] - g["b"]).to_numpy()
    rng = np.random.default_rng(seed)
    boots = np.empty(B, float)
    for i in range(B):
        pick = rng.integers(0, len(diff), size=len(diff))
        boots[i] = diff[pick].mean()
    return dict(model_a=model_a, model_b=model_b,
                mean_diff_pp=float(diff.mean()),
                lo_pp=float(np.quantile(boots, 0.025)),
                hi_pp=float(np.quantile(boots, 0.975)),
                n_base_canopies=int(len(diff)),
                n_obs=int(len(df)))


def main():
    d = pd.read_csv(os.path.join(E28, "calibration_data.csv"))
    split = d["split"].to_numpy()
    train = d[split == "train"].copy()
    val = d[split == "val"].copy()
    test = d[split == "test"].copy()
    # A fixed positional key to align models on the same test rows.
    test = test.reset_index(drop=True)
    val = val.reset_index(drop=True)

    def add_row(model, n_features, vp, tp):
        mv = metrics(val, vp, "val")
        mt = metrics(test, tp, "test")
        return dict(
            model=model, n_features=int(n_features),
            n_train=int(len(train)),
            val_n=int(mv["n"]), val_mae_pp=mv["mae_pp"],
            val_bias_pp=mv["bias_pp"], val_p95_pp=mv["p95_pp"],
            test_n=int(mt["n"]), test_mae_pp=mt["mae_pp"],
            test_bias_pp=mt["bias_pp"], test_p95_pp=mt["p95_pp"],
        )

    rows = []
    predictions = {}
    for spec in ["V_only", "V_plus_camera", "V_plus_elevation",
                 "metadata_additive", "continuous_interactions"]:
        tr, te = train, test
        Xtr = features(tr, spec)
        b = fit_ols(Xtr, tr["T_count"].to_numpy(float))
        vp = np.clip(pred_ols(b, features(val, spec)), 0.0, 1.0)
        tp = np.clip(pred_ols(b, features(te, spec)), 0.0, 1.0)
        rows.append(add_row(spec, Xtr.shape[1], vp, tp))
        predictions[spec] = tp

    # Categorical-full and sameview are equivalent by construction; compute both.
    tp_cat, b_cat, views = fit_categorical(train, test)
    # Inline fit/predict for val with the category design.
    def design(df):
        v = view_id(df)
        V = df["V"].to_numpy(float)
        cols = [V]
        for vv in views[1:]:
            cols.append((v == vv).astype(float))
        for vv in views[1:]:
            cols.append(V * (v == vv).astype(float))
        return np.column_stack(cols)
    bc = fit_ols(design(train), train["T_count"].to_numpy(float))
    vp_cat = np.clip(pred_ols(bc, design(val)), 0.0, 1.0)
    rows.append(add_row("categorical_full", design(train).shape[1], vp_cat, tp_cat))
    predictions["categorical_full"] = tp_cat

    tp_same = fit_sameview(train, test)
    # For val, sameview is not a new fit selection; report test only and
    # compute validation by fitting per-view on the train rows.
    vp_same = fit_sameview(train, val)
    rows.append(add_row("sameview", 2, vp_same, tp_same))
    predictions["sameview"] = tp_same

    abl = pd.DataFrame(rows)
    abl["n_parameters"] = abl["n_features"] + 1
    abl.loc[abl.model == "sameview", "n_parameters"] = 16
    abl["selected"] = abl["model"] == "continuous_interactions"
    abl["max_pred_diff_vs_sameview"] = np.nan
    abl.loc[abl.model == "continuous_interactions", "max_pred_diff_vs_sameview"] = float(
        np.max(np.abs(predictions["continuous_interactions"] - tp_same)))
    abl.loc[abl.model == "categorical_full", "max_pred_diff_vs_sameview"] = float(
        np.max(np.abs(tp_cat - tp_same)))
    abl.to_csv(os.path.join(OUT, "calibration_feature_ablation.csv"), index=False)

    # Pairwise differences.
    errs = {m: np.abs(p - test["T_count"].to_numpy(float))
            for m, p in predictions.items()}
    comp = [
        paired_bootstrap(test, errs["continuous_interactions"], errs["V_only"],
                         "continuous_interactions", "V_only"),
        paired_bootstrap(test, errs["categorical_full"], errs["V_only"],
                         "categorical_full", "V_only"),
        paired_bootstrap(test, errs["continuous_interactions"], errs["sameview"],
                         "continuous_interactions", "sameview"),
        paired_bootstrap(test, errs["categorical_full"], errs["sameview"],
                         "categorical_full", "sameview"),
        paired_bootstrap(test, errs["continuous_interactions"], errs["metadata_additive"],
                         "continuous_interactions", "metadata_additive"),
    ]
    comp_df = pd.DataFrame(comp)
    comp_df["n_test"] = len(test)
    comp_df.to_csv(os.path.join(OUT, "calibration_geometry_compare.csv"), index=False)

    # Coefficients of the current geometry D (intercept + 6 features + intercept).
    b_geo = fit_ols(features(train, "continuous_interactions"),
                    train["T_count"].to_numpy(float))
    terms = ["intercept", "V", "elevation/90", "camera_far",
             "V*elevation/90", "V*camera_far", "V*elevation/90*camera_far"]
    coef = pd.DataFrame({"term": terms, "coefficient": b_geo})
    coef.to_csv(os.path.join(OUT, "calibration_geometry_coefs.csv"), index=False)

    # Save aligned test predictions for reproducibility/audit.
    pred_df = test[["sample", "split", "stage", "tt", "topping", "camera", "el",
                    "V", "T_count"]].copy()
    for m, p in predictions.items():
        pred_df[m] = p
    pred_df.to_csv(os.path.join(OUT, "geometry_predictions.csv"), index=False)

    print(abl.round(3).to_string(index=False))
    print(comp_df.round(2).to_string(index=False))
    print("categorical vs sameview max abs pred diff:",
          float(np.max(np.abs(tp_cat - tp_same))))


if __name__ == "__main__":
    main()
