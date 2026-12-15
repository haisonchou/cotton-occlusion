"""E19 - camera-model curves for the R5 revision (R5-E1).

Compare the close-range 1.6 m / 45 deg camera with a 20 m narrow-FOV camera
(field of view chosen to keep the same ground extent) on the reference canopy.
Grid: 10 seeds x 4 headings x 6 elevations x both cameras.  Also writes:
  - a 100-sample Latin-hypercube canopy perturbation (joint) for both cameras;
  - the 20/50/60/80% opening stages at nadir, 45 along and 45 across.

Outputs (experiments/E19_camera_model/out/):
  camera_curves_raw.csv, camera_curves_summary.csv
  camera_joint_raw.csv, camera_joint_quantiles.csv
  camera_stage_raw.csv, camera_stage_summary.csv

    python experiments/E19_camera_model/run.py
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
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
AZ = (0.0, 45.0, 90.0, 135.0)
ELS = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
SEEDS = tuple(range(10))
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
STAGES = (("20pct", 1000.0), ("50pct", 1150.0),
          ("60pct", 1200.0), ("80pct", 1300.0))
STAGE_VIEWS = ((0.0, 90.0), (0.0, 45.0), (90.0, 45.0))
JOINT_VIEWS = ((0.0, 90.0), (0.0, 60.0), (0.0, 45.0),
               (0.0, 30.0), (0.0, 15.0), (90.0, 45.0))
N_JOINT = 100


def lhs(rng, n, lo, hi):
    edges = np.linspace(lo, hi, n + 1)
    vals = rng.uniform(edges[:-1], edges[1:])
    rng.shuffle(vals)
    return vals


def camera_for(az, el, distance, fov, target):
    return pose_grid([az], [el], [distance], target, fov_y_deg=fov)[0]


def metrics_row(cam, az, el, m):
    return dict(camera=cam, az=az, el=el, V=m["V"], T=m["T"], T_count=m["T_count"],
                OB=m["OB"], OBb=m["OBb"], n_open=m["n_open"], n_boll=m["n_boll"])


def main():
    f = read_field(DATA)
    rows = []
    t0 = time.time()
    for seed in SEEDS:
        p = field_params(f, topping=15)
        p.defoliation = 0.0
        p.seed = seed
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for cam, dist, fov in CAMS:
            for az in AZ:
                for el in ELS:
                    pcam = camera_for(az, el, dist, fov, tgt)
                    _, _, cov = render_id(tris, tri, pcam, RES, RES)
                    m = openness_metrics(org, cov)
                    if m is None:
                        continue
                    rows.append(dict(seed=seed, **metrics_row(cam, az, el, m)))
        print(f"  seed {seed} done ({time.time() - t0:.1f}s)")
    raw = pd.DataFrame(rows)
    raw.to_csv(os.path.join(OUT, "camera_curves_raw.csv"), index=False)

    def summarise(df, keys, val="OB"):
        out = []
        for k, g in df.groupby(list(keys)):
            rec = dict(zip(keys, k))
            rec["n"] = len(g)
            rec["mean"] = g[val].mean()
            sd = g[val].std(ddof=1) if len(g) > 1 else np.nan
            rec["sd"] = sd
            rec["lo"] = rec["mean"] - 1.96 * sd / math.sqrt(len(g))
            rec["hi"] = rec["mean"] + 1.96 * sd / math.sqrt(len(g))
            out.append(rec)
        return pd.DataFrame(out)

    summ = summarise(raw, ["camera", "az", "el"])
    # Add mean V/T/T_count as well (not summarized by the helper).
    extra = raw.groupby(["camera", "az", "el"]).agg(
        V_mean=("V", "mean"), T_mean=("T", "mean"), T_count_mean=("T_count", "mean")
    ).reset_index()
    summ = summ.merge(extra, on=["camera", "az", "el"], how="left")
    summ.to_csv(os.path.join(OUT, "camera_curves_summary.csv"), index=False)

    # ---- joint canopy perturbation --------------------------------------
    base = field_params(f, topping=15)
    rng = np.random.default_rng(0)
    lf = lhs(rng, N_JOINT, 0.8, 1.2)
    inter = lhs(rng, N_JOINT, 0.8, 1.2)
    pitch = lhs(rng, N_JOINT, -15.0, 15.0)
    branch = lhs(rng, N_JOINT, -15.0, 15.0)
    topping = np.resize(np.tile([12, 15, 18], N_JOINT // 3 + 1), N_JOINT)
    rng.shuffle(topping)
    jrows = []
    t1 = time.time()
    for i in range(N_JOINT):
        p = field_params(f, topping=int(topping[i]))
        p.defoliation = 0.0
        p.seed = 0
        p.leaf_len = base.leaf_len * lf[i]
        p.internode_len = base.internode_len * inter[i]
        p.leaf_pitch = base.leaf_pitch + pitch[i]
        p.branch_angle_u = base.branch_angle_u + branch[i]
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for cam, dist, fov in CAMS:
            for az, el in JOINT_VIEWS:
                pcam = camera_for(az, el, dist, fov, tgt)
                _, _, cov = render_id(tris, tri, pcam, RES, RES)
                m = openness_metrics(org, cov)
                if m is None:
                    continue
                jrows.append(dict(sample=i, topping=int(topping[i]),
                                  leaf_scale=float(lf[i]),
                                  internode_scale=float(inter[i]),
                                  leaf_pitch=float(p.leaf_pitch),
                                  branch_angle=float(p.branch_angle_u),
                                  **metrics_row(cam, az, el, m)))
        if (i + 1) % 10 == 0:
            print(f"  joint {i + 1}/{N_JOINT} ({time.time() - t1:.1f}s)")
    jraw = pd.DataFrame(jrows)
    jraw.to_csv(os.path.join(OUT, "camera_joint_raw.csv"), index=False)
    q = jraw.groupby(["camera", "az", "el"])["OB"].quantile(
        [0.05, 0.25, 0.5, 0.75, 0.95]).unstack().reset_index()
    q.columns = ["camera", "az", "el", "p05", "p25", "p50", "p75", "p95"]
    q["n"] = jraw.groupby(["camera", "az", "el"]).size().values
    q.to_csv(os.path.join(OUT, "camera_joint_quantiles.csv"), index=False)

    # ---- opening stages --------------------------------------------------
    srows = []
    t2 = time.time()
    for st_name, tt in STAGES:
        for seed in SEEDS:
            p = field_params(f, topping=15)
            p.defoliation = 0.0
            p.seed = seed
            org = build_canopy(p, tt)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            for cam, dist, fov in CAMS:
                for az, el in STAGE_VIEWS:
                    pcam = camera_for(az, el, dist, fov, tgt)
                    _, _, cov = render_id(tris, tri, pcam, RES, RES)
                    m = openness_metrics(org, cov)
                    if m is None:
                        continue
                    srows.append(dict(stage=st_name, tt=tt, seed=seed,
                                      **metrics_row(cam, az, el, m)))
    sraw = pd.DataFrame(srows)
    sraw.to_csv(os.path.join(OUT, "camera_stage_raw.csv"), index=False)
    ssum = sraw.groupby(["stage", "camera", "az", "el"]).agg(
        n=("OB", "size"), OB_mean=("OB", "mean"),
        OB_sd=("OB", "std"), V_mean=("V", "mean"),
        T_mean=("T", "mean"), T_count_mean=("T_count", "mean")
    ).reset_index()
    ssum.to_csv(os.path.join(OUT, "camera_stage_summary.csv"), index=False)

    meta = pd.DataFrame([
        dict(camera="close", distance_m=D_CLOSE, fov_y_deg=FOV_CLOSE,
             ground_extent_m=2 * D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2)),
        dict(camera="far", distance_m=D_FAR, fov_y_deg=FOV_FAR,
             ground_extent_m=2 * D_FAR * math.tan(math.radians(FOV_FAR) / 2)),
    ])
    meta.to_csv(os.path.join(OUT, "camera_model_meta.csv"), index=False)

    print("\nclose-range vs far-camera (along-row, mean OB):")
    piv = summ[summ.az == 0.0].pivot(index="el", columns="camera", values="mean")
    print(piv.round(3).to_string())
    print("->", OUT)


if __name__ == "__main__":
    main()
