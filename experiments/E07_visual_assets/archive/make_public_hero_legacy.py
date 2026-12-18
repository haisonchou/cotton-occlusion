"""Build the public README hero: same canopy under close/far camera models."""
from __future__ import annotations

import math
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("DATA_ROOT", "data/changji")
OUT = os.path.join(ROOT, "docs", "assets", "archive")
os.makedirs(OUT, exist_ok=True)

from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics
from scripts.fieldcal import read_field, field_params

RES = 512
TT = 1150.0
CROP = 0.06
PALETTE = {"stem": (0.42, 0.31, 0.18), "branch": (0.50, 0.37, 0.22),
           "leaf": (0.16, 0.36, 0.12)}


def colour_of(o):
    if o.kind == "boll":
        return (0.95, 0.94, 0.89) if o.stage == 3 else (0.62, 0.72, 0.34)
    return PALETTE.get(o.kind, (0.5, 0.5, 0.5))


def depth_shading(rgb, zbuf, strength=0.45, light=(-0.35, -0.45, 0.82)):
    z = np.where(np.isfinite(zbuf), zbuf, np.nan)
    gy, gx = np.gradient(np.nan_to_num(z, nan=np.nanmedian(z)))
    scale = 0.002 * np.nanmax(np.abs(z)) if np.isfinite(z).any() else 1.0
    n = np.dstack([-gx / scale, -gy / scale, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    L = np.array(light) / np.linalg.norm(light)
    lam = np.clip(n @ L, 0, 1)
    shade = (1 - strength) + strength * (0.35 + 0.9 * lam)
    return np.clip(rgb * shade[..., None], 0, 1)


def render(org, tris, tri, cam):
    idb, zbuf, cov = render_id(tris, tri, cam, RES, RES)
    rgb = np.ones((RES, RES, 3)) * 0.88
    for i, o in enumerate(org[: idb.max() + 1]):
        m = idb == i
        if m.any():
            rgb[m] = colour_of(o)
    return depth_shading(rgb, zbuf), cov


def crop(img):
    a, b = int(RES * CROP), int(RES * (1 - CROP))
    return img[a:b, a:b]


def main():
    f = read_field(DATA)
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    p.seed = 0
    org = build_canopy(p, TT)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])
    far_fov = 2.0 * math.degrees(math.atan(
        1.6 * math.tan(math.radians(45.0) / 2.0) / 20.0))
    panels = [
        ("close", 1.6, 45.0, 90.0, "1.6 m, nadir"),
        ("20 m", 20.0, far_fov, 90.0, "20 m, nadir"),
        ("close", 1.6, 45.0, 45.0, "1.6 m, 45° along rows"),
        ("20 m", 20.0, far_fov, 30.0, "20 m, 30° along rows"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(10.0, 7.2))
    for ax, (tag, dist, fov, el, label) in zip(axes.ravel(), panels):
        cam = pose_grid([0.0], [el], [dist], tgt, fov_y_deg=fov)[0]
        rgb, cov = render(org, tris, tri, cam)
        m = openness_metrics(org, cov)
        ax.imshow(crop(rgb))
        ax.axis("off")
        ax.set_title(f"{label}   |   OB = {m['OB']:.2f}", fontsize=14, pad=8)
    fig.suptitle("Same canopy. Same bolls. Different camera.",
                 fontsize=19, fontweight="bold", y=0.985)
    fig.text(0.5, 0.015,
             "OB = ratio of visible white area to the canopy's true white area; example seed-0 canopies.",
             ha="center", fontsize=10, color="#444444")
    fig.tight_layout(rect=(0.01, 0.04, 0.99, 0.955))
    fig.savefig(os.path.join(OUT, "hero_same_canopy_legacy.webp"), dpi=160)
    print("wrote", os.path.join(OUT, "hero_same_canopy_legacy.webp"))


if __name__ == "__main__":
    main()
