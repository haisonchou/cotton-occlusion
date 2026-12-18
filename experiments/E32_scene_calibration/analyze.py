"""Analyze E32: bounded calibration across the 2x7 and 2x80 scenes.

Models are fit separately on the small-scene training canopies and on the
expanded-scene training canopies.  Test canopies are the same 30 E28 test base
canopies; the split is by base canopy.  The primary label is the actual
full-frame T_count of the corresponding scene.

Outputs (experiments/E32_scene_calibration/out/):
  e32_model_summary.csv
  e32_paired.csv
  e32_train_size_compare.csv
  e32_target_summary.csv
  e32_view_mae.csv
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
DATA = os.path.join(OUT, "calibration_data.csv")

CAM = {"close": 0.0, "far": 1.0}
MODELS = ("trunc_nadir", "multiview", "geometry", "sameview")


def fit_ols(X, y):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def pred_ols(beta, X):
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return A @ beta


def geom_features(df):
    V = df["V"].to_numpy(float)
    el = df["el"].to_numpy(float) / 90.0
    cam = df["camera"].map(CAM).to_numpy(float)
    return np.column_stack([V, el, cam, V * el, V * cam, V * el * cam])


def metrics(df, pred):
    err = (pred - df["T_count"].to_numpy(float)) * 100.0
    return dict(n=int(len(df)), mae_pp=float(np.abs(err).mean()),
                bias_pp=float(err.mean()),
                p95_pp=float(np.quantile(np.abs(err), 0.95)))


def fit_predict(train, test):
    """Fit all four models on train; return predictions aligned with test rows."""
    out = {}
    # Truncated nadir, per camera.
    p = np.empty(len(test))
    for cam in ("close", "far"):
        tr = train[(train.camera == cam) & (train.el == 90.0)]
        b = fit_ols(tr[["V"]], tr["T_count"])
        te_mask = (test.camera == cam).to_numpy()
        if te_mask.any():
            p[te_mask] = pred_ols(b, test.loc[te_mask, ["V"]])
    out["trunc_nadir"] = np.clip(p, 0, 1)

    # Multi-view V-only.
    b = fit_ols(train[["V"]], train["T_count"])
    out["multiview"] = np.clip(pred_ols(b, test[["V"]]), 0, 1)

    # Geometry D (validation-selected in E28).
    b = fit_ols(geom_features(train), train["T_count"])
    out["geometry"] = np.clip(pred_ols(b, geom_features(test)), 0, 1)

    # Target-view reference.
    p = np.empty(len(test))
    for (cam, el), idx in test.groupby(["camera", "el"]).groups.items():
        tr = train[(train.camera == cam) & (train.el == el)]
        b = fit_ols(tr[["V"]], tr["T_count"])
        p[test.index.get_indexer(idx)] = np.clip(
            pred_ols(b, test.loc[idx, ["V"]]), 0, 1)
    out["sameview"] = p
    return out


def paired_bootstrap(df, ea, eb, B=2000, seed=7):
    s = pd.DataFrame({"sample": df["sample"].to_numpy(),
                      "a": np.asarray(ea, float) * 100.0,
                      "b": np.asarray(eb, float) * 100.0})
    g = s.groupby("sample").agg(a=("a", "mean"), b=("b", "mean"))
    diff = (g["a"] - g["b"]).to_numpy()
    rng = np.random.default_rng(seed)
    vals = np.empty(B)
    for i in range(B):
        pick = rng.integers(0, len(diff), size=len(diff))
        vals[i] = diff[pick].mean()
    return dict(mean_diff_pp=float(diff.mean()),
                lo_pp=float(np.quantile(vals, 0.025)),
                hi_pp=float(np.quantile(vals, 0.975)),
                n_base_canopies=int(len(diff)))


def main():
    d = pd.read_csv(DATA)
    # Shared sample split, exactly as E28.
    scenes = ("small", "large")
    regimes = [("small", "small"), ("small", "large"), ("large", "large"),
               ("large", "small")]
    summaries = []
    paired = []
    train_cmp = []
    view_mae = []
    preds = {}

    for tr_size in scenes:
        train = d[(d.scene == tr_size) & (d.split == "train")].reset_index(drop=True)
        for te_size in scenes:
            test = d[(d.scene == te_size) & (d.split == "test")].reset_index(drop=True)
            pm = fit_predict(train, test)
            for m, p in pm.items():
                rec = {"train_size": tr_size, "test_size": te_size,
                       "model": m, **metrics(test, p)}
                summaries.append(rec)
                e = np.abs(p - test["T_count"].to_numpy(float))
                view_mae.append(pd.DataFrame({
                    "train_size": tr_size, "test_size": te_size, "model": m,
                    "camera": test["camera"], "el": test["el"], "abs_err_pp": e * 100,
                }).groupby(["train_size", "test_size", "model", "camera", "el"],
                           as_index=False)["abs_err_pp"].mean())
                preds[(tr_size, te_size, m)] = (test, p)
            # geometry comparisons within this regime
            for b in ("trunc_nadir", "multiview", "sameview"):
                diff = paired_bootstrap(test,
                                        np.abs(pm["geometry"] - test["T_count"]),
                                        np.abs(pm[b] - test["T_count"]))
                paired.append(dict(train_size=tr_size, test_size=te_size,
                                   model_a="geometry", model_b=b, **diff))
        # Compare small-trained vs large-trained on the large test.
        # (Done below after both training sizes are available.)
    # Small-trained vs large-trained model on the large test, and vice versa.
    for te_size in scenes:
        test = d[(d.scene == te_size) & (d.split == "test")].reset_index(drop=True)
        for m in MODELS:
            _, p_small = preds[("small", te_size, m)]
            _, p_large = preds[("large", te_size, m)]
            diff = paired_bootstrap(test,
                                    np.abs(p_small - test["T_count"]),
                                    np.abs(p_large - test["T_count"]))
            train_cmp.append(dict(test_size=te_size, model=m,
                                  model_a=f"small-trained {m}",
                                  model_b=f"large-trained {m}", **diff))

    # Target/full diagnostic summary.
    targ = (d.groupby(["scene", "stage", "camera", "el"], as_index=False)
            .agg(n=("sample", "size"),
                 full_OB=("OB", "mean"), target_OB=("target_OB", "mean"),
                 full_T_count=("T_count", "mean"),
                 target_T_count=("target_T_count", "mean")))
    targ["target_minus_full_OB"] = targ["target_OB"] - targ["full_OB"]

    pd.DataFrame(summaries).to_csv(os.path.join(OUT, "e32_model_summary.csv"),
                                   index=False)
    pd.DataFrame(paired).to_csv(os.path.join(OUT, "e32_paired.csv"), index=False)
    pd.DataFrame(train_cmp).to_csv(
        os.path.join(OUT, "e32_train_size_compare.csv"), index=False)
    targ.to_csv(os.path.join(OUT, "e32_target_summary.csv"), index=False)
    pd.concat(view_mae, ignore_index=True).to_csv(
        os.path.join(OUT, "e32_view_mae.csv"), index=False)

    print("model summary rows:", len(summaries))
    print(pd.DataFrame(summaries).round(2).to_string(index=False))
    print("\ngeometry comparisons:")
    print(pd.DataFrame(paired).round(2).to_string(index=False))
    print("\nsmall vs large training (large test):")
    print(pd.DataFrame(train_cmp).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
