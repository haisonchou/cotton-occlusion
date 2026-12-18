"""E32-P: pooled-scale training control for the cross-scale calibration task.

The small- and large-scene rows share the same base canopies and the same
90/30/30 split.  This script fits four models and reports the unified metrics
requested in the sixth-round review: MAE, worst-scale MAE, P95, paired
prediction disagreement D_pair, prediction SD, signed bias by thermal-time
checkpoint, and paired bootstrap intervals.

Models:
  M1  geometry trained on 2x7 only
  M2  geometry trained on 2x80 only
  M3  V-only trained on both scales
  M4  geometry trained on both scales (main pooled control)

M7 (paired consistency) is evaluated on the validation split only; its lambda
grid is fixed in advance and is reported as a self-check/failure case.
"""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
DATA = os.path.join(OUT, "calibration_data.csv")
CAM = {"close": 0.0, "far": 1.0}
KEYS = ["sample", "tt", "camera", "el", "az"]
SEED = 7
B = 2000
LAMS = (0.0, 0.01, 0.1, 1.0, 10.0)


def geom_features(df: pd.DataFrame) -> np.ndarray:
    V = df["V"].to_numpy(float)
    el = df["el"].to_numpy(float) / 90.0
    cam = df["camera"].map(CAM).to_numpy(float)
    return np.column_stack([V, el, cam, V * el, V * cam, V * el * cam])


def fit_ols(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return np.linalg.lstsq(A, np.asarray(y, float), rcond=None)[0]


def pred_ols(beta: np.ndarray, X: np.ndarray) -> np.ndarray:
    A = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    return A @ beta


def fit_predict(train: pd.DataFrame, test: pd.DataFrame, kind: str) -> np.ndarray:
    if kind == "V":
        X = train[["V"]].to_numpy(float)
        Xp = test[["V"]].to_numpy(float)
    else:
        X = geom_features(train)
        Xp = geom_features(test)
    beta = fit_ols(X, train["T_count"].to_numpy(float))
    return np.clip(pred_ols(beta, Xp), 0.0, 1.0)


def scale_metrics(test: pd.DataFrame, pred: np.ndarray) -> dict:
    y = test["T_count"].to_numpy(float)
    err = (pred - y) * 100.0
    return dict(
        n=int(len(test)),
        mae_pp=float(np.abs(err).mean()),
        bias_pp=float(err.mean()),
        p95_pp=float(np.quantile(np.abs(err), 0.95)),
        pred_sd_pp=float(np.std(pred) * 100.0),
    )


def paired_contrast(ts: pd.DataFrame, tl: pd.DataFrame,
                    a_s: np.ndarray, a_l: np.ndarray,
                    b_s: np.ndarray, b_l: np.ndarray,
                    label: str) -> list[dict]:
    """Paired bootstrap for scale-specific, mean and worst-scale MAE."""
    es_a = (np.abs(a_s - ts["T_count"].to_numpy(float)) * 100.0)
    el_a = (np.abs(a_l - tl["T_count"].to_numpy(float)) * 100.0)
    es_b = (np.abs(b_s - ts["T_count"].to_numpy(float)) * 100.0)
    el_b = (np.abs(b_l - tl["T_count"].to_numpy(float)) * 100.0)
    d = pd.DataFrame({
        "sample": ts["sample"].to_numpy(),
        "as": es_a, "al": el_a, "bs": es_b, "bl": el_b,
    })
    g = d.groupby("sample")[["as", "al", "bs", "bl"]].mean()
    arr = g.to_numpy()
    n = len(arr)
    out = []
    point = {
        "small": arr[:, 0].mean() - arr[:, 2].mean(),
        "large": arr[:, 1].mean() - arr[:, 3].mean(),
        "mean": ((arr[:, 0].mean() + arr[:, 1].mean()) / 2.0
                 - (arr[:, 2].mean() + arr[:, 3].mean()) / 2.0),
        "worst": (max(arr[:, 0].mean(), arr[:, 1].mean())
                  - max(arr[:, 2].mean(), arr[:, 3].mean())),
    }
    rng = np.random.default_rng(SEED)
    vals = {k: [] for k in ("small", "large", "mean", "worst")}
    for _ in range(B):
        pick = rng.integers(0, n, n)
        x = arr[pick]
        as_s, al_s = x[:, 0].mean(), x[:, 1].mean()
        bs_s, bl_s = x[:, 2].mean(), x[:, 3].mean()
        vals["small"].append(as_s - bs_s)
        vals["large"].append(al_s - bl_s)
        vals["mean"].append((as_s + al_s) / 2.0 - (bs_s + bl_s) / 2.0)
        vals["worst"].append(max(as_s, al_s) - max(bs_s, bl_s))
    for scope in ("small", "large", "mean", "worst"):
        q = np.quantile(vals[scope], [0.025, 0.975])
        out.append(dict(comparison=label, scope=scope,
                        mean_diff_pp=float(point[scope]),
                        lo_pp=float(q[0]), hi_pp=float(q[1]),
                        n_base_canopies=int(n)))
    return out


def main() -> None:
    d = pd.read_csv(DATA)
    ts = (d[(d.scene == "small") & (d.split == "test")]
          .sort_values(KEYS).reset_index(drop=True))
    tl = (d[(d.scene == "large") & (d.split == "test")]
          .sort_values(KEYS).reset_index(drop=True))
    if not (ts[KEYS].to_numpy() == tl[KEYS].to_numpy()).all():
        raise SystemExit("test pairing keys do not align")
    if not (ts["T_count"].to_numpy() == tl["T_count"].to_numpy()).all():
        raise SystemExit("test labels differ across scales")
    tr_s = d[(d.scene == "small") & (d.split == "train")].reset_index(drop=True)
    tr_l = d[(d.scene == "large") & (d.split == "train")].reset_index(drop=True)
    tr_p = d[d.split == "train"].reset_index(drop=True)

    # Pair checks for the joint training split.
    sp = tr_p[tr_p.scene == "small"].sort_values(KEYS).reset_index(drop=True)
    lp = tr_p[tr_p.scene == "large"].sort_values(KEYS).reset_index(drop=True)
    if len(sp) != len(lp):
        raise SystemExit("pooled train pair length differs")
    if not (sp[KEYS].to_numpy() == lp[KEYS].to_numpy()).all():
        raise SystemExit("pooled train pairing keys do not align")
    if not (sp["T_count"].to_numpy() == lp["T_count"].to_numpy()).all():
        raise SystemExit("pooled train labels differ")

    preds = {}
    for name, train, kind in (
        ("M1_small_geometry", tr_s, "geo"),
        ("M2_large_geometry", tr_l, "geo"),
        ("M3_pooled_V", tr_p, "V"),
        ("M4_pooled_geometry", tr_p, "geo"),
    ):
        ps = fit_predict(train, ts, kind)
        pl = fit_predict(train, tl, kind)
        preds[name] = (ps, pl)

    rows = []
    for name, (ps, pl) in preds.items():
        ms = scale_metrics(ts, ps)
        ml = scale_metrics(tl, pl)
        rows.append(dict(
            model=name,
            train_size=("small" if name.startswith("M1")
                        else "large" if name.startswith("M2") else "both"),
            mae_small_pp=ms["mae_pp"], mae_large_pp=ml["mae_pp"],
            mae_mean_pp=(ms["mae_pp"] + ml["mae_pp"]) / 2.0,
            mae_worst_pp=max(ms["mae_pp"], ml["mae_pp"]),
            p95_small_pp=ms["p95_pp"], p95_large_pp=ml["p95_pp"],
            d_pair_pp=float(np.abs(ps - pl).mean() * 100.0),
            pred_sd_small_pp=ms["pred_sd_pp"],
            pred_sd_large_pp=ml["pred_sd_pp"],
            bias_small_pp=ms["bias_pp"], bias_large_pp=ml["bias_pp"],
            n_small=ms["n"], n_large=ml["n"],
        ))
    t90 = pd.DataFrame(rows)
    t90.to_csv(os.path.join(OUT, "e32_pooled_summary.csv"), index=False)

    t91_rows = []
    t91_rows += paired_contrast(
        ts, tl, *preds["M4_pooled_geometry"], *preds["M3_pooled_V"],
        "M4_vs_M3")
    t91_rows += paired_contrast(
        ts, tl, *preds["M4_pooled_geometry"], *preds["M2_large_geometry"],
        "M4_vs_M2")
    t91 = pd.DataFrame(t91_rows)
    t91.to_csv(os.path.join(OUT, "e32_pooled_paired.csv"), index=False)

    # Signed bias / MAE by thermal-time checkpoint.
    stage_rows = []
    for name, (ps, pl) in preds.items():
        for label, test, pred in (("small", ts, ps), ("large", tl, pl)):
            for stage in ("20pct", "50pct", "80pct"):
                mask = (test["stage"] == stage).to_numpy()
                if not mask.any():
                    continue
                y = test.loc[mask, "T_count"].to_numpy(float)
                e = (pred[mask] - y) * 100.0
                stage_rows.append(dict(
                    model=name, test_size=label, stage=stage,
                    n=int(mask.sum()), bias_pp=float(e.mean()),
                    mae_pp=float(np.abs(e).mean()),
                ))
    t92 = pd.DataFrame(stage_rows)
    t92.to_csv(os.path.join(OUT, "e32_pooled_by_stage.csv"), index=False)

    # M7 paired-consistency pre-test: validation selects lambda.
    vs = (d[(d.scene == "small") & (d.split == "val")]
          .sort_values(KEYS).reset_index(drop=True))
    vl = (d[(d.scene == "large") & (d.split == "val")]
          .sort_values(KEYS).reset_index(drop=True))
    sv = tr_p[tr_p.scene == "small"].sort_values(KEYS).reset_index(drop=True)
    lv = tr_p[tr_p.scene == "large"].sort_values(KEYS).reset_index(drop=True)
    Xs, Xl = geom_features(sv), geom_features(lv)
    X0 = np.vstack([geom_features(tr_p)])
    y0 = tr_p["T_count"].to_numpy(float)
    A0 = np.column_stack([np.ones(len(X0)), X0])
    m7_rows = []
    for lam in LAMS:
        # The consistency term is beta*(X_S - X_L): no intercept in these rows.
        D = np.sqrt(2.0 * lam) * (Xs - Xl)
        A = np.vstack([A0, np.column_stack([np.zeros(len(Xs)), D])])
        y = np.concatenate([y0, np.zeros(len(Xs))])
        beta = np.linalg.lstsq(A, y, rcond=None)[0]
        vps = np.clip(pred_ols(beta, geom_features(vs)), 0.0, 1.0)
        vpl = np.clip(pred_ols(beta, geom_features(vl)), 0.0, 1.0)
        vmae_s = float(np.abs(vps - vs["T_count"].to_numpy(float)).mean() * 100.0)
        vmae_l = float(np.abs(vpl - vl["T_count"].to_numpy(float)).mean() * 100.0)
        ps = np.clip(pred_ols(beta, geom_features(ts)), 0.0, 1.0)
        pl = np.clip(pred_ols(beta, geom_features(tl)), 0.0, 1.0)
        tmae_s = float(np.abs(ps - ts["T_count"].to_numpy(float)).mean() * 100.0)
        tmae_l = float(np.abs(pl - tl["T_count"].to_numpy(float)).mean() * 100.0)
        m7_rows.append(dict(
            lambda_=lam, val_small_pp=vmae_s, val_large_pp=vmae_l,
            val_worst_pp=max(vmae_s, vmae_l), test_small_pp=tmae_s,
            test_large_pp=tmae_l, test_worst_pp=max(tmae_s, tmae_l),
        ))
    t93 = pd.DataFrame(m7_rows)
    t93.to_csv(os.path.join(OUT, "e32_pooled_m7.csv"), index=False)

    print(t90.round(2).to_string(index=False))
    print("\npaired contrasts:")
    print(t91.round(2).to_string(index=False))
    print("\nM7 validation selection:")
    print(t93.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
