"""Detection-caliber visibility.

The area-based metric (render.openness_metrics) asks "what share of the visible
pixels belongs to open bolls".  A real system instead runs a detector and
returns a *count*, and a detector silently drops bolls that are heavily occluded
or too small in the image.  This module models that readout:

    a_full  = pi r^2 (f / z)^2        apparent area of an unoccluded boll [px^2]
    phi     = a_vis / a_full          visible fraction of that boll
    detect  = (a_full >= a_min) and (phi >= phi_min)

and then reports the count-caliber shares

    V_det = detected open bolls / detected bolls
    T_det = open bolls / all bolls
    OB_det = V_det / T_det

plus an intermediate, threshold-free "count caliber" that only requires the
boll to be visible at all (phi > 0).
"""

from __future__ import annotations

import math

import numpy as np


def boll_geometry(organs, cam, f_px):
    """Per-boll centre distance, radius, apparent area and visible area."""
    rows = []
    for i, o in enumerate(organs):
        if o.kind != "boll":
            continue
        c = o.verts.mean(axis=0)
        z = float(np.linalg.norm(c - cam.pos))
        r = math.sqrt(o.area / math.pi)          # o.area = pi r^2
        a_full = math.pi * r * r * (f_px / max(z, 1e-6)) ** 2
        rows.append((i, z, r, a_full, o.stage))
    return rows


def detection_metrics(organs, cov, cam, f_px, phi_min=0.2, a_min=80.0):
    geo = boll_geometry(organs, cam, f_px)
    if not geo:
        return None
    n_all = len(geo)
    n_open = sum(1 for _, _, _, _, st in geo if st == 3)

    det = []
    vis = []
    for i, z, r, a_full, st in geo:
        avis = float(cov[i]) if i < len(cov) else 0.0
        phi = min(1.0, avis / max(a_full, 1e-6))
        v = phi > 0.01
        d = v and (a_full >= a_min) and (phi >= phi_min)
        vis.append((v, st))
        det.append((d, st))

    def share(flags):
        n = sum(1 for f, _ in flags if f)
        n_op = sum(1 for f, st in flags if f and st == 3)
        return (n_op / n if n else float("nan")), n

    V_cnt, n_vis = share(vis)
    V_det, n_det = share(det)
    T = n_open / n_all if n_all else float("nan")

    return dict(
        n_boll=n_all, n_open=n_open, n_visible=n_vis, n_detected=n_det,
        T=float(T),
        V_count=float(V_cnt), OB_count=float(V_cnt / T) if T else float("nan"),
        V_det=float(V_det), OB_det=float(V_det / T) if T else float("nan"),
        mean_phi=float(np.mean([min(1.0, (cov[i] if i < len(cov) else 0.0) /
                                   max(a, 1e-6)) for i, _, _, a, _ in geo])),
    )
