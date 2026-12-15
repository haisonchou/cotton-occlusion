"""Parameter sensitivity: does the topping -> occlusion-bias result survive?

Reviewers will ask how much of the OB surface is an artefact of the assumed leaf
size / leaf angle / internode length.  We perturb each structural parameter by
+-20 % and re-measure the nadir bias and the unbiased elevation.

    python scripts/sensitivity.py --out out/sens
"""

from __future__ import annotations

import argparse
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cotton.model import Params, build_canopy, to_triangles, leaf_area_index  # noqa: E402
from cotton.render import pose_grid, render_id, openness_metrics             # noqa: E402

VARIANTS = {
    "baseline": {},
    "leaf -20%": dict(leaf_len=0.120 * 0.8),
    "leaf +20%": dict(leaf_len=0.120 * 1.2),
    "leaf angle -15deg": dict(leaf_pitch=53.0),
    "leaf angle +15deg": dict(leaf_pitch=83.0),
    "internode -20%": dict(internode_len=0.045 * 0.8),
    "internode +20%": dict(internode_len=0.045 * 1.2),
    "branch angle -15deg": dict(branch_angle_u=45.0),
    "branch angle +15deg": dict(branch_angle_u=75.0),
    "no jitter": dict(jitter=False),
}

# the leaf pitch is a literal in model.build_plant; emulate the perturbation by
# swapping the module-level default before building
import cotton.model as cm                                                # noqa: E402


def build(name, overrides, topping, tt=1250.0):
    kw = dict(density=18.0, topping_node=topping, seed=0)
    kw.update(overrides)
    p = Params(**kw)
    return p, build_canopy(p, tt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/sens")
    ap.add_argument("--res", type=int, default=192)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    els = (90.0, 75.0, 60.0, 45.0, 30.0, 15.0)
    rows = []
    for name, ov in VARIANTS.items():
        for topping in (12, 15, 18):
            p, organs = build(name, ov, topping)
            tris, tri = to_triangles(organs)
            h = max(o.verts[:, 2].max() for o in organs)
            target = np.array([0.0, 0.0, h * 0.55])
            cams = pose_grid([0.0, 90.0], els, [1.6], target)
            ob = {}
            for cam in cams:
                _, _, cov = render_id(tris, tri, cam, args.res, args.res)
                m = openness_metrics(organs, cov)
                if m:
                    ob.setdefault(m_el(cam, target), []).append(m["OB"])
            # unbiased elevation by interpolation of OB(el)
            xs = sorted(ob)
            ys = [float(np.mean(ob[x])) for x in xs]
            cross = float("nan")
            for i in range(len(xs) - 1):
                if (ys[i] - 1) * (ys[i + 1] - 1) <= 0 and ys[i] != ys[i + 1]:
                    t = (1 - ys[i]) / (ys[i + 1] - ys[i])
                    cross = xs[i] + t * (xs[i + 1] - xs[i])
                    break
            rows.append(dict(variant=name, topping=topping,
                             height=round(h, 3),
                             lai=round(leaf_area_index(p, 1250.0), 2),
                             ob_nadir=round(float(np.mean(ob[90.0])), 3),
                             ob_oblique=round(float(np.mean(ob[30.0])), 3),
                             unbiased_el=round(cross, 1)))

    path = os.path.join(args.out, "sensitivity.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    import pandas as pd
    df = pd.DataFrame(rows)
    print(df.pivot(index="variant", columns="topping",
                   values="ob_nadir").to_string())
    print("\nunbiased elevation:")
    print(df.pivot(index="variant", columns="topping",
                   values="unbiased_el").to_string())
    print(f"\n-> {os.path.abspath(path)}")


def m_el(cam, target):
    d = cam.pos - target
    return round(float(np.degrees(np.arcsin(d[2] / np.linalg.norm(d)))), 0)


if __name__ == "__main__":
    main()
