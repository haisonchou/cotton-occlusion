r"""Field calibration against the Changji 2024 dataset, and the corrected sweep.

Step 1  read the field measurements (yield quadrats, agronomy, morphology)
Step 2  derive the parameter set from them (no free hand-tuning except where the
        dataset is silent) and print a model-versus-field table
Step 3  re-run the occlusion-bias sweep on that baseline and write the figures

    python scripts/fieldcal.py --root data/changji --out out/fieldcal
"""

from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cotton.model import Params, build_canopy, to_triangles      # noqa: E402
from cotton.render import pose_grid, render_id, openness_metrics  # noqa: E402
from cotton.detect import detection_metrics                       # noqa: E402

SOWING = "2024-04-20"        # sowing date of the 2024 season
HARVEST = "2024-09-25"       # nominal harvest date
BASE_T = 10.0                # base temperature for thermal time (degC)
TT_MID = 1150.0              # degC d; model canopy state with half of the bolls open


# --------------------------------------------------------------------------- #
# 0. thermal time from the dataset weather file
# --------------------------------------------------------------------------- #
def read_weather(root):
    """Daily weather of the Changji dataset (CMA station, 44.2N 87.3E)."""
    path = os.path.join(root, "Weather", "Weather.csv")
    w = pd.read_csv(path, encoding="latin-1")
    w.columns = [c.strip() for c in w.columns]
    tcol = next(c for c in w.columns if "daily_mean" in c.lower())
    w["date"] = pd.to_datetime(w["date"].astype(str).str.strip(), format="%Y%m%d")
    w = w.sort_values("date").reset_index(drop=True)
    w["gdd"] = (w[tcol] - BASE_T).clip(lower=0.0)
    w["tt"] = w["gdd"].cumsum()
    return w[["date", tcol, "gdd", "tt"]]


def thermal_time(root, date):
    """Cumulative GDD (base 10 degC) from sowing to ``date``, in degC d."""
    w = read_weather(root)
    d = pd.Timestamp(date)
    if w["date"].max() < d:
        raise ValueError(f"weather file ends before {date}")
    offset = float(w.loc[w["date"] < pd.Timestamp(SOWING), "tt"].iloc[-1])
    return round(float(w.loc[w["date"] <= d, "tt"].iloc[-1] - offset), 1)


# --------------------------------------------------------------------------- #
# 1. field data
# --------------------------------------------------------------------------- #
def read_field(root):
    y = pd.read_csv(os.path.join(root, "CottonYield.csv"))
    y.columns = [c.strip() for c in y.columns]
    tot = "total_boll_count(Including Open and Unopened Bolls)"
    op = "number_of_open_cotton_bolls"
    y["T"] = y[op] / y[tot]
    y["density"] = y["number_of_plants"] / (1.5 * 2.05)
    y["bolls_plant"] = y[tot] / y["number_of_plants"]

    a = pd.read_csv(os.path.join(root, "Agronomic/Agronomic.csv"))
    a.columns = [c.strip() for c in a.columns]
    m = pd.read_csv(os.path.join(root, "Agronomic/Morphological.csv"))
    m.columns = [c.strip() for c in m.columns]

    # plant 1 has physically plausible internodes (3-10 cm); plants 2-3 do not
    p1 = m[m.crop_batch == 1]
    sec = p1["internode_length(cm)"].dropna()
    a_last = a.iloc[-50:]
    leaf = m["average_leaf_inclination(°)"].dropna()
    branch = m["fruit_branch_inclination(°)"].dropna()

    return dict(
        T=float(y["T"].mean()), T_sd=float(y["T"].std()),
        density=float(y["density"].mean()), density_sd=float(y["density"].std()),
        bolls_plant=float(y["bolls_plant"].mean()), bolls_plant_sd=float(y["bolls_plant"].std()),
        height_cm=float(a_last["plant_hight(cm)"].mean()),
        height_cm_sd=float(a_last["plant_hight(cm)"].std()),
        branches=float(a_last["fruit_branch_count"].mean()),
        branches_sd=float(a_last["fruit_branch_count"].std()),
        leaves=float(a_last["leaf_count"].mean()),
        nodes=int(m[m.crop_batch == 1]["cotton_sections"].max()),
        internode_cm=float(sec.mean()), internode_cm_sd=float(sec.std()),
        leaf_angle=float(leaf.median()), leaf_angle_sd=float(leaf.std()),
        leaf_angle_iqr=float(leaf.quantile(0.75) - leaf.quantile(0.25)),
        branch_angle=float(branch.median()), branch_angle_sd=float(branch.std()),
        branch_angle_iqr=float(branch.quantile(0.75) - branch.quantile(0.25)),
        blade_width_mm=float(m["average_blade_width(mm)"].median()),
        bolls_per_section=m.groupby(["crop_batch", "cotton_sections"])["bell_count"].sum(),
    )


def read_field_params(path):
    """Read a frozen field-informed parameter row.

    The CSV stores the scalars returned by read_field() that field_params()
    consumes.  E27/E28/E29/E32 use this path when the raw Changji data are not
    available locally, so the render experiments can run without redistributed
    field data.
    """
    row = pd.read_csv(path, float_precision="round_trip").iloc[0]
    return dict(
        density=float(row["density_plants_m2"]),
        nodes=int(row["nodes"]),
        internode_cm=float(row["internode_cm"]),
        leaf_angle=float(row["leaf_angle_deg"]),
        branch_angle=float(row["branch_angle_deg"]),
        blade_width_mm=float(row["blade_width_mm"]),
        bolls_plant=float(row["bolls_per_plant"]),
        height_cm=float(row["height_cm"]),
    )


def field_params(f, density=None, topping=15, topology="field"):
    """Parameter set derived from the measurements.

    topology="field"    one fruiting branch per node, one boll per branch
                        (matches the measured 10.9 branches and ~10 bolls/plant)
    topology="legacy"   the earlier two-bolls-per-branch / every-third-node layout,
                        kept only for the comparison reported in D9
    """
    per_plant = max(1, round(f["bolls_plant"]))
    if topology == "field":
        sympod_nodes = 1
        fruit_every = 1
    else:
        sympod_nodes = 2
        fruit_every = 3
    n_nodes = f["nodes"]
    return Params(
        density=density if density else f["density"],
        n_rows=2, n_per_row=7,
        n_nodes=n_nodes, topping_node=topping,
        first_fruit=6, fruit_every=fruit_every, sympod_nodes=sympod_nodes,
        internode_len=f["internode_cm"] / 100.0,
        internode_dia=0.0071,
        branch_len=0.050, branch_dia=0.005,
        leaf_len=f["blade_width_mm"] / 1000.0 * 1.4,   # blade width -> blade length
        leaf_pitch=f["leaf_angle"],
        branch_angle_u=f["branch_angle"],
        boll_r=0.0175,                                  # green boll ~35 mm diameter
        phyllochron=50.0,
        square_to_open=900.0,
        internode_taper=0.45,   # measured internodes shorten towards the top
    )


# --------------------------------------------------------------------------- #
# 2. model versus field
# --------------------------------------------------------------------------- #
def model_summary(p, tt):
    org = build_canopy(p, tt)
    n_plant = p.n_rows * p.n_per_row
    bolls = [o for o in org if o.kind == "boll"]
    open_ = [o for o in bolls if o.stage == 3]
    # mean height over plants, so that it can be compared with the field mean
    hp = {}
    for o in org:
        hp[o.plant] = max(hp.get(o.plant, 0.0), float(o.verts[:, 2].max()))
    return dict(
        height_m=float(np.mean(list(hp.values()))),
        bolls_plant=len(bolls) / n_plant,
        open_frac=len(open_) / max(len(bolls), 1),
        leaf_area=sum(o.area for o in org if o.kind == "leaf") / n_plant,
    )


# --------------------------------------------------------------------------- #
# 3. sweep on the calibrated baseline
# --------------------------------------------------------------------------- #
def sweep(f, out, res=256, tt=TT_MID):
    els = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
    rows = []
    for topping in (12, 15, 18):
        for dens in (6.0, 12.0, 18.5, 24.0, 28.0):
            p = field_params(f, density=dens, topping=topping)
            org = build_canopy(p, tt)
            tris, tri = to_triangles(org)
            h = max(o.verts[:, 2].max() for o in org)
            tgt = np.array([0.0, 0.0, h * 0.55])
            f_px = 0.5 * res / math.tan(math.radians(45.0) / 2.0)
            for cam in pose_grid([0.0, 45.0, 90.0, 135.0], els, [1.6], tgt):
                _, _, cov = render_id(tris, tri, cam, res, res)
                ma = openness_metrics(org, cov)
                md = detection_metrics(org, cov, cam, f_px, 0.2,
                                       80.0 * (res / 384.0) ** 2)
                if ma is None or md is None:
                    continue
                d = cam.pos - tgt
                el = round(float(np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))), 0)
                rows.append(dict(topping=topping, density=dens, el=el,
                                 OB_area=ma["OB"], OB_count=md["OB_count"],
                                 OB_det=md["OB_det"], T_area=ma["T"]))
        print(f"  topping {topping} done")
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out, "fieldcal_sweep.csv"), index=False)
    return df


def figures(df, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    d18 = df[df.density == 18.5]
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.9), sharey=True)
    for ax, t in zip(axes, (12, 15, 18)):
        s = d18[d18.topping == t].groupby("el")[
            ["OB_area", "OB_count", "OB_det"]].mean().sort_index()
        for col, lab in (("OB_area", "area"), ("OB_count", "count"),
                         ("OB_det", "detector")):
            ax.plot(s.index, s[col], marker="o", ms=3, label=lab)
        ax.axhline(1.0, ls="--", c="k", lw=0.8)
        ax.set_title(f"topping node {t}")
        ax.set_xlabel("camera elevation (deg)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("occlusion bias OB")
    axes[-1].legend(fontsize=7, title="readout")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_fieldcal_readouts.png"), dpi=220)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(3.6, 3.0))
    sub = df[df.el == 90].pivot_table(index="density", columns="topping",
                                      values="OB_area", aggfunc="mean")
    for t in sub.columns:
        ax.plot(sub.index, sub[t], marker="o", ms=4, label=f"topping {t}")
    ax.axhline(1.0, ls="--", c="k", lw=0.8)
    ax.set_xlabel("plant density (m$^{-2}$)")
    ax.set_ylabel("OB at nadir")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_fieldcal_density.png"), dpi=220)
    plt.close(fig)
    print("  figures written")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=r"data/changji")
    ap.add_argument("--out", default="out/fieldcal")
    ap.add_argument("--res", type=int, default=256)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    f = read_field(args.root)
    p = field_params(f)
    tt_harv = thermal_time(args.root, HARVEST)
    ms = model_summary(p, tt_harv)

    print("=== field versus model (harvest %s, %.0f degC d) ===" % (HARVEST, tt_harv))
    table = [
        ("plant height (m)", ms["height_m"], f["height_cm"] / 100, "%.2f"),
        ("bolls per plant", ms["bolls_plant"], f["bolls_plant"], "%.1f"),
        ("open fraction", ms["open_frac"], f["T"], "%.2f"),
        ("nodes on main stem", p.n_nodes, f["nodes"], "%d"),
        ("internode (cm)", p.internode_len * 100, f["internode_cm"], "%.1f"),
        ("leaf angle (deg)", p.leaf_pitch, f["leaf_angle"], "%.0f"),
        ("branch angle (deg)", p.branch_angle_u, f["branch_angle"], "%.0f"),
        ("density (m-2)", p.density, f["density"], "%.1f"),
    ]
    for name, mv, fv, fmt in table:
        print(("  %-22s model %8s   field %8s   diff %+7s")
              % (name, fmt % mv, fmt % fv, fmt % (mv - fv)))

    print("\n=== sweep at the half-open canopy (tt = %.0f degC d) ===" % TT_MID)
    df = sweep(f, args.out, args.res)
    figures(df, args.out)

    print("\nnadir OB (density 18.5):")
    print(df[(df.el == 90) & (df.density == 18.5)]
          .groupby("topping")[["OB_area", "OB_count", "OB_det"]]
          .mean().round(2).to_string())
    print("\nOB_area by elevation (all densities):")
    print(df.pivot_table(index="el", columns="topping",
                         values="OB_area").round(2).to_string())
    print(f"\n-> {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
