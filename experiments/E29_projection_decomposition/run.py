"""E29 - projection x occlusion decomposition.

For each view we save, per organ i:
  A_i  nominal one-sided area
  P_i  pixels of organ i rendered alone (own z-buffer, no other organs)
  C_i  pixels of organ i in the full scene
Then with sums over the same target set:
  T = sum A_i(open) / sum A_i
  P = sum P_i(open) / sum P_i
  V = sum C_i(open) / sum C_i
  OB = V/T = (P/T) * (V/P)
Both factors are ratios of shares (the occlusion factor may exceed one).

Also checks:
  * synthetic no-occlusion scene: occlusion factor = 1 and OB = 1;
  * identity reconstruction error;
  * clipped-organ area fraction (frame crop);
  * analytic oracle count bias vs E22.

Outputs (experiments/E29_projection_decomposition/out/):
  decomposition_raw.csv, decomposition_summary.csv, decomposition_cases.csv,
  identity_check.csv, oracle_formula_check.csv

    python experiments/E29_projection_decomposition/run.py
"""
from __future__ import annotations

import concurrent.futures as cf
import math
import os
import sys
import time

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("DATA_ROOT", r"data/changji")
FIELD_PARAMS = os.path.join(ROOT, "experiments", "common", "field_params.csv")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

from scripts.fieldcal import read_field, read_field_params, field_params
from cotton.model import (build_canopy, to_triangles, Organ, _sphere)
from cotton.render import pose_grid, render_id, openness_metrics, look_at

RES = 384
ELS = (90.0, 60.0, 45.0, 30.0, 15.0)
SEEDS = tuple(range(10))
STAGES = (("20pct", 1000.0), ("50pct", 1150.0), ("80pct", 1300.0))
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
N_WORKERS = int(os.environ.get("E29_WORKERS", "3"))

_FIELD = None


def _field():
    global _FIELD
    if _FIELD is None:
        if os.environ.get("DATA_ROOT") or os.path.isdir(DATA):
            _FIELD = read_field(DATA)
        else:
            _FIELD = read_field_params(FIELD_PARAMS)
    return _FIELD


def independent_counts(tris, tri_organ, cam, width=RES, height=RES,
                       near=0.05, min_px2=0.6):
    """Per-organ pixel counts when each organ is rendered alone (own z-buffer)."""
    n_org = int(tri_organ.max()) + 1 if len(tri_organ) else 0
    counts = np.zeros(n_org, int)
    if len(tris) == 0:
        return counts
    R, t = look_at(cam)
    V = tris.reshape(-1, 3) @ R.T + t
    V = V.reshape(-1, 3, 3)
    z = V[:, :, 2]
    keep = np.all(z > near, axis=1)
    V, z = V[keep], z[keep]
    org = tri_organ[keep]
    if not len(V):
        return counts
    fx = 0.5 * width / math.tan(math.radians(cam.fov_y_deg) / 2.0)
    X = V[:, :, 0] / z * fx + width / 2.0
    Y = height / 2.0 - V[:, :, 1] / z * fx
    area2 = ((X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0])
             - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0]))
    big = np.abs(area2) > 2.0 * min_px2
    X, Y, Z, org = X[big], Y[big], z[big], org[big]
    if not len(X):
        return counts
    order = np.argsort(org, kind="stable")
    org_sorted = org[order]
    boundaries = np.r_[0, np.flatnonzero(np.diff(org_sorted)) + 1, len(org_sorted)]
    for a, b in zip(boundaries[:-1], boundaries[1:]):
        idx = order[a:b]
        oid = int(org_sorted[a])
        x = X[idx]
        y = Y[idx]
        lo_x = max(int(math.floor(x.min())), 0)
        hi_x = min(int(math.ceil(x.max())), width - 1)
        lo_y = max(int(math.floor(y.min())), 0)
        hi_y = min(int(math.ceil(y.max())), height - 1)
        if lo_x > hi_x or lo_y > hi_y:
            continue
        w = hi_x - lo_x + 1
        h = hi_y - lo_y + 1
        zbuf = np.full((h, w), np.inf)
        xs = np.arange(lo_x, hi_x + 1) + 0.5
        ys = np.arange(lo_y, hi_y + 1) + 0.5
        px, py = np.meshgrid(xs, ys)
        for k in range(len(x)):
            x0, x1, x2 = x[k]
            y0, y1, y2 = y[k]
            d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(d) < 1e-12:
                continue
            w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / d
            w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / d
            w2 = 1.0 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not inside.any():
                continue
            zz = w0 * Z[idx[k], 0] + w1 * Z[idx[k], 1] + w2 * Z[idx[k], 2]
            m = inside & (zz < zbuf)
            zbuf[m] = zz[m]
        counts[oid] = int(np.isfinite(zbuf).sum())
    return counts


def clipped_area_frac(organs, cam, width=RES, height=RES, near=0.05):
    """Area fraction of organs with any vertex outside the frame (partial crop included)."""
    R, t = look_at(cam)
    fx = 0.5 * width / math.tan(math.radians(cam.fov_y_deg) / 2.0)
    clipped = total = 0.0
    for o in organs:
        total += o.area
        V = o.verts @ R.T + t
        z = V[:, 2]
        ok = z > near
        if not ok.all():
            clipped += o.area
            continue
        X = V[:, 0] / z * fx + width / 2.0
        Y = height / 2.0 - V[:, 1] / z * fx
        if not bool(((X >= 0) & (X <= width) & (Y >= 0) & (Y <= height)).all()):
            clipped += o.area
    return clipped / total if total > 0 else float("nan")


def decompose(organs, cov, P, open_stage=3):
    area = np.array([o.area for o in organs], float)
    is_open = np.array([o.kind == "boll" and o.stage >= open_stage for o in organs])
    C = np.zeros(len(organs), float)
    n = min(len(cov), len(organs))
    C[:n] = cov[:n]
    sumC_all = C.sum()
    sumC_open = C[is_open].sum()
    sumP_all = P.sum()
    sumP_open = P[is_open].sum()
    T = area[is_open].sum() / area.sum()
    V = sumC_open / sumC_all if sumC_all > 0 else np.nan
    Pshare = sumP_open / sumP_all if sumP_all > 0 else np.nan
    OB = V / T if T > 0 else np.nan
    proj = Pshare / T if T > 0 else np.nan
    occ = V / Pshare if Pshare > 0 else np.nan
    return dict(T=float(T), V=float(V), P=float(Pshare), OB=float(OB),
                factor_proj=float(proj), factor_occ=float(occ),
                identity_err=float(abs(OB - proj * occ)) if np.isfinite(OB) else np.nan,
                open_px=float(sumC_open), total_px=float(sumC_all),
                indep_open_px=float(sumP_open), indep_total_px=float(sumP_all))


def _worker(job):
    seed, stage, tt = job
    f = _field()
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    p.seed = seed
    org = build_canopy(p, tt)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])
    rows = []
    for cam, dist, fov in CAMS:
        for el in ELS:
            pcam = pose_grid([0.0], [el], [dist], tgt, fov_y_deg=fov)[0]
            _, _, cov = render_id(tris, tri, pcam, RES, RES)
            P = independent_counts(tris, tri, pcam)
            m = decompose(org, cov, P)
            clip = clipped_area_frac(org, pcam)
            m.update(seed=seed, stage=stage, tt=tt, camera=cam, el=el,
                     clipped_area_frac=clip,
                     opposite=int((m["factor_proj"] - 1) * (m["factor_occ"] - 1) < 0),
                     both_dev=int(min(abs(m["factor_proj"] - 1),
                                      abs(m["factor_occ"] - 1)) > 0.05),
                     near_one=int(abs(m["OB"] - 1) < 0.1))
            m["opposite_both"] = int(m["opposite"] and m["both_dev"])
            rows.append(m)
    return rows


def no_occlusion_check():
    """Isolated bolls: every organ is fully visible, so occlusion factor = 1."""
    organs = []
    for i in range(10):
        x = -0.45 + 0.1 * i
        stage = 3 if i % 2 == 0 else 0
        r = 0.037 if stage == 3 else 0.0175
        v, f = _sphere(np.array([x, 0.0, 0.5]), r)
        organs.append(Organ("boll", 0, stage, 0.0, v, f, area=math.pi * r * r))
    tris, tri = to_triangles(organs)
    cam = pose_grid([0.0], [90.0], [2.0], np.array([0.0, 0.0, 0.5]),
                    fov_y_deg=45.0)[0]
    _, _, cov = render_id(tris, tri, cam, RES, RES)
    P = independent_counts(tris, tri, cam)
    m = decompose(organs, cov, P)
    m.update(scene="isolated bolls", camera="close", el=90.0)
    return m


def oracle_formula():
    path = os.path.join(ROOT, "experiments", "E22_recall_oracle", "out",
                        "oracle_decomposition_raw.csv")
    d = pd.read_csv(path)
    p = d["T_count"].to_numpy(float)
    ro = d["vis_rate_open"].to_numpy(float)
    rc = d["vis_rate_closed"].to_numpy(float)
    den = p * ro + (1 - p) * rc
    pred = np.where(den > 0, 100.0 * p * (1 - p) * (ro - rc) / den, np.nan)
    d["pred_bias_pp"] = pred
    d["formula_diff_pp"] = d["pred_bias_pp"] - d["bias_pp"]
    rows = []
    for keys, g in d.groupby(["stage", "az", "el"]):
        rec = dict(zip(["stage", "az", "el"], keys))
        rec["n"] = len(g)
        rec["bias_mean_actual"] = g["bias_pp"].mean()
        rec["bias_mean_per_scenario"] = g["pred_bias_pp"].mean()
        pp = g["T_count"].mean()
        rro = g["vis_rate_open"].mean()
        rrc = g["vis_rate_closed"].mean()
        den2 = pp * rro + (1 - pp) * rrc
        rec["bias_from_mean_rates"] = (100.0 * pp * (1 - pp) * (rro - rrc) / den2
                                       if den2 > 0 else np.nan)
        rec["max_abs_row_diff"] = g["formula_diff_pp"].abs().max()
        rows.append(rec)
    return d, pd.DataFrame(rows)


def main():
    t0 = time.time()
    jobs = [(seed, stage, tt) for seed in SEEDS for stage, tt in STAGES]
    print(f"E29: {len(jobs)} jobs ({len(jobs) * len(CAMS) * len(ELS)} views)")
    rows = []
    done = 0
    if N_WORKERS <= 1:
        for j in jobs:
            rows += _worker(j)
            done += 1
    else:
        with cf.ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            for rws in ex.map(_worker, jobs, chunksize=1):
                rows += rws
                done += 1
                if done % 5 == 0:
                    print(f"  {done}/{len(jobs)} jobs ({time.time() - t0:.0f}s)")
    raw = pd.DataFrame(rows)
    raw.to_csv(os.path.join(OUT, "decomposition_raw.csv"), index=False)

    summ = raw.groupby(["stage", "camera", "el"]).agg(
        n=("OB", "size"), OB_mean=("OB", "mean"), OB_sd=("OB", "std"),
        proj_mean=("factor_proj", "mean"), proj_sd=("factor_proj", "std"),
        occ_mean=("factor_occ", "mean"), occ_sd=("factor_occ", "std"),
        T_mean=("T", "mean"), V_mean=("V", "mean"), P_mean=("P", "mean"),
        identity_err_max=("identity_err", "max"),
        clipped_area_frac_mean=("clipped_area_frac", "mean"),
        near_one_rate=("near_one", "mean"),
        opposite_rate=("opposite", "mean"),
        both_dev_rate=("both_dev", "mean"),
        opposite_both_rate=("opposite_both", "mean"),
    ).reset_index()
    summ.to_csv(os.path.join(OUT, "decomposition_summary.csv"), index=False)

    cases = raw[(raw.opposite == 1) & (raw.both_dev == 1) & (raw.near_one == 1)].copy()
    cases["cancel_score"] = (cases.factor_proj - 1).abs() + (cases.factor_occ - 1).abs()
    cases = cases.sort_values("cancel_score", ascending=False).head(20)
    cases.to_csv(os.path.join(OUT, "decomposition_cases.csv"), index=False)

    rows_id = [no_occlusion_check()]
    idc = pd.DataFrame(rows_id)
    idc["identity_max"] = float(raw.identity_err.max())
    idc.to_csv(os.path.join(OUT, "identity_check.csv"), index=False)

    d, ofc = oracle_formula()
    ofc.to_csv(os.path.join(OUT, "oracle_formula_check.csv"), index=False)

    print(f"done in {time.time() - t0:.0f}s; max identity error "
          f"{raw.identity_err.max():.2e}; opposite & both-dev "
          f"{int(((raw.opposite == 1) & (raw.both_dev == 1)).sum())}/{len(raw)}")
    print("no-occlusion factors:", idc[["factor_proj", "factor_occ", "OB"]].round(4).to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
