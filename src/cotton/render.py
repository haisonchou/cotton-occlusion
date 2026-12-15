"""Software renderer + visibility metrics.

Purpose: the *analysis* sweep (thousands of views) must not depend on a GPU
renderer.  For every view we only need an instance-ID buffer: each pixel stores
which organ it shows.  That is enough to compute

    V  = visible open-boll pixels / visible organ pixels        (what a camera sees)
    T  = open-boll area / total organ area                      (ground truth)
    OB = V / T                                                  (occlusion bias)

A beauty render (Blender/Cycles) is only needed for paper figures and for the
optional learn-a-regressor experiment; it is not on the critical path.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


# --------------------------------------------------------------------------- #
# camera
# --------------------------------------------------------------------------- #
@dataclass
class Camera:
    pos: np.ndarray
    target: np.ndarray
    up: np.ndarray = None
    fov_y_deg: float = 45.0

    def __post_init__(self):
        self.pos = np.asarray(self.pos, float)
        self.target = np.asarray(self.target, float)
        if self.up is None:
            self.up = np.array([0.0, 0.0, 1.0])
        self.up = np.asarray(self.up, float)


def look_at(cam: Camera):
    """Return (R, t) mapping world -> camera coords (x right, y up, z forward)."""
    f = cam.target - cam.pos
    n = np.linalg.norm(f)
    f = f / (n if n > 1e-9 else 1.0)
    up = cam.up
    if abs(np.dot(up, f)) > 0.999:
        up = np.array([0.0, 1.0, 0.0])
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    R = np.stack([r, u, f])          # rows = camera axes
    t = -R @ cam.pos
    return R, t


def pose_grid(azimuths, elevations, distances, target, fov_y_deg=45.0):
    """Cartesian product of spherical viewpoints around `target`.

    elevation 90 deg = straight down (nadir), 0 deg = horizontal.
    `fov_y_deg` defaults to the close-range 45 deg camera used elsewhere.
    """
    out = []
    for az in azimuths:
        for el in elevations:
            for d in distances:
                a, e = math.radians(az), math.radians(el)
                off = d * np.array([math.cos(e) * math.cos(a),
                                    math.cos(e) * math.sin(a),
                                    math.sin(e)])
                out.append(Camera(target + off, np.asarray(target, float),
                                  fov_y_deg=fov_y_deg))
    return out


# --------------------------------------------------------------------------- #
# rasteriser
# --------------------------------------------------------------------------- #
def render_id(tris: np.ndarray, tri_organ: np.ndarray, cam: Camera,
              width: int = 192, height: int = 192,
              near: float = 0.05, min_px2: float = 0.6):
    """Rasterise triangles into an instance-ID buffer.

    Returns (idbuf, zbuf, cov_px) where cov_px[i] is the number of pixels that
    organ i covers.  Triangles are drawn with a z-buffer; no anti-aliasing, so
    every pixel belongs to exactly one organ.
    """
    R, t = look_at(cam)
    if len(tris) == 0:
        return (np.full((height, width), -1, np.int32),
                np.full((height, width), np.inf), np.zeros(0, np.int32))

    # world -> camera
    V = tris.reshape(-1, 3) @ R.T + t
    V = V.reshape(-1, 3, 3)

    z = V[:, :, 2]
    keep = np.all(z > near, axis=1)
    V, z = V[keep], z[keep]
    org = tri_organ[keep] if tri_organ is not None else None
    if len(V) == 0:
        return (np.full((height, width), -1, np.int32),
                np.full((height, width), np.inf), np.zeros(0, np.int32))

    fx = 0.5 * width / math.tan(math.radians(cam.fov_y_deg) / 2.0)
    fy = fx
    cx, cy = width / 2.0, height / 2.0
    X = V[:, :, 0] / z * fx + cx
    Y = cy - V[:, :, 1] / z * fy          # image y down

    # signed area in pixels for culling
    area2 = ((X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0])
             - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0]))
    big = np.abs(area2) > 2.0 * min_px2
    X, Y, Z, org = X[big], Y[big], z[big], (org[big] if org is not None else None)
    if len(X) == 0:
        return (np.full((height, width), -1, np.int32),
                np.full((height, width), np.inf), np.zeros(0, np.int32))

    idbuf = np.full((height, width), -1, np.int32)
    zbuf = np.full((height, width), np.inf)

    # painter's order does not matter thanks to the z-test
    for k in range(len(X)):
        x0, x1, x2 = X[k]
        y0, y1, y2 = Y[k]
        lo_x = max(int(math.floor(min(x0, x1, x2))), 0)
        hi_x = min(int(math.ceil(max(x0, x1, x2))), width - 1)
        lo_y = max(int(math.floor(min(y0, y1, y2))), 0)
        hi_y = min(int(math.ceil(max(y0, y1, y2))), height - 1)
        if lo_x > hi_x or lo_y > hi_y:
            continue
        xs = np.arange(lo_x, hi_x + 1)
        ys = np.arange(lo_y, hi_y + 1)
        px, py = np.meshgrid(xs + 0.5, ys + 0.5)

        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-12:
            continue
        w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / d
        w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / d
        w2 = 1.0 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        zz = w0 * Z[k, 0] + w1 * Z[k, 1] + w2 * Z[k, 2]
        sub_z = zbuf[lo_y:hi_y + 1, lo_x:hi_x + 1]
        sub_id = idbuf[lo_y:hi_y + 1, lo_x:hi_x + 1]
        m = inside & (zz < sub_z)
        sub_z[m] = zz[m]
        if org is not None:
            sub_id[m] = org[k]

    n_org = int(tri_organ.max()) + 1 if (tri_organ is not None and len(tri_organ)) else 0
    cov = np.bincount(idbuf[idbuf >= 0].ravel(), minlength=n_org).astype(np.int64) \
        if n_org else np.zeros(0, np.int64)
    return idbuf, zbuf, cov


# --------------------------------------------------------------------------- #
# metrics
# --------------------------------------------------------------------------- #
def openness_metrics(organs, cov, open_stage: int = 3):
    """V, T and the occlusion-bias ratio for one view.

    V uses *pixels* (what the camera sees), T uses *organ areas* (ground truth).
    Both are shares of their respective totals, so the ratio is scale free.
    """
    pix = np.zeros(len(organs))
    n = min(len(cov), len(organs))
    pix[:n] = cov[:n]

    is_open = np.array([o.kind == "boll" and o.stage >= open_stage for o in organs])
    is_boll = np.array([o.kind == "boll" for o in organs])
    area = np.array([o.area for o in organs])

    tot_pix = pix.sum()
    tot_area = area.sum()
    if tot_pix <= 0 or tot_area <= 0 or is_boll.sum() == 0:
        return None
    V = pix[is_open].sum() / tot_pix
    T = area[is_open].sum() / tot_area
    # boll-restricted variant: removes the confound of stem/leaf visibility
    boll_pix = pix[is_boll].sum()
    Vb = pix[is_open].sum() / boll_pix if boll_pix > 0 else float("nan")
    Tb = area[is_open].sum() / area[is_boll].sum()
    return dict(
        V=float(V),
        T=float(T),
        OB=float(V / T) if T > 0 else float("nan"),
        Vb=float(Vb),
        Tb=float(Tb),
        OBb=float(Vb / Tb) if Tb > 0 else float("nan"),
        T_count=float(is_open.sum() / max(is_boll.sum(), 1)),
        n_open=int(is_open.sum()),
        n_boll=int(is_boll.sum()),
        open_px=int(pix[is_open].sum()),
        organ_px=int(tot_pix),
    )


def shade_rgb(organs, idbuf):
    """Flat-shaded preview (for eyeballing geometry, not for training)."""
    colors = {
        "stem": (120, 90, 40),
        "branch": (140, 105, 50),
        "leaf": (60, 120, 45),
    }
    boll_cols = {0: (70, 110, 50), 1: (215, 200, 60),
                 2: (95, 135, 60), 3: (238, 236, 226)}
    img = np.full(idbuf.shape + (3,), 255, np.uint8)
    for i, o in enumerate(organs):
        c = boll_cols.get(o.stage, (0, 0, 0)) if o.kind == "boll" else colors.get(o.kind, (0, 0, 0))
        img[idbuf == i] = c
    return img
