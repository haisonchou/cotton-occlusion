"""E28 - bounded cross-view calibration with grouped splits.

Generates a new grouped dataset: 150 base canopies (Latin-hypercube canopy
parameters x topping 12/15/18 x seed), each observed at 3 opening stages
(nominal 20/50/80% at topping 15; actual T_count by topping), 2 camera models
and 4 elevations along the row.  All dates,
views and camera copies of a base canopy stay in one split (60/20/20 by
canopy, stratified by topping).

The analysis (models, grouped evaluation, bootstrap) is in analyze.py.

Outputs (experiments/E28_bounded_calibration/out/):
  calibration_data.csv, splits.csv, generation_meta.csv

    python experiments/E28_bounded_calibration/run.py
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
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
N_SAMPLES = 150
STAGES = (("20pct", 1000.0), ("50pct", 1150.0), ("80pct", 1300.0))
ELS = (90.0, 45.0, 30.0, 15.0)
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
N_WORKERS = int(os.environ.get("E28_WORKERS", "4"))

_FIELD = None


def _field():
    global _FIELD
    if _FIELD is None:
        if os.environ.get("DATA_ROOT") or os.path.isdir(DATA):
            _FIELD = read_field(DATA)
        else:
            _FIELD = read_field_params(FIELD_PARAMS)
    return _FIELD


def lhs(rng, n, lo, hi):
    edges = np.linspace(lo, hi, n + 1)
    vals = rng.uniform(edges[:-1], edges[1:])
    rng.shuffle(vals)
    return vals


def make_samples():
    rng = np.random.default_rng(20261217)
    lf = lhs(rng, N_SAMPLES, 0.8, 1.2)
    inter = lhs(rng, N_SAMPLES, 0.8, 1.2)
    pitch = lhs(rng, N_SAMPLES, -15.0, 15.0)
    branch = lhs(rng, N_SAMPLES, -15.0, 15.0)
    topping = np.resize(np.tile([12, 15, 18], N_SAMPLES // 3 + 1), N_SAMPLES).copy()
    rng.shuffle(topping)
    s = pd.DataFrame(dict(sample=np.arange(N_SAMPLES), topping=topping.astype(int),
                          leaf_scale=lf, internode_scale=inter,
                          leaf_pitch=pitch, branch_angle=branch))
    s["seed"] = s["sample"] % 10
    split = np.empty(N_SAMPLES, dtype=object)
    for t in (12, 15, 18):
        idx = np.where(topping == t)[0]
        rng.shuffle(idx)
        n = len(idx)
        ntr = int(round(0.6 * n))
        nv = int(round(0.2 * n))
        split[idx[:ntr]] = "train"
        split[idx[ntr:ntr + nv]] = "val"
        split[idx[ntr + nv:]] = "test"
    s["split"] = split
    return s


def _worker(rec):
    f = _field()
    base = field_params(f, topping=15)
    p = field_params(f, topping=int(rec["topping"]))
    p.defoliation = 0.0
    p.seed = int(rec["seed"])
    p.leaf_len = base.leaf_len * float(rec["leaf_scale"])
    p.internode_len = base.internode_len * float(rec["internode_scale"])
    p.leaf_pitch = base.leaf_pitch + float(rec["leaf_pitch"])
    p.branch_angle_u = base.branch_angle_u + float(rec["branch_angle"])
    rows = []
    for stage, tt in STAGES:
        org = build_canopy(p, tt)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for cam, dist, fov in CAMS:
            for el in ELS:
                pcam = pose_grid([0.0], [el], [dist], tgt, fov_y_deg=fov)[0]
                _, _, cov = render_id(tris, tri, pcam, RES, RES)
                m = openness_metrics(org, cov)
                if m is None:
                    continue
                rows.append(dict(
                    sample=int(rec["sample"]), split=rec["split"],
                    stage=stage, tt=tt, topping=int(rec["topping"]),
                    leaf_scale=float(rec["leaf_scale"]),
                    internode_scale=float(rec["internode_scale"]),
                    leaf_pitch=float(rec["leaf_pitch"]),
                    branch_angle=float(rec["branch_angle"]),
                    seed=int(rec["seed"]),
                    camera=cam, az=0.0, el=el,
                    V=m["V"], T=m["T"], OB=m["OB"], OBb=m["OBb"],
                    T_count=m["T_count"], n_open=m["n_open"],
                    n_boll=m["n_boll"],
                ))
    return rows


def main():
    t0 = time.time()
    samples = make_samples()
    samples.to_csv(os.path.join(OUT, "splits.csv"), index=False)
    jobs = [r for _, r in samples.iterrows()]
    rows = []
    done = 0
    with cf.ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        for rws in ex.map(_worker, jobs, chunksize=1):
            rows += rws
            done += 1
            if done % 10 == 0:
                print(f"  {done}/{len(jobs)} samples ({time.time() - t0:.0f}s)")
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "calibration_data.csv"), index=False)
    meta = pd.DataFrame([dict(
        experiment="E28", n_samples=N_SAMPLES,
        splits="60/20/20 by base canopy, stratified by topping",
        stages="nominal 20/50/80pct at TT 1000/1150/1300; actual T_count by topping",
        views="close/far x 90/45/30/15 deg along row",
        resolution=RES, lbe_samples="leaf/internode +-20%, pitch/branch +-15 deg",
        target="whole-frame T_count (open bolls / all bolls)",
    )])
    meta.to_csv(os.path.join(OUT, "generation_meta.csv"), index=False)
    print(f"done in {time.time() - t0:.0f}s, {len(df)} rows")
    print(df.groupby("split").size().to_string())


if __name__ == "__main__":
    main()
