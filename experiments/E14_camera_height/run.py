import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Reference canopy under the 1.6 m close-range camera and a 20 m narrow-FOV camera (B7)."""

import math

import numpy as np
import pandas as pd

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import Camera, pose_grid, render_id, openness_metrics

RES = 384
ELS = (90.0, 60.0, 45.0, 30.0)
D_CLOSE, FOV_CLOSE = 1.6, 45.0
D_FAR = 20.0


def far_pose(az_deg, el_deg, target, fov):
    a, e = math.radians(az_deg), math.radians(el_deg)
    off = D_FAR * np.array([math.cos(e) * math.cos(a),
                            math.cos(e) * math.sin(a),
                            math.sin(e)])
    return Camera(target + off, target, fov_y_deg=fov)


def main():
    f = read_field(DATA)
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    org = build_canopy(p, 1150.0)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])

    # At 20 m, keep the same vertical ground extent as 1.6 m / 45 deg.
    fov_far = 2.0 * math.degrees(math.atan(
        D_CLOSE * math.tan(math.radians(FOV_CLOSE) / 2.0) / D_FAR))
    rows = []
    for el in ELS:
        cam_close = pose_grid([0.0], [el], [D_CLOSE], tgt)[0]
        _, _, cov = render_id(tris, tri, cam_close, RES, RES)
        mc = openness_metrics(org, cov)
        cam_far = far_pose(0.0, el, tgt, fov_far)
        _, _, covf = render_id(tris, tri, cam_far, RES, RES)
        mf = openness_metrics(org, covf)
        rows.append(dict(el=el, T=mc["T"], T_count=mc["T_count"],
                         OB_close=mc["OB"], OB_far=mf["OB"],
                         V_close=mc["V"], V_far=mf["V"]))
        print(f"  el {el:5.1f}: close {mc['OB']:.3f}, far {mf['OB']:.3f}")
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "camera_height.csv"), index=False)
    print(f"far FOV: {fov_far:.2f} deg -> camera_height.csv")
    # also write the FOV in a small text file for the report
    with open(os.path.join(OUT, "camera_height_meta.txt"), "w", encoding="utf-8") as fh:
        fh.write(f"far_distance_m={D_FAR}\nfar_fov_y_deg={fov_far:.6f}\n")


if __name__ == "__main__":
    main()
