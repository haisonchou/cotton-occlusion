"""E27 - scene-boundary convergence with a locked central target.

Motivation
----------
The review of Paper 592 notes that the elevation closest to OB=1 moves from
30 deg (2x7) to 15 deg (2x14), so the existing tables cannot separate row-end
exposure, frame clipping and a change of the plants being evaluated.  This
experiment fixes the last one:

  * only even grids are used; plant positions and RNG seeds are keyed by the
    *relative* (row, col) offset, so the central 2x2 target plants have the
    same geometry and maturity in every plot size;
  * the camera target height is 0.55 * the target-set height for that seed,
    not 0.55 * the whole-plot height (which changes with plot size);
  * metrics are reported for the central 2x2 target set (diagnostic) and for
    the full frame (the legacy readout);
  * size grid: n_rows {2,4,6} x n_per_row {8,14,20,28,40,56,80}, two camera
    models, elevations 90/60/45/30/15 along the row, 10 seeds, 384^2.

Outputs (experiments/E27_scene_convergence/out/):
  convergence_raw.csv, convergence_summary.csv, convergence_steps.csv,
  angle_rank.csv, target_lock_check.csv, scene_meta.csv

    python experiments/E27_scene_convergence/run.py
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
from cotton.model import build_plant, to_triangles, in_row_spacing
from cotton.render import pose_grid, render_id, openness_metrics, look_at

RES = 384
ELS = (90.0, 60.0, 45.0, 30.0, 15.0)
SEEDS = tuple(range(10))
N_ROWS = (2, 4, 6)
N_PER_ROW = (8, 14, 20, 28, 40, 56, 80)
TT = 1150.0
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0
FOV_FAR = 2.0 * math.degrees(math.atan(
    D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
CAMS = (("close", D_CLOSE, FOV_CLOSE), ("far", D_FAR, FOV_FAR))
N_WORKERS = int(os.environ.get("E27_WORKERS", "3"))

_FIELD = None


def _field():
    global _FIELD
    if _FIELD is None:
        if os.environ.get("DATA_ROOT") or os.path.isdir(DATA):
            _FIELD = read_field(DATA)
        else:
            _FIELD = read_field_params(FIELD_PARAMS)
    return _FIELD


def stable_pid(rel_row: int, rel_col: int) -> int:
    """Stable plant id from relative (half-spacing) offsets, independent of plot size."""
    return (rel_row + 128) * 256 + (rel_col + 128)


TARGET_OFFSETS = ((-1, -1), (-1, 1), (1, -1), (1, 1))
TARGET_IDS = tuple(stable_pid(r, c) for r, c in TARGET_OFFSETS)


def build_locked(p, tt, n_rows, n_per_row, seed):
    """Build an even grid whose plants keep their RNG key under plot expansion."""
    organs = []
    sx = in_row_spacing(p)
    for j in range(n_rows):
        rr = 2 * j - n_rows + 1          # odd: +-1, +-3, ...
        for i in range(n_per_row):
            cc = 2 * i - n_per_row + 1
            x = 0.5 * cc * sx
            y = 0.5 * rr * p.row_spacing
            pid = stable_pid(rr, cc)
            rng = np.random.default_rng(seed * 7919 + pid)
            organs += build_plant(p, pid, (x, y, 0.0), tt, rng)
    return organs


def target_metrics(organs, cov, target_ids):
    """V/T/OB/T_count restricted to the central target plants."""
    plant = np.array([o.plant for o in organs])
    area = np.array([o.area for o in organs])
    is_boll = np.array([o.kind == "boll" for o in organs])
    is_open = np.array([o.kind == "boll" and o.stage >= 3 for o in organs])
    tmask = np.isin(plant, list(target_ids))
    pix = np.zeros(len(organs), float)
    n = min(len(cov), len(organs))
    pix[:n] = cov[:n]
    t_px = float(pix[tmask].sum())
    o_px = float(pix[tmask & is_open].sum())
    t_area = float(area[tmask].sum())
    o_area = float(area[tmask & is_open].sum())
    nb = int((tmask & is_boll).sum())
    no = int((tmask & is_open).sum())
    T = o_area / t_area if t_area > 0 else float("nan")
    V = o_px / t_px if t_px > 0 else float("nan")
    OB = V / T if (T and T > 0 and t_px > 0) else float("nan")
    return dict(
        V=float(V), T=float(T), OB=float(OB),
        T_count=float(no / nb) if nb else float("nan"),
        n_boll=nb, n_open=no,
        target_px=t_px, target_open_px=o_px,
        target_px_frac=t_px / float(RES * RES),
        target_area=t_area, target_open_area=o_area,
    )


def in_frame_fraction(organs, target_ids, cam, width=RES, height=RES,
                      near=0.05):
    """Fraction of target organs (count and area) with any vertex inside the frame."""
    R, t = look_at(cam)
    fx = 0.5 * width / math.tan(math.radians(cam.fov_y_deg) / 2.0)
    n = n_in = 0
    a = a_in = 0.0
    for o in organs:
        if o.plant not in target_ids:
            continue
        V = o.verts @ R.T + t
        z = V[:, 2]
        ok = z > near
        inf = False
        if ok.any():
            X = V[ok, 0] / z[ok] * fx + width / 2.0
            Y = height / 2.0 - V[ok, 1] / z[ok] * fx
            inf = bool(((X >= 0) & (X <= width) & (Y >= 0) & (Y <= height)).any())
        n += 1
        a += float(o.area)
        if inf:
            n_in += 1
            a_in += float(o.area)
    return (n_in / n if n else float("nan"),
            a_in / a if a else float("nan"))


def _worker(job):
    n_rows, n_per_row, seed = job
    f = _field()
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    p.seed = seed
    p.n_rows = n_rows
    p.n_per_row = n_per_row
    organs = build_locked(p, TT, n_rows, n_per_row, seed)
    tris, tri = to_triangles(organs)
    zmax_t = max(o.verts[:, 2].max() for o in organs
                 if o.plant in TARGET_IDS)
    tgt = np.array([0.0, 0.0, 0.55 * zmax_t])

    lock = dict(n_rows=n_rows, n_per_row=n_per_row, seed=seed,
                target_organs=sum(1 for o in organs if o.plant in TARGET_IDS),
                target_bolls=sum(1 for o in organs
                                 if o.plant in TARGET_IDS and o.kind == "boll"),
                target_height=float(zmax_t),
                target_area=float(sum(o.area for o in organs
                                      if o.plant in TARGET_IDS)))

    rows = []
    for cam, dist, fov in CAMS:
        for el in ELS:
            pcam = pose_grid([0.0], [el], [dist], tgt, fov_y_deg=fov)[0]
            _, _, cov = render_id(tris, tri, pcam, RES, RES)
            tm = target_metrics(organs, cov, TARGET_IDS)
            fm = openness_metrics(organs, cov)
            n_in, a_in = in_frame_fraction(organs, TARGET_IDS, pcam)
            if fm is None:
                fm = dict(V=np.nan, T=np.nan, OB=np.nan, T_count=np.nan)
            rows.append(dict(
                n_rows=n_rows, n_per_row=n_per_row, n_plants=n_rows * n_per_row,
                seed=seed, camera=cam, el=el,
                target_V=tm["V"], target_T=tm["T"], target_OB=tm["OB"],
                target_T_count=tm["T_count"],
                target_n_boll=tm["n_boll"], target_n_open=tm["n_open"],
                target_px=tm["target_px"],
                target_px_frac=tm["target_px_frac"],
                target_inframe_org_frac=n_in, target_inframe_area_frac=a_in,
                full_V=fm["V"], full_T=fm["T"], full_OB=fm["OB"],
                full_T_count=fm["T_count"],
                invalid_target=int(not np.isfinite(tm["OB"])),
            ))
    return rows, lock


def summarise(df, keys, cols):
    out = []
    for k, g in df.groupby(list(keys)):
        rec = dict(zip(keys, k))
        rec["n"] = len(g)
        for c in cols:
            v = g[c].dropna()
            rec[c + "_mean"] = float(v.mean()) if len(v) else np.nan
            sd = float(v.std(ddof=1)) if len(v) > 1 else np.nan
            rec[c + "_sd"] = sd
            rec[c + "_lo"] = (rec[c + "_mean"] - 1.96 * sd / math.sqrt(len(v))
                              if len(v) and np.isfinite(sd) else np.nan)
            rec[c + "_hi"] = (rec[c + "_mean"] + 1.96 * sd / math.sqrt(len(v))
                              if len(v) and np.isfinite(sd) else np.nan)
        out.append(rec)
    return pd.DataFrame(out)


def main():
    from_raw = "--from-raw" in sys.argv[1:]
    t0 = time.time()
    if from_raw:
        raw = pd.read_csv(os.path.join(OUT, "convergence_raw.csv"))
        lk = pd.read_csv(os.path.join(OUT, "target_lock_check.csv"))
        print(f"E27: deriving outputs from {len(raw)} raw rows")
    else:
        jobs = [(nr, npr, seed) for nr in N_ROWS for npr in N_PER_ROW
                for seed in SEEDS]
        print(f"E27: {len(jobs)} jobs, {N_WORKERS} workers")
        rows, locks = [], []
        done = 0
        with cf.ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            for rws, lockrow in ex.map(_worker, jobs, chunksize=1):
                rows += rws
                locks.append(lockrow)
                done += 1
                if done % 10 == 0:
                    print(f"  {done}/{len(jobs)} jobs ({time.time() - t0:.0f}s)")
        raw = pd.DataFrame(rows)
        raw.to_csv(os.path.join(OUT, "convergence_raw.csv"), index=False)
        lk = pd.DataFrame(locks)

    summary = summarise(
        raw, ["n_rows", "n_per_row", "camera", "el"],
        ["target_OB", "target_V", "target_T", "target_T_count",
         "full_OB", "full_V", "full_T", "full_T_count",
         "target_px_frac", "target_inframe_area_frac"])
    summary.to_csv(os.path.join(OUT, "convergence_summary.csv"), index=False)

    # ---- paired adjacent-scale steps (per camera and elevation) ----------
    pivot = raw.set_index(["n_rows", "n_per_row", "seed", "camera", "el"])
    steps = []
    for metric in ("target_OB", "full_OB"):
        ser_rows = pivot[metric].unstack("n_per_row")
        ser_across = pivot[metric].unstack("n_rows")
        # along-row steps at n_rows=2 (and the same for 4/6 as "both")
        for nr in N_ROWS:
            sub = ser_rows.xs(nr, level="n_rows")
            for cam in ("close", "far"):
                for el in ELS:
                    s = sub.xs(cam, level="camera").xs(el, level="el")
                    for a, b in zip(N_PER_ROW[:-1], N_PER_ROW[1:]):
                        if a not in s.columns or b not in s.columns:
                            continue
                        dd = (s[b] - s[a]).dropna()
                        if not len(dd):
                            continue
                        steps.append(dict(
                            direction="rows" if nr == 2 else "both",
                            metric=metric, camera=cam, el=el, n_rows=nr,
                            n_per_row_from=a, n_per_row_to=b,
                            n_rows_from=nr, n_rows_to=nr,
                            n=len(dd), mean_diff=float(dd.mean()),
                            sd_diff=float(dd.std(ddof=1)) if len(dd) > 1 else np.nan,
                            lo=float(dd.mean() - 1.96 * dd.std(ddof=1) / math.sqrt(len(dd))) if len(dd) > 1 else np.nan,
                            hi=float(dd.mean() + 1.96 * dd.std(ddof=1) / math.sqrt(len(dd))) if len(dd) > 1 else np.nan,
                            mean_abs=float(dd.abs().mean()),
                            p90_abs=float(dd.abs().quantile(0.90)),
                            frac_gt_005=float((dd.abs() > 0.05).mean()),
                        ))
        # across-row steps at fixed n_per_row
        for npr in N_PER_ROW:
            sub = ser_across.xs(npr, level="n_per_row")
            for cam in ("close", "far"):
                for el in ELS:
                    s = sub.xs(cam, level="camera").xs(el, level="el")
                    for a, b in zip(N_ROWS[:-1], N_ROWS[1:]):
                        if a not in s.columns or b not in s.columns:
                            continue
                        dd = (s[b] - s[a]).dropna()
                        if not len(dd):
                            continue
                        steps.append(dict(
                            direction="across", metric=metric,
                            camera=cam, el=el,
                            n_rows=a, n_per_row=npr,
                            n_rows_from=a, n_rows_to=b,
                            n_per_row_from=npr, n_per_row_to=npr,
                            n=len(dd), mean_diff=float(dd.mean()),
                            sd_diff=float(dd.std(ddof=1)) if len(dd) > 1 else np.nan,
                            lo=float(dd.mean() - 1.96 * dd.std(ddof=1) / math.sqrt(len(dd))) if len(dd) > 1 else np.nan,
                            hi=float(dd.mean() + 1.96 * dd.std(ddof=1) / math.sqrt(len(dd))) if len(dd) > 1 else np.nan,
                            mean_abs=float(dd.abs().mean()),
                            p90_abs=float(dd.abs().quantile(0.90)),
                            frac_gt_005=float((dd.abs() > 0.05).mean()),
                        ))
    pd.DataFrame(steps).to_csv(os.path.join(OUT, "convergence_steps.csv"),
                               index=False)

    # ---- which elevation is closest to OB=1 -----------------------------
    ranks = []
    for (nr, npr, cam), g in raw.groupby(["n_rows", "n_per_row", "camera"]):
        for metric in ("target_OB", "full_OB"):
            m = g.groupby("el")[metric].mean().dropna()
            if not len(m):
                continue
            rank = (m - 1.0).abs().sort_values()
            ranks.append(dict(
                n_rows=nr, n_per_row=npr, camera=cam, metric=metric,
                best_el=float(rank.index[0]),
                best_OB=float(m.loc[rank.index[0]]),
                second_el=float(rank.index[1]) if len(rank) > 1 else np.nan,
                second_OB=float(m.loc[rank.index[1]]) if len(rank) > 1 else np.nan,
                abs_dev_best=float(rank.iloc[0]),
            ))
    pd.DataFrame(ranks).to_csv(os.path.join(OUT, "angle_rank.csv"), index=False)

    # ---- target-lock check ----------------------------------------------
    ref = lk[(lk.n_rows == 2) & (lk.n_per_row == 8)].set_index("seed")
    ref_area = ref["target_area"]
    ref_h = ref["target_height"]
    lk["area_diff_vs_ref"] = lk.apply(
        lambda r: abs(r["target_area"] - ref_area.loc[r["seed"]]), axis=1)
    lk["height_diff_vs_ref"] = lk.apply(
        lambda r: abs(r["target_height"] - ref_h.loc[r["seed"]]), axis=1)
    lk["locked"] = (lk["area_diff_vs_ref"] < 1e-9) & \
                   (lk["height_diff_vs_ref"] < 1e-9)
    lk.to_csv(os.path.join(OUT, "target_lock_check.csv"), index=False)

    meta = pd.DataFrame([dict(
        experiment="E27", n_rows="2,4,6", n_per_row="8,14,20,28,40,56,80",
        seeds="0-9", elevations="90,60,45,30,15", cameras="close,far",
        resolution=RES, tt=TT,
        close_distance_m=D_CLOSE, close_fov_deg=FOV_CLOSE,
        far_distance_m=D_FAR, far_fov_deg=FOV_FAR,
        ground_extent_close_m=2 * D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2),
        ground_extent_far_m=2 * D_FAR * math.tan(math.radians(FOV_FAR) / 2),
        target_set="central 2x2, relative offsets +-1",
        camera_target="0.55 x target-set height per seed (fixed across sizes)",
    )])
    meta.to_csv(os.path.join(OUT, "scene_meta.csv"), index=False)

    print(f"done in {time.time() - t0:.0f}s; locked configs: "
          f"{int(lk.locked.sum())}/{len(lk)}")
    # quick console view
    piv = summary[(summary.camera == "far") & (summary.n_rows == 2)]
    print(piv.pivot_table(index="n_per_row", columns="el",
                          values="target_OB_mean").round(3).to_string())
    print("->", OUT)


if __name__ == "__main__":
    main()
