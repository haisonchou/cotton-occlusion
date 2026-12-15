"""E21 - empirical leaf-angle uncertainty and joint intervals (R5-E3).

Extends the E19 scalar +/-15 deg joint sample with per-leaf resampling from the
measured leaf/branch inclination distributions (Morphological.csv, n=29/33).
The scalar baseline is the E19 joint sample (same 100 canopies, same views).
Both are summarised with 5/50/95% quantiles and bootstrap 95% CIs.

    python experiments/E21_leaf_angle_empirical/run.py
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

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

RES = 384
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = {"close": (D_CLOSE, FOV_CLOSE), "far": (D_FAR, FOV_FAR)}
VIEWS = (("close", 0.0, 90.0), ("close", 0.0, 45.0),
         ("far", 0.0, 90.0), ("far", 0.0, 45.0), ("far", 0.0, 30.0))


def cam_for(cam, az, el, target):
    dist, fov = CAMS[cam]
    return pose_grid([az], [el], [dist], target, fov_y_deg=fov)[0]


def boot_ci(vals, q, rng, nboot=2000):
    vals = np.asarray(vals, float)
    boots = rng.choice(vals, size=(nboot, len(vals)), replace=True)
    qs = np.quantile(boots, q, axis=1)
    return float(np.quantile(qs, 0.025)), float(np.quantile(qs, 0.975))


def main():
    f = read_field(DATA)
    m = pd.read_csv(os.path.join(DATA, "Agronomic", "Morphological.csv"))
    m.columns = [c.strip() for c in m.columns]
    leaf_angles = m["average_leaf_inclination(°)"].dropna().to_numpy(float)
    branch_angles = m["fruit_branch_inclination(°)"].dropna().to_numpy(float)
    pd.DataFrame({
        "angle": np.concatenate([leaf_angles, branch_angles]),
        "kind": ["leaf"] * len(leaf_angles) + ["branch"] * len(branch_angles),
    }).to_csv(os.path.join(OUT, "leaf_angle_samples.csv"), index=False)
    print(f"leaf n={len(leaf_angles)}, branch n={len(branch_angles)}")

    scalar = pd.read_csv(os.path.join(E19, "camera_joint_raw.csv"))
    scalar = scalar[scalar.apply(
        lambda r: (r.camera, float(r.az), float(r.el)) in VIEWS, axis=1)].copy()
    scalar["variant"] = "scalar"
    cov = scalar.drop_duplicates("sample")[
        ["sample", "topping", "leaf_scale", "internode_scale"]].copy()
    print(f"scalar rows: {len(scalar)}; samples: {len(cov)}")

    rows = []
    t0 = time.time()
    for j, row in cov.iterrows():
        p = field_params(f, topping=int(row.topping))
        p.defoliation = 0.0
        p.seed = 0
        base = field_params(f, topping=15)
        p.leaf_len = base.leaf_len * float(row.leaf_scale)
        p.internode_len = base.internode_len * float(row.internode_scale)
        p.leaf_pitch_samples = tuple(leaf_angles)
        p.branch_angle_samples = tuple(branch_angles)
        org = build_canopy(p, 1150.0)
        tris, tri = to_triangles(org)
        h = max(o.verts[:, 2].max() for o in org)
        tgt = np.array([0.0, 0.0, h * 0.55])
        for cam, az, el in VIEWS:
            pcam = cam_for(cam, az, el, tgt)
            _, _, cov_px = render_id(tris, tri, pcam, RES, RES)
            mm = openness_metrics(org, cov_px)
            if mm is None:
                continue
            rows.append(dict(variant="empirical", sample=int(row["sample"]),
                             camera=cam, az=az, el=el, V=mm["V"], T=mm["T"],
                             T_count=mm["T_count"], OB=mm["OB"]))
        if (j + 1) % 10 == 0:
            print(f"  empirical {j + 1}/{len(cov)} ({time.time() - t0:.1f}s)")
    emp = pd.DataFrame(rows)
    raw = pd.concat([
        scalar[["variant", "sample", "camera", "az", "el", "V", "T",
                "T_count", "OB"]],
        emp,
    ], ignore_index=True)
    raw.to_csv(os.path.join(OUT, "empirical_joint_raw.csv"), index=False)

    rng = np.random.default_rng(0)
    summ = []
    for (variant, cam, az, el), g in raw.groupby(["variant", "camera", "az", "el"]):
        vals = g["OB"].to_numpy(float)
        rec = dict(variant=variant, camera=cam, az=az, el=el, n=len(vals))
        for q, name in ((0.05, "p05"), (0.25, "p25"), (0.50, "p50"),
                        (0.75, "p75"), (0.95, "p95")):
            rec[name] = float(np.quantile(vals, q))
            if name in ("p05", "p50", "p95"):
                rec[name + "_lo"], rec[name + "_hi"] = boot_ci(vals, q, rng)
        summ.append(rec)
    summ = pd.DataFrame(summ)
    summ.to_csv(os.path.join(OUT, "empirical_joint_summary.csv"), index=False)

    pv = summ.pivot_table(index=["camera", "az", "el"], columns="variant",
                          values=["p05", "p50", "p95"])
    print(pv.round(3).to_string())
    print("->", OUT)


if __name__ == "__main__":
    main()
