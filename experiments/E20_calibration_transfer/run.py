"""E20 - calibrate the pixel share to T_count and test transfer (R5-E2).

Protocol (see the paper (Sec. 4.2)):
  1. Render the reference canopy at 1000..1300 degC*d (step 25), 10 seeds, both
     cameras, at nadir, 45 along and 45 across.
  2. Fit T_count = a + b*V at an anchor view (primary nadir; secondary 45 along),
     separately for each camera.  Report R^2 and residuals.
  3. Apply the calibration to other elevations/headings (full half-open grid
     from E19), to the 100 perturbed canopies (from E19), and across cameras.
  4. Find the 40% / 60% threshold crossing of the calibrated reading on the
     dense thermal-time curve and convert it to calendar days.

    python experiments/E19_camera_model/run.py
    python experiments/E20_calibration_transfer/run.py
"""
from __future__ import annotations

import math
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
E19 = os.path.join(ROOT, "experiments", "E19_camera_model", "out")

from scripts.fieldcal import read_field, field_params, read_weather
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
TT_GRID = np.arange(800.0, 1300.0 + 1.0, 25.0)
SEEDS = tuple(range(10))
VIEWS = ((0.0, 90.0), (0.0, 45.0), (90.0, 45.0))
ANCHORS = (("nadir", 0.0, 90.0), ("along45", 0.0, 45.0))


def camera_for(az, el, distance, fov, target):
    return pose_grid([az], [el], [distance], target, fov_y_deg=fov)[0]


def fit_linear(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    X = np.column_stack([np.ones_like(x), x])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    pred = X @ beta
    ss_res = float(((y - pred) ** 2).sum())
    ss_tot = float(((y - y.mean()) ** 2).sum())
    return dict(intercept=float(beta[0]), slope=float(beta[1]),
                r2=1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan,
                rmse=math.sqrt(ss_res / len(y)), n=int(len(y)),
                x_min=float(x.min()), x_max=float(x.max()))


def summarize_err(df, keys, err_col="err_pp"):
    rows = []
    for k, g in df.groupby(list(keys)):
        rec = dict(zip(keys, k))
        rec["n"] = len(g)
        rec["err_mean_pp"] = g[err_col].mean()
        sd = g[err_col].std(ddof=1) if len(g) > 1 else np.nan
        rec["err_sd_pp"] = sd
        rec["err_lo_pp"] = rec["err_mean_pp"] - 1.96 * sd / math.sqrt(len(g))
        rec["err_hi_pp"] = rec["err_mean_pp"] + 1.96 * sd / math.sqrt(len(g))
        rec["true_mean"] = g["T_count"].mean()
        rec["pred_mean"] = g["pred"].mean()
        rows.append(rec)
    return pd.DataFrame(rows)


def date_for_tt(w, tt):
    off = float(w.loc[w.date < pd.Timestamp("2024-04-20"), "tt"].iloc[-1])
    sub = w[w.tt - off >= tt]
    return sub.date.iloc[0] if len(sub) else pd.NaT


def crossing(tts, ys, q):
    """First upward crossing of q, linearly interpolated between grid points."""
    tts = np.asarray(tts, float)
    ys = np.asarray(ys, float)
    for i in range(1, len(ys)):
        if np.isfinite(ys[i - 1]) and np.isfinite(ys[i]) and ys[i - 1] < q <= ys[i]:
            frac = (q - ys[i - 1]) / max(ys[i] - ys[i - 1], 1e-12)
            return float(tts[i - 1] + frac * (tts[i] - tts[i - 1]))
    return np.nan


def main():
    f = read_field(DATA)
    w = read_weather(DATA)

    # ---- dense stage curves ------------------------------------------------
    # Reuse TT values already present (so an extension of the grid only renders
    # the missing values); a clean run renders everything.
    stage_path = os.path.join(OUT, "calibration_stage_raw.csv")
    existing = pd.read_csv(stage_path) if os.path.exists(stage_path) else None
    have_tt = set(existing["tt"].round().unique()) if existing is not None else set()
    rows = []
    t0 = time.time()
    for tt in TT_GRID:
        if float(tt) in have_tt:
            continue
        for seed in SEEDS:
            p = field_params(f, topping=15)
            p.defoliation = 0.0
            p.seed = seed
            org = build_canopy(p, float(tt))
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            for cam, dist, fov in CAMS:
                for az, el in VIEWS:
                    pcam = camera_for(az, el, dist, fov, tgt)
                    _, _, cov = render_id(tris, tri, pcam, RES, RES)
                    m = openness_metrics(org, cov)
                    if m is None:
                        continue
                    rows.append(dict(tt=float(tt), seed=seed, camera=cam, az=az, el=el,
                                     V=m["V"], T=m["T"], T_count=m["T_count"], OB=m["OB"]))
        print(f"  tt {tt:.0f} ({time.time() - t0:.1f}s)")
    new = pd.DataFrame(rows)
    stage = pd.concat([existing, new], ignore_index=True) if existing is not None else new
    stage = stage[stage.tt.round().isin(set(TT_GRID.round()))].copy()
    stage.to_csv(stage_path, index=False)

    # ---- fits --------------------------------------------------------------
    fits = []
    cal = {}
    for cam, dist, fov in CAMS:
        for anchor, az, el in ANCHORS:
            g = stage[(stage.camera == cam) & (stage.az == az) & (stage.el == el)]
            fit = fit_linear(g["V"], g["T_count"])
            fit.update(camera=cam, anchor=anchor, az=az, el=el)
            fits.append(fit)
            cal[(cam, anchor)] = fit
    fitdf = pd.DataFrame(fits)
    fitdf.to_csv(os.path.join(OUT, "calibration_fit.csv"), index=False)
    print(fitdf.round(3).to_string(index=False))

    # ---- transfer to the E19 half-open grid -------------------------------
    raw = pd.read_csv(os.path.join(E19, "camera_curves_raw.csv"))
    trans = []
    for anchor in ("nadir", "along45"):
        for data_cam in ("close", "far"):
            a, b = cal[(data_cam, anchor)]["intercept"], cal[(data_cam, anchor)]["slope"]
            for cal_cam in ("close", "far"):
                if cal_cam != data_cam and anchor != "nadir":
                    continue
                aa, bb = (a, b) if cal_cam == data_cam else (
                    cal[(cal_cam, anchor)]["intercept"], cal[(cal_cam, anchor)]["slope"])
                sub = raw[raw.camera == data_cam].copy()
                sub["pred"] = aa + bb * sub["V"]
                sub["err_pp"] = 100.0 * (sub["pred"] - sub["T_count"])
                scope = "own" if cal_cam == data_cam else "cross"
                for keys, g in sub.groupby(["az", "el"]):
                    rec = dict(data_camera=data_cam, calib_camera=cal_cam,
                               scope=scope, anchor=anchor, az=keys[0], el=keys[1])
                    rec["n"] = len(g)
                    rec["err_mean_pp"] = g.err_pp.mean()
                    sd = g.err_pp.std(ddof=1)
                    rec["err_lo_pp"] = rec["err_mean_pp"] - 1.96 * sd / math.sqrt(len(g))
                    rec["err_hi_pp"] = rec["err_mean_pp"] + 1.96 * sd / math.sqrt(len(g))
                    rec["true_mean"] = g.T_count.mean()
                    rec["pred_mean"] = g.pred.mean()
                    trans.append(rec)
    trans = pd.DataFrame(trans)
    trans.to_csv(os.path.join(OUT, "calibration_transfer_view.csv"), index=False)

    # ---- transfer to the perturbed canopies -------------------------------
    jr = pd.read_csv(os.path.join(E19, "camera_joint_raw.csv"))
    jrows = []
    for data_cam in ("close", "far"):
        a, b = cal[(data_cam, "nadir")]["intercept"], cal[(data_cam, "nadir")]["slope"]
        sub = jr[jr.camera == data_cam].copy()
        sub["pred"] = a + b * sub["V"]
        sub["err_pp"] = 100.0 * (sub["pred"] - sub["T_count"])
        gs = summarize_err(sub, ["camera", "az", "el"])
        gs["scope"] = "own"
        gs["anchor"] = "nadir"
        gs = gs.rename(columns={"camera": "data_camera"})
        gs["calib_camera"] = data_cam
        jrows.append(gs)
    jt = pd.concat(jrows, ignore_index=True)
    jt.to_csv(os.path.join(OUT, "calibration_transfer_joint.csv"), index=False)

    # ---- decision thresholds (dense thermal curve) ------------------------
    drows = []
    for cam, dist, fov in CAMS:
        a, b = cal[(cam, "nadir")]["intercept"], cal[(cam, "nadir")]["slope"]
        for seed in SEEDS:
            for az, el in VIEWS:
                g = stage[(stage.camera == cam) & (stage.seed == seed) &
                          (stage.az == az) & (stage.el == el)].sort_values("tt")
                if len(g) < 3:
                    continue
                tt = g.tt.to_numpy()
                pred = a + b * g.V.to_numpy()
                for q in (0.40, 0.60):
                    true_tt = crossing(tt, g.T_count.to_numpy(), q)
                    pred_tt = crossing(tt, pred, q)
                    if not np.isfinite(true_tt) or not np.isfinite(pred_tt):
                        continue
                    td = date_for_tt(w, true_tt)
                    pd_ = date_for_tt(w, pred_tt)
                    days = (pd_ - td).days if pd.notna(pd_) and pd.notna(td) else np.nan
                    drows.append(dict(camera=cam, seed=seed, az=az, el=el,
                                      threshold=q, true_tt=true_tt, pred_tt=pred_tt,
                                      tt_shift=pred_tt - true_tt,
                                      true_date=str(td.date()) if pd.notna(td) else "",
                                      pred_date=str(pd_.date()) if pd.notna(pd_) else "",
                                      days_shift=days))
    dr = pd.DataFrame(drows)
    dr.to_csv(os.path.join(OUT, "decision_delays_raw.csv"), index=False)
    if len(dr):
        ds = dr.groupby(["camera", "az", "el", "threshold"]).agg(
            n=("days_shift", "size"),
            days_mean=("days_shift", "mean"),
            days_sd=("days_shift", "std"),
            days_min=("days_shift", "min"),
            days_max=("days_shift", "max"),
            tt_shift_mean=("tt_shift", "mean"),
        ).reset_index()
    else:
        ds = pd.DataFrame()
    ds.to_csv(os.path.join(OUT, "decision_delays_summary.csv"), index=False)

    print("\ntransfer error (own nadir calibration, half-open, mean pp):")
    own = trans[(trans.scope == "own") & (trans.anchor == "nadir")]
    print(own[own.az == 0].pivot(index="el", columns="data_camera",
                                 values="err_mean_pp").round(1).to_string())
    print("\ndecision delay (days, mean over seeds):")
    if len(ds):
        print(ds.pivot_table(index=["camera", "az", "el"], columns="threshold",
                             values="days_mean").round(1).to_string())
    print("->", OUT)


if __name__ == "__main__":
    main()
