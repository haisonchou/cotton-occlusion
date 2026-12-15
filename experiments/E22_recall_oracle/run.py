"""E22 - detector recall and oracle-count decomposition (R5-E4).

Two checks:
  1. Detector proxy: a fine grid of phi_min and A_min, at the half-open reference
     canopy, both cameras, 10 seeds; reports error vs T_count, recall of open
     bolls (over all open bolls and over visible open bolls) and the minimum
     recall among settings with |mean error| <= 10 percentage points.
  2. Oracle count: visibility rates of open/closed bolls at 20/50/80% opening,
     nadir and 45 along, 10 seeds (extends E16).

    python experiments/E22_recall_oracle/run.py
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

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id
from cotton.detect import boll_geometry

RES = 384
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
PHIS = (0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8)
AMINS = (20.0, 40.0, 80.0, 160.0, 320.0)
DET_VIEWS = ((0.0, 90.0), (0.0, 60.0), (0.0, 45.0),
             (0.0, 30.0), (0.0, 15.0), (90.0, 45.0))
SEEDS = tuple(range(10))
STAGES = (("20pct", 1000.0), ("50pct", 1150.0), ("80pct", 1300.0))
ORACLE_VIEWS = ((0.0, 90.0), (0.0, 45.0))


def cam_for(az, el, distance, fov, target):
    return pose_grid([az], [el], [distance], target, fov_y_deg=fov)[0]


def per_boll(org, cov, cam, f_px):
    geo = boll_geometry(org, cam, f_px)
    out = []
    for i, z, r, a_full, stage in geo:
        avis = float(cov[i]) if i < len(cov) else 0.0
        phi = min(1.0, avis / max(a_full, 1e-6))
        out.append(dict(i=i, stage=stage, a_full=a_full, avis=avis,
                        phi=phi, visible=phi > 0.01))
    return out


def main():
    f = read_field(DATA)
    det_rows = []
    t0 = time.time()
    for cam, dist, fov in CAMS:
        f_px = 0.5 * RES / math.tan(math.radians(fov) / 2.0)
        for az, el in DET_VIEWS:
            for seed in SEEDS:
                p = field_params(f, topping=15)
                p.defoliation = 0.0
                p.seed = seed
                org = build_canopy(p, 1150.0)
                tris, tri = to_triangles(org)
                h = max(o.verts[:, 2].max() for o in org)
                tgt = np.array([0.0, 0.0, h * 0.55])
                pcam = cam_for(az, el, dist, fov, tgt)
                _, _, cov = render_id(tris, tri, pcam, RES, RES)
                bolls = per_boll(org, cov, pcam, f_px)
                n_all = len(bolls)
                n_open = sum(1 for b in bolls if b["stage"] == 3)
                n_vis_open = sum(1 for b in bolls if b["visible"] and b["stage"] == 3)
                T_count = n_open / n_all if n_all else np.nan
                for phi_min in PHIS:
                    for a_min in AMINS:
                        det = [b for b in bolls if b["visible"] and
                               b["a_full"] >= a_min and b["phi"] >= phi_min]
                        n_det = len(det)
                        n_det_open = sum(1 for b in det if b["stage"] == 3)
                        V_det = n_det_open / n_det if n_det else np.nan
                        det_rows.append(dict(
                            camera=cam, az=az, el=el, seed=seed,
                            phi_min=phi_min, a_min=a_min,
                            n_all=n_all, n_open=n_open, n_visible_open=n_vis_open,
                            n_detected=n_det, n_detected_open=n_det_open,
                            V_det=V_det, T_count=T_count,
                            err_det_vs_Tcount_pp=100.0 * (V_det - T_count),
                            recall_open_all=(n_det_open / n_open if n_open else np.nan),
                            recall_open_visible=(n_det_open / n_vis_open if n_vis_open else np.nan),
                            recall_all=(n_det / n_all if n_all else np.nan),
                        ))
            print(f"  detector {cam} {az:.0f}/{el:.0f} ({time.time() - t0:.1f}s)")
    det = pd.DataFrame(det_rows)
    det.to_csv(os.path.join(OUT, "detector_recall_raw.csv"), index=False)
    dsum = det.groupby(["camera", "az", "el", "phi_min", "a_min"]).agg(
        n=("seed", "size"),
        err_mean_pp=("err_det_vs_Tcount_pp", "mean"),
        err_sd_pp=("err_det_vs_Tcount_pp", "std"),
        recall_mean=("recall_open_all", "mean"),
        recall_min=("recall_open_all", "min"),
        recall_visible_mean=("recall_open_visible", "mean"),
        n_detected_mean=("n_detected", "mean"),
    ).reset_index()
    dsum.to_csv(os.path.join(OUT, "detector_recall_summary.csv"), index=False)

    # Minimum recall among settings whose mean error is within +/-10 points.
    req = []
    for (cam, az, el), g in dsum.groupby(["camera", "az", "el"]):
        ok = g[g.err_mean_pp.abs() <= 10.0]
        if len(ok):
            best = ok.loc[ok.recall_mean.idxmin()]
            req.append(dict(camera=cam, az=az, el=el, n_settings=len(ok),
                            min_recall=best.recall_mean,
                            min_recall_visible=best.recall_visible_mean,
                            phi_min=best.phi_min, a_min=best.a_min,
                            err_mean_pp=best.err_mean_pp))
        else:
            req.append(dict(camera=cam, az=az, el=el, n_settings=0,
                            min_recall=np.nan, min_recall_visible=np.nan,
                            phi_min=np.nan, a_min=np.nan, err_mean_pp=np.nan))
    req = pd.DataFrame(req)
    req.to_csv(os.path.join(OUT, "required_recall.csv"), index=False)

    # ---- oracle visibility decomposition ---------------------------------
    orows = []
    t1 = time.time()
    fov = FOV_CLOSE
    f_px = 0.5 * RES / math.tan(math.radians(fov) / 2.0)
    for st_name, tt in STAGES:
        for az, el in ORACLE_VIEWS:
            for seed in SEEDS:
                p = field_params(f, topping=15)
                p.defoliation = 0.0
                p.seed = seed
                org = build_canopy(p, tt)
                tris, tri = to_triangles(org)
                h = max(o.verts[:, 2].max() for o in org)
                tgt = np.array([0.0, 0.0, h * 0.55])
                pcam = cam_for(az, el, D_CLOSE, fov, tgt)
                _, _, cov = render_id(tris, tri, pcam, RES, RES)
                bolls = per_boll(org, cov, pcam, f_px)
                n_open = sum(1 for b in bolls if b["stage"] == 3)
                n_closed = len(bolls) - n_open
                v_open = sum(1 for b in bolls if b["visible"] and b["stage"] == 3)
                v_closed = sum(1 for b in bolls if b["visible"] and b["stage"] != 3)
                readout = v_open / (v_open + v_closed) if (v_open + v_closed) else np.nan
                T_count = n_open / len(bolls) if bolls else np.nan
                orows.append(dict(
                    stage=st_name, tt=tt, az=az, el=el, seed=seed,
                    n_open=n_open, n_closed=n_closed,
                    vis_open=v_open, vis_closed=v_closed,
                    vis_rate_open=v_open / n_open if n_open else np.nan,
                    vis_rate_closed=v_closed / n_closed if n_closed else np.nan,
                    oracle_readout=readout, T_count=T_count,
                    bias_pp=100.0 * (readout - T_count),
                ))
        print(f"  oracle {st_name} ({time.time() - t1:.1f}s)")
    oraw = pd.DataFrame(orows)
    oraw.to_csv(os.path.join(OUT, "oracle_decomposition_raw.csv"), index=False)
    osum = oraw.groupby(["stage", "az", "el"]).agg(
        n=("seed", "size"), n_open=("n_open", "mean"),
        n_closed=("n_closed", "mean"), vis_open=("vis_open", "mean"),
        vis_closed=("vis_closed", "mean"),
        vis_rate_open=("vis_rate_open", "mean"),
        vis_rate_closed=("vis_rate_closed", "mean"),
        oracle_readout=("oracle_readout", "mean"),
        T_count=("T_count", "mean"), bias_pp=("bias_pp", "mean"),
        bias_sd_pp=("bias_pp", "std"),
    ).reset_index()
    osum.to_csv(os.path.join(OUT, "oracle_decomposition_summary.csv"), index=False)

    print("\nrequired recall (mean over seeds, settings with |error|<=10 pp):")
    print(req.round(3).to_string(index=False))
    print("\noracle bias (pp):")
    print(osum[["stage", "az", "el", "vis_rate_open", "vis_rate_closed",
                "bias_pp", "bias_sd_pp"]].round(3).to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
