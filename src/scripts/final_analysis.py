r"""Final analysis on the field-calibrated canopy.

Two things are management decisions in Xinjiang cotton, not natural processes:
topping (removes the apex) and defoliation (a harvest aid sprayed ~2 weeks
before picking).  Both change the canopy that a camera sees, so both belong in
the bias analysis as explicit axes.

Part A  three-date validation: model canopy composition versus the UAV images
        (6/30 intact, 7/30 intact, 9/30 fully defoliated)
Part B  bias surface over defoliation x elevation x topping at mid boll-opening

    python scripts/final_analysis.py --root data/changji --out out/final
"""

from __future__ import annotations

import argparse
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cotton.model import Params, build_canopy, to_triangles        # noqa: E402
from cotton.render import pose_grid, render_id, openness_metrics    # noqa: E402
from cotton.detect import detection_metrics                         # noqa: E402
from scripts.fieldcal import read_field, field_params, thermal_time   # noqa: E402

# thermal time from sowing (2024-04-20, base 10 C) and the defoliation state
# The thermal time of each UAV date is taken from the dataset weather file, so
# the dates below are calendar dates, not hand-set thermal times.
DATES = [("2024-06-30", 0.00),
         ("2024-07-30", 0.00),
         ("2024-09-30", 0.95)]
# Measured image composition now comes from E25 (R5-E9), not a hand-typed dict.
# The E25 protocol is fixed in experiments/E25_uav_composition/run.py: full
# resolution, alpha-mask denominator, white = max(R,G,B)>=0.55 and
# saturation<=0.10, green = G>1.10R, G>1.10B, G>=0.20, primary set = the 14
# plot-strip visible images.
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MEASURED_CSV = os.environ.get(
    "COTTON_MEASURED_CSV",
    os.path.join(REPO, "experiments", "E25_uav_composition", "out", "e05_measured.csv"))


def load_measured():
    if not os.path.exists(MEASURED_CSV):
        raise FileNotFoundError(
            f"{MEASURED_CSV} not found; run experiments\\E25_uav_composition\\run.py first")
    df = pd.read_csv(MEASURED_CSV)
    return {str(r["date"]): (float(r["white"]), float(r["green"]))
            for _, r in df.iterrows()}


def composition(p, tt, res=384, el=90.0, az=0.0):
    org = build_canopy(p, tt)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])
    cam = pose_grid([az], [el], [1.6], tgt)[0]
    idb, _, cov = render_id(tris, tri, cam, res, res)
    px = np.bincount(idb[idb >= 0].astype(int), minlength=len(org))
    op = sum(px[i] for i, o in enumerate(org) if o.kind == "boll" and o.stage == 3)
    gr = sum(px[i] for i, o in enumerate(org) if o.kind == "leaf")
    return dict(white=op / res ** 2, green=gr / res ** 2,
                w_over_wg=op / max(op + gr, 1))


def part_a(f, out, root):
    print("=== A. three-date validation (nadir) ===")
    print("  image shares from", MEASURED_CSV)
    print("  %-12s %-7s %-6s %-8s %-8s %-8s %-8s %-8s" %
          ("date", "tt", "defol", "model W", "field W", "model G",
           "field G", "model W/(W+G)"))
    measured = load_measured()
    rows = []
    for date, defol in DATES:
        tt = thermal_time(root, date)
        p = field_params(f)
        p.defoliation = defol
        c = composition(p, tt)
        mw, mg = measured[date]
        print("  %-12s %-7.0f %-6.2f %-8.3f %-8.3f %-8.3f %-8.3f %-8.2f" %
              (date, tt, defol, c["white"], mw, c["green"], mg, c["w_over_wg"]))
        rows.append(dict(date=date, tt=tt, defoliation=defol, model_white=c["white"],
                         field_white=mw, model_green=c["green"], field_green=mg,
                         model_w_over_wg=c["w_over_wg"]))
    pd.DataFrame(rows).to_csv(os.path.join(out, "partA_validation.csv"), index=False)


def part_b(f, out, res=256):
    print("\n=== B. bias surface at mid boll-opening (tt = 1150) ===")
    els = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
    rows = []
    for topping in (12, 15, 18):
        for dens in (12.0, 18.5, 24.0):
            for defol in (0.0, 0.3, 0.6, 0.9):
                p = field_params(f, density=dens, topping=topping)
                p.defoliation = defol
                org = build_canopy(p, 1150.0)
                tris, tri = to_triangles(org)
                h = max(o.verts[:, 2].max() for o in org)
                tgt = np.array([0.0, 0.0, h * 0.55])
                f_px = 0.5 * res / math.tan(math.radians(45.0) / 2.0)
                for cam in pose_grid([0.0, 45.0, 90.0, 135.0], els, [1.6], tgt):
                    _, _, cov = render_id(tris, tri, cam, res, res)
                    ma = openness_metrics(org, cov)
                    md = detection_metrics(org, cov, cam, f_px, 0.2, 60.0)
                    if ma is None or md is None:
                        continue
                    d = cam.pos - tgt
                    el = round(float(np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))), 0)
                    rows.append(dict(topping=topping, density=dens, defoliation=defol,
                                     el=el, OB_area=ma["OB"], T_area=ma["T"],
                                     OB_count=md["OB_count"], OB_det=md["OB_det"]))
        print(f"  topping {topping} done")
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out, "partB_sweep.csv"), index=False)
    return df


def figures(df, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    d = df[(df.density == 18.5) & (df.topping == 15)]
    fig, ax = plt.subplots(figsize=(4.2, 3.1))
    for defol, g in d.groupby("defoliation"):
        s = g.groupby("el")["OB_area"].mean().sort_index()
        ax.plot(s.index, s.values, marker="o", ms=3, label=f"defoliation {defol:.1f}")
    ax.axhline(1.0, ls="--", c="k", lw=0.8)
    ax.set_xlabel("camera elevation (deg)")
    ax.set_ylabel("occlusion bias OB")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_defoliation.png"), dpi=220)
    plt.close(fig)

    fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.9), sharey=True)
    for ax, defol in zip(axes, (0.0, 0.6, 0.9)):
        sub = df[df.defoliation == defol]
        for t in (12, 15, 18):
            s = sub[sub.topping == t].groupby("el")["OB_area"].mean().sort_index()
            ax.plot(s.index, s.values, marker="o", ms=3, label=f"topping {t}")
        ax.axhline(1.0, ls="--", c="k", lw=0.8)
        ax.set_title(f"defoliation {defol:.1f}")
        ax.set_xlabel("elevation (deg)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("OB")
    axes[-1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_defoliation_topping.png"), dpi=220)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=r"data/changji")
    ap.add_argument("--out", default="out/final")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    f = read_field(args.root)
    part_a(f, args.out, args.root)
    df = part_b(f, args.out)
    figures(df, args.out)

    print("\nmean OB_area by (defoliation, elevation), density 18.5, topping 15:")
    d = df[(df.density == 18.5) & (df.topping == 15)]
    print(d.pivot_table(index="el", columns="defoliation",
                        values="OB_area").round(2).to_string())
    print("\nreadouts at nadir (density 18.5):")
    print(df[(df.density == 18.5) & (df.el == 90)]
          .groupby(["topping", "defoliation"])[["OB_area", "OB_count", "OB_det"]]
          .mean().round(2).to_string())
    print(f"\n-> {os.path.abspath(args.out)}")


if __name__ == "__main__":
    main()
