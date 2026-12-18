"""E32 - boundary-controlled cross-scene calibration.

Reuses the 150 E28 base canopy records and their 90/30/30 split.  For every
base canopy and nominal checkpoint we build:

  * the E28 2x7 reference scene (small);
  * a 2x80 expanded scene that keeps the same 2x7 plants (same plant ids and
    RNG seeds) and adds outer plants around them.

The four target plants are the fixed 2x2 block at columns 3--4 of the
reference canopy (plant ids 3,4,10,11).  The camera target is the same
0.55 x (2x7 canopy height) point in both scene sizes.  The full-frame actual
T_count is the primary calibration label; the target-set reading is the
mechanism diagnostic.

Outputs (experiments/E32_scene_calibration/out/):
  calibration_data.csv
  target_lock_check.csv
  generation_meta.csv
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
E28 = os.path.join(ROOT, "experiments", "E28_bounded_calibration", "out")
os.makedirs(OUT, exist_ok=True)

from scripts.fieldcal import read_field, read_field_params, field_params
from cotton.model import (build_canopy, build_plant, to_triangles,
                          in_row_spacing)
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
ELS = (90.0, 45.0, 30.0, 15.0)
STAGES = (("20pct", 1000.0), ("50pct", 1150.0), ("80pct", 1300.0))
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
N_WORKERS = int(os.environ.get("E32_WORKERS", "8"))
N_SAMPLES = os.environ.get("E32_SAMPLES")
TARGET_PIDS = (3, 4, 10, 11)
TARGET_COLS = (3, 4)
FULL_N_PER_ROW = 80

_FIELD = None


def _field():
    global _FIELD
    if _FIELD is None:
        if os.environ.get("DATA_ROOT") or os.path.isdir(DATA):
            _FIELD = read_field(DATA)
        else:
            _FIELD = read_field_params(FIELD_PARAMS)
    return _FIELD


def _extra_pid(row: int, col_index: int) -> int:
    # Disjoint from the original 0..13 plant ids; deterministic across runs.
    return 1000 + row * 100 + col_index


def extend_scene(p, tt, small_organs):
    """Add the outer columns to the exact E28 2x7 canopy.

    The original 2x7 canopy has columns -3..+3 (plant ids 0..13).  The 2x80
    scene uses columns -39..+40; the original columns are retained unchanged
    (same positions, ids and RNG draws) and only the other columns are added.
    """
    sx = in_row_spacing(p)
    cols = np.arange(-39, 41, dtype=float)
    rows = (np.arange(2, dtype=float) - 0.5) * p.row_spacing
    original_cols = np.arange(-3, 4, dtype=float)
    org = list(small_organs)
    for r, y in enumerate(rows):
        for xcol in cols:
            if np.isclose(xcol, original_cols).any():
                continue
            ci = int(round(xcol + 39.0))
            pid = _extra_pid(r, ci)
            rng = np.random.default_rng(p.seed * 7919 + pid)
            org += build_plant(p, pid, (xcol * sx, y, 0.0), tt, rng)
    return org


def subset_metrics(organs, cov, pids=TARGET_PIDS):
    idx = [i for i, o in enumerate(organs) if o.plant in pids]
    sub = [organs[i] for i in idx]
    if not sub:
        return None
    cov_sub = np.asarray(cov)[idx]
    return openness_metrics(sub, cov_sub)


def _record(sample, split, rec, stage, tt, camera, el, scene, size,
            metrics, target_metrics, h_target):
    m = metrics or {}
    t = target_metrics or {}
    return dict(
        sample=int(sample), split=split, stage=stage, tt=float(tt),
        topping=int(rec["topping"]), leaf_scale=float(rec["leaf_scale"]),
        internode_scale=float(rec["internode_scale"]),
        leaf_pitch=float(rec["leaf_pitch"]),
        branch_angle=float(rec["branch_angle"]),
        seed=int(rec["seed"]), camera=camera, az=0.0, el=float(el),
        scene=scene, n_rows=2, n_per_row=int(size),
        target_height=float(h_target),
        V=m.get("V", np.nan), T=m.get("T", np.nan),
        OB=m.get("OB", np.nan), T_count=m.get("T_count", np.nan),
        n_open=m.get("n_open", np.nan), n_boll=m.get("n_boll", np.nan),
        target_V=t.get("V", np.nan), target_T=t.get("T", np.nan),
        target_OB=t.get("OB", np.nan),
        target_T_count=t.get("T_count", np.nan),
        target_n_open=t.get("n_open", np.nan),
        target_n_boll=t.get("n_boll", np.nan),
    )


def _sample_records():
    d = pd.read_csv(os.path.join(E28, "calibration_data.csv"))
    keep = ["sample", "split", "topping", "leaf_scale", "internode_scale",
            "leaf_pitch", "branch_angle", "seed"]
    rec = (d.drop_duplicates("sample")[keep]
           .sort_values("sample").reset_index(drop=True))
    if N_SAMPLES:
        rec = rec.head(int(N_SAMPLES))
    return rec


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
    p.n_rows = 2
    p.n_per_row = 7
    rows = []
    locks = []
    for stage, tt in STAGES:
        small = build_canopy(p, tt)
        h_small = max(o.verts[:, 2].max() for o in small)
        tgt = np.array([0.0, 0.0, 0.55 * h_small])
        large = extend_scene(p, tt, small)
        # Geometry lock check, independent of rendering.
        target_s = [o for o in small if o.plant in TARGET_PIDS]
        target_l = [o for o in large if o.plant in TARGET_PIDS]
        a_s = float(sum(o.area for o in target_s))
        a_l = float(sum(o.area for o in target_l))
        z_s = float(max(o.verts[:, 2].max() for o in target_s))
        z_l = float(max(o.verts[:, 2].max() for o in target_l))
        locks.append(dict(
            sample=int(rec["sample"]), stage=stage, tt=float(tt),
            target_area_small=a_s, target_area_large=a_l,
            target_height_small=z_s, target_height_large=z_l,
            locked=bool(np.isclose(a_s, a_l) and np.isclose(z_s, z_l)),
            n_organs_small=len(small), n_organs_large=len(large),
        ))

        for scene, size, organs in (("small", 7, small),
                                    ("large", 80, large)):
            tris, tri = to_triangles(organs)
            for cam, dist, fov in CAMS:
                for el in ELS:
                    pcam = pose_grid([0.0], [el], [dist], tgt,
                                     fov_y_deg=fov)[0]
                    _, _, cov = render_id(tris, tri, pcam, RES, RES)
                    m = openness_metrics(organs, cov)
                    mt = subset_metrics(organs, cov)
                    if m is None:
                        continue
                    rows.append(_record(
                        rec["sample"], rec["split"], rec, stage, tt, cam,
                        el, scene, size, m, mt, h_small))
    return rows, locks


def main():
    t0 = time.time()
    rec = _sample_records()
    print(f"E32: {len(rec)} base canopies, {N_WORKERS} workers", flush=True)
    jobs = [r.to_dict() for _, r in rec.iterrows()]
    rows, locks = [], []
    done = 0
    with cf.ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        for rrows, rlocks in ex.map(_worker, jobs):
            rows += rrows
            locks += rlocks
            done += 1
            if done % 10 == 0 or done == len(jobs):
                print(f"  {done}/{len(jobs)} samples ({time.time()-t0:.0f}s)",
                      flush=True)
    d = pd.DataFrame(rows)
    lk = pd.DataFrame(locks)
    d.to_csv(os.path.join(OUT, "calibration_data.csv"), index=False)
    lk.to_csv(os.path.join(OUT, "target_lock_check.csv"), index=False)
    meta = pd.DataFrame([dict(
        experiment="E32", n_samples=len(rec),
        splits="reuses E28 60/20/20 by base canopy",
        scenes="2x7 reference + 2x80 expansion; target-locked 2x2",
        target="cols 3-4 of the E28 2x7 block (ids 3,4,10,11)",
        camera_target="0.55 x 2x7 canopy height, fixed across scene sizes",
        stages="nominal 20/50/80pct at TT 1000/1150/1300",
        views="close/far x 90/45/30/15 deg along row",
        resolution=RES, n_rows=2,
        target_label_scope="extended full-frame actual T_count; target IDs diagnostic",
    )])
    meta.to_csv(os.path.join(OUT, "generation_meta.csv"), index=False)
    print(f"done in {time.time()-t0:.0f}s, rows={len(d)}, "
          f"locked={lk.locked.sum()}/{len(lk)}", flush=True)


if __name__ == "__main__":
    main()
