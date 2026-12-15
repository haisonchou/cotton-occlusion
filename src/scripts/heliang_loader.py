r"""Reader + calibration summary for the Changji (昌吉) cotton dataset.

    data/heliang\
        CottonYield.csv          per-quadrat boll counts -> measured open fraction
        ManagementInfo.csv       irrigation / fertiliser programme, stage dates
        Agronomic/Agronomic.csv  per-plant height, leaf, branch, boll counts
        Agronomic/Morphological.csv  internode, leaf and boll geometry
        Agronomic/DryMatter.csv  organ dry weights
        Weather/Weather.csv      daily Tmean/Tmax/Tmin, rain, radiation

    python scripts/heliang_loader.py --root data/heliang --sowing 20240420 --harvest 20240925
"""

from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

QUADRAT_M2 = 1.5 * 2.05          # 3.075 m2


def read_yield(root):
    y = pd.read_csv(os.path.join(root, "CottonYield.csv"))
    y.columns = [c.strip() for c in y.columns]
    tot = "total_boll_count(Including Open and Unopened Bolls)"
    op = "number_of_open_cotton_bolls"
    out = pd.DataFrame(dict(
        treatment=y["treatment"],
        quadrat=y["1.5m*2.05m"].astype(str),
        n_boll=y[tot],
        n_open=y[op],
        n_plants=y["number_of_plants"],
        lint_kg_ha=y["Lint_cotton_yield (kg/Hectare)"],
    ))
    out["T_open"] = out.n_open / out.n_boll           # measured openness (count)
    out["density"] = out.n_plants / QUADRAT_M2        # plants m-2
    out["bolls_m2"] = out.n_boll / QUADRAT_M2
    out["bolls_per_plant"] = out.n_boll / out.n_plants
    return out


def read_agronomy(root):
    a = pd.read_csv(os.path.join(root, "Agronomic/Agronomic.csv"))
    a = a.rename(columns=lambda c: c.strip())
    keep = ["create_time", "process_batch", "plant_hight(cm)", "leaf_count",
            "fruit_branch_count", "flower_buds_count", "bolls_count", "flower_count"]
    a = a[[c for c in keep if c in a.columns]]
    return a


def read_morphology(root):
    m = pd.read_csv(os.path.join(root, "Agronomic/Morphological.csv"))
    return m.rename(columns=lambda c: c.strip())


def read_weather(root):
    w = pd.read_csv(os.path.join(root, "Weather/Weather.csv"))
    w.columns = [c.strip() for c in w.columns]
    w["date"] = pd.to_datetime(w["date"].astype(int).astype(str), format="%Y%m%d")
    return w


def thermal_time(weather, sowing, harvest, base=10.0, cap=35.0):
    d = weather[(weather.date >= pd.Timestamp(sowing)) &
                (weather.date <= pd.Timestamp(harvest))]
    tmean = d["daily_mean_temperature(°C)"].clip(base, cap)
    tt = float((tmean - base).sum())
    return tt, len(d), float(tmean.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=r"data/heliang")
    ap.add_argument("--sowing", default="20240420")
    ap.add_argument("--harvest", default="20240925")
    args = ap.parse_args()

    y = read_yield(args.root)
    a = read_agronomy(args.root)
    m = read_morphology(args.root)
    w = read_weather(args.root)

    print("=== measured openness (destructive quadrat counts) ===")
    print(f"{len(y)} quadrats, {y.treatment.nunique()} treatments")
    print(f"T_open  mean {y.T_open.mean():.3f}  sd {y.T_open.std():.3f}  "
          f"range {y.T_open.min():.3f}-{y.T_open.max():.3f}")
    print(f"density {y.density.mean():.1f} plants/m2 (range {y.density.min():.1f}-{y.density.max():.1f})")
    print(f"bolls   {y.bolls_m2.mean():.0f}/m2, {y.bolls_per_plant.mean():.1f} per plant")

    print("\n=== measured architecture (Morphological, 2024-08-26) ===")
    for col, unit in [("internode_length(cm)", "cm"), ("internode_diameter(mm)", "mm"),
                      ("fruit_branch_inclination(°)", "deg"),
                      ("average_leaf_inclination(°)", "deg"),
                      ("average_blade_width(mm)", "mm"),
                      ("average_boll_length(mm)", "mm"),
                      ("average_cotton_boll_diameter(mm)", "mm")]:
        if col in m:
            print(f"  {col:38s} {m[col].mean():8.1f} {unit}")

    print("\n=== measured growth (Agronomic) ===")
    g = a.groupby("create_time").agg(
        n=("plant_hight(cm)", "size"), height=("plant_hight(cm)", "mean"),
        leaves=("leaf_count", "mean"), branches=("fruit_branch_count", "mean"),
        buds=("flower_buds_count", "mean"), bolls=("bolls_count", "mean"))
    print(g.round(1).to_string())

    tt, nd, tmean = thermal_time(w, args.sowing, args.harvest)
    print(f"\n=== thermal time {args.sowing} -> {args.harvest} ===")
    print(f"  {nd} days, mean T {tmean:.1f} C, accumulated (base 10) {tt:.0f} C d")

    # what the current model would need to reproduce the measured boll number
    print("\n=== model versus field ===")
    print(f"  height      model 0.78 m        field {g['height'].iloc[-1]/100:.2f} m")
    print(f"  bolls/plant model 21            field {y.bolls_per_plant.mean():.1f}")
    print(f"  leaf angle  model 68 deg        field {m['average_leaf_inclination(°)'].mean():.0f} deg")
    print(f"  branch angle model 60 deg       field {m['fruit_branch_inclination(°)'].mean():.0f} deg")
    print(f"  openness    model (tt=1250) 0.48  field {y.T_open.mean():.2f}")

    out = y.copy()
    out.to_csv("out/heliang_yield.csv", index=False)
    print("\n-> out/heliang_yield.csv")


if __name__ == "__main__":
    main()
