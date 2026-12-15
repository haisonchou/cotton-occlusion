import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SHEETS = os.path.join(OUT, "sheets")
for d in (OUT, SHEETS):
    os.makedirs(d, exist_ok=True)

"""Bias surface on the field-calibrated canopy (measured topology, D9).

Renders at 384 px (E06: converged from 192 px) and, in addition to the CSV,
saves one contact sheet per (topping, density, defoliation): six elevations of
the same canopy, annotated with the bias.  Those sheets are the visual material
the paper draws on.
"""

import math

import argparse

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from cotton.plotstyle import use_paper_style, panel_title, W_FULL

use_paper_style()

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics
from cotton.detect import detection_metrics

RES = 384
ELS = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
AZ = (0.0, 45.0, 90.0, 135.0)
DEFOL = (0.0, 0.3, 0.6, 0.9)
TOPPING = (12, 15, 18)
DENSITY = (12.0, 18.5, 24.0)
PALETTE = {"stem": (0.42, 0.31, 0.18), "branch": (0.50, 0.37, 0.22),
           "leaf": (0.16, 0.36, 0.12)}


def paint(organs, idb, res):
    rgb = np.ones((res, res, 3)) * 0.88
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        if o.kind == "boll":
            rgb[m] = (0.95, 0.94, 0.89) if o.stage == 3 else (0.62, 0.72, 0.34)
        else:
            rgb[m] = PALETTE.get(o.kind, (0.5, 0.5, 0.5))
    return rgb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["all", "csv", "sheets"], default="all")
    args = ap.parse_args()

    f = read_field(DATA)
    f_px = 0.5 * RES / math.tan(math.radians(45.0) / 2.0)
    rows = []
    for topping in TOPPING:
        for dens in DENSITY:
            for defol in DEFOL:
                p = field_params(f, density=dens, topping=topping)
                p.defoliation = defol
                org = build_canopy(p, 1150.0)
                tris, tri = to_triangles(org)
                h = max(o.verts[:, 2].max() for o in org)
                tgt = np.array([0.0, 0.0, h * 0.55])
                # full grid for the CSV
                for cam in (pose_grid(AZ, ELS, [1.6], tgt) if args.only != "sheets" else []):
                    _, _, cov = render_id(tris, tri, cam, RES, RES)
                    ma = openness_metrics(org, cov)
                    md = detection_metrics(org, cov, cam, f_px, 0.2, 80.0)
                    if ma is None or md is None:
                        continue
                    d = cam.pos - tgt
                    el = round(float(np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))), 0)
                    rows.append(dict(topping=topping, density=dens, defoliation=defol,
                                     az=0.0 if abs(cam.pos[1] - tgt[1]) < 1e-6 else None,
                                     el=el, OB_area=ma["OB"], OB_count=md["OB_count"],
                                     OB_det=md["OB_det"]))
                # contact sheet at az = 0
                if args.only == "csv":
                    continue
                cams = pose_grid([0.0], ELS, [1.6], tgt)
                fig, axes = plt.subplots(2, 3, figsize=(W_FULL, 4.2),
                                         gridspec_kw=dict(hspace=0.14, wspace=0.03))
                for ax, cam in zip(axes.ravel(), cams):
                    idb, _, cov = render_id(tris, tri, cam, RES, RES)
                    m = openness_metrics(org, cov)
                    d = cam.pos - tgt
                    el = round(float(np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))), 0)
                    ax.imshow(paint(org, idb, RES))
                    panel_title(ax, f"el {el:.0f}°   OB {m['OB']:.2f}")
                    ax.axis("off")
                fig.text(0.5, 0.005, f"topping {topping}, density {dens:g}, defoliation {defol:.1f}",
                         ha="center")
                fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.08)
                fig.savefig(os.path.join(SHEETS, f"t{topping}_d{dens:g}_f{defol:.1f}.png"),
                            dpi=170, bbox_inches="tight")
                plt.close(fig)
        print(f"  topping {topping} done")

    if args.only == "sheets":
        print(f"-> {len(os.listdir(SHEETS))} contact sheets")
        return
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "bias_surface.csv"), index=False)

    d = df[(df.density == 18.5) & (df.topping == 15)]
    print("\nmean OB_area by (defoliation, elevation), density 18.5, topping 15:")
    print(d.pivot_table(index="el", columns="defoliation", values="OB_area")
          .round(2).to_string())
    print("\nnadir by topping:")
    print(df[df.el == 90].groupby("topping")[["OB_area", "OB_count", "OB_det"]]
          .mean().round(2).to_string())
    print(f"\n-> {os.path.abspath(OUT)}  (+ {len(os.listdir(SHEETS))} contact sheets)")


if __name__ == "__main__":
    main()
