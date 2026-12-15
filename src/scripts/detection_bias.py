"""Area caliber vs detector caliber: does the readout change the optimal view?

    python scripts/detection_bias.py --out out/detect --res 384

For each (density, topping, elevation) we compute three occlusion-bias ratios
from the same render:
    OB_area   -- pixel-share based (previous sections)
    OB_count  -- share of *visible* bolls (any visibility, no threshold)
    OB_det    -- share of *detected* bolls (occlusion tolerance phi_min,
                 minimum apparent size a_min)
and ask where each readout is unbiased.
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cotton.model import Params, build_canopy, to_triangles                 # noqa: E402
from cotton.render import pose_grid, render_id, openness_metrics            # noqa: E402
from cotton.detect import detection_metrics                                # noqa: E402


def crossing(xs, ys):
    for i in range(len(xs) - 1):
        if (ys[i] - 1) * (ys[i + 1] - 1) <= 0 and ys[i] != ys[i + 1]:
            t = (1 - ys[i]) / (ys[i + 1] - ys[i])
            return float(xs[i] + t * (xs[i + 1] - xs[i]))
    return float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/detect")
    ap.add_argument("--res", type=int, default=384)
    ap.add_argument("--phi-min", type=float, default=0.2)
    ap.add_argument("--a-min", type=float, default=80.0)
    ap.add_argument("--fov", type=float, default=45.0)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    els = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
    rows = []
    f_px = 0.5 * args.res / math.tan(math.radians(args.fov) / 2.0)

    for density in (12.0, 18.0, 24.0):
        for topping in (12, 15, 18):
            p = Params(density=density, topping_node=topping, seed=0)
            organs = build_canopy(p, 1250.0)
            tris, tri = to_triangles(organs)
            h = max(o.verts[:, 2].max() for o in organs)
            target = np.array([0.0, 0.0, h * 0.55])
            for cam in pose_grid([0.0, 90.0], els, [1.6], target):
                idb, _, cov = render_id(tris, tri, cam, args.res, args.res)
                m_area = openness_metrics(organs, cov)
                m_det = detection_metrics(organs, cov, cam, f_px,
                                          args.phi_min, args.a_min)
                if m_area is None or m_det is None:
                    continue
                d = cam.pos - target
                el = float(np.degrees(np.arcsin(d[2] / np.linalg.norm(d))))
                rows.append(dict(density=density, topping=topping,
                                 el=round(el, 1),
                                 OB_area=round(m_area["OB"], 3),
                                 OB_count=round(m_det["OB_count"], 3),
                                 OB_det=round(m_det["OB_det"], 3),
                                 n_detected=m_det["n_detected"],
                                 n_boll=m_det["n_boll"],
                                 mean_phi=round(m_det["mean_phi"], 3)))
            print(f"density {density:g} topping {topping}: {len(rows)} rows")

    import pandas as pd
    df = pd.DataFrame(rows)
    path = os.path.join(args.out, "detection_bias.csv")
    df.to_csv(path, index=False)

    sub = df[df.density == 18]
    piv = sub.pivot_table(index="el", columns="topping",
                          values=["OB_area", "OB_count", "OB_det"],
                          aggfunc="mean").round(2)
    print("\ndensity 18:")
    print(piv.to_string())

    print("\nunbiased elevation by readout (density 18):")
    for col in ("OB_area", "OB_count", "OB_det"):
        for t in (12, 15, 18):
            s = sub[sub.topping == t].groupby("el")[col].mean().sort_index()
            print(f"  {col:8s} topping {t}: {crossing(s.index.values, s.values)}")

    print("\ndetected bolls at nadir (mean):")
    print(sub[sub.el == 90].groupby("topping")[["n_detected", "n_boll"]]
          .mean().round(1).to_string())

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 2.9), sharey=True)
    for ax, t in zip(axes, (12, 15, 18)):
        s = sub[sub.topping == t].groupby("el")[
            ["OB_area", "OB_count", "OB_det"]].mean().sort_index()
        for col, lab in (("OB_area", "area"), ("OB_count", "count"),
                         ("OB_det", "detector")):
            ax.plot(s.index, s[col], marker="o", ms=3, label=lab)
        ax.axhline(1.0, ls="--", c="k", lw=0.8)
        ax.set_title(f"topping {t}")
        ax.set_xlabel("elevation (deg)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("occlusion bias")
    axes[-1].legend(fontsize=7, title="readout")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "fig_readouts.png"), dpi=220)
    print(f"\n-> {os.path.abspath(path)}")
    print(f"-> {os.path.abspath(os.path.join(args.out, 'fig_readouts.png'))}")


if __name__ == "__main__":
    main()
