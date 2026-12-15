import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
ASSETS = os.path.join(ROOT, "results", "assets")
FIG = os.path.join(ROOT, "results", "figures")
for d in (OUT, ASSETS, FIG):
    os.makedirs(d, exist_ok=True)

"""Visual assets for the ICME submission.

Labels sit above each panel, never on the artwork, and every figure uses the
paper style (Times serif, 8.5 pt) so the plates match the body text.

    python experiments/E07_visual_assets/run.py
"""

import numpy as np
import matplotlib.pyplot as plt

from cotton.plotstyle import use_paper_style, panel_title, W_FULL
from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, to_triangles
from cotton.render import pose_grid, render_id, openness_metrics

use_paper_style()

RES = 512
TT = 1150.0
DIST = 1.60
CROP = 0.06
PALETTE = {"stem": (0.42, 0.31, 0.18), "branch": (0.50, 0.37, 0.22),
           "leaf": (0.16, 0.36, 0.12)}


def colour_of(organ):
    if organ.kind == "boll":
        return (0.95, 0.94, 0.89) if organ.stage == 3 else (0.62, 0.72, 0.34)
    return PALETTE.get(organ.kind, (0.5, 0.5, 0.5))


def depth_shading(rgb, zbuf, strength=0.45, light=(-0.35, -0.45, 0.82)):
    z = np.where(np.isfinite(zbuf), zbuf, np.nan)
    gy, gx = np.gradient(np.nan_to_num(z, nan=np.nanmedian(z)))
    scale = 0.002 * np.nanmax(np.abs(z)) if np.isfinite(z).any() else 1.0
    n = np.dstack([-gx / scale, -gy / scale, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    L = np.array(light) / np.linalg.norm(light)
    lam = np.clip(n @ L, 0, 1)
    shade = (1 - strength) + strength * (0.35 + 0.9 * lam)
    out = np.clip(rgb * shade[..., None], 0, 1)
    return np.where(np.isfinite(zbuf)[..., None], out, rgb)


def render_view(organs, tris, tri, cam, res=RES):
    idb, zbuf, cov = render_id(tris, tri, cam, res, res)
    rgb = np.ones((res, res, 3)) * 0.88
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        rgb[m] = colour_of(o)
    return idb, depth_shading(rgb, zbuf), cov


def visibility_map(idb, organs):
    out = np.ones((idb.shape[0], idb.shape[1], 3)) * 0.97
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        if o.kind == "boll" and o.stage == 3:
            out[m] = (1.0, 0.55, 0.05)
        else:
            out[m] = (0.74, 0.74, 0.74)
    return out


def crop(img):
    h = img.shape[0]
    a, b = int(h * CROP), int(h * (1 - CROP))
    return img[a:b, a:b]


def main():
    f = read_field(DATA)
    p = field_params(f, topping=15)
    p.defoliation = 0.0
    org = build_canopy(p, TT)
    tris, tri = to_triangles(org)
    h = max(o.verts[:, 2].max() for o in org)
    tgt = np.array([0.0, 0.0, h * 0.55])
    print(f"canopy: {len(org)} organs, {len(tris)} triangles, height {h:.2f} m")

    views = [("nadir", 90.0, 0.0),
             ("60°, along rows", 60.0, 0.0),
             ("60°, across rows", 60.0, 90.0)]

    fig, axes = plt.subplots(2, 3, figsize=(W_FULL, 3.9),
                             gridspec_kw=dict(wspace=0.04, hspace=0.14))
    for k, (label, el, az) in enumerate(views):
        cam = pose_grid([az], [el], [DIST], tgt)[0]
        idb, rgb, cov = render_view(org, tris, tri, cam)
        m = openness_metrics(org, cov)
        axes[0, k].imshow(crop(rgb))
        panel_title(axes[0, k], label)
        axes[0, k].axis("off")
        axes[1, k].imshow(crop(visibility_map(idb, org)))
        panel_title(axes[1, k], f"open bolls it can see   OB {m['OB']:.2f}")
        axes[1, k].axis("off")
        plt.imsave(os.path.join(ASSETS, f"teaser_{k}_rgb.png"), crop(rgb))
        plt.imsave(os.path.join(ASSETS, f"teaser_{k}_vis.png"),
                   crop(visibility_map(idb, org)))
    fig.subplots_adjust(left=0.055, right=0.995, top=0.93, bottom=0.02)
    fig.text(0.012, 0.71, "what the camera sees", rotation=90,
             va="center", ha="left", fontsize=8.5)
    fig.text(0.012, 0.28, "what it can count", rotation=90,
             va="center", ha="left", fontsize=8.5)
    fig.savefig(os.path.join(FIG, "fig01_teaser.png"))
    plt.close(fig)
    print("-> fig01_teaser.png")

    # defoliation sequence
    fig, axes = plt.subplots(1, 4, figsize=(W_FULL, 2.0),
                             gridspec_kw=dict(wspace=0.04))
    for ax, d in zip(axes, (0.0, 0.3, 0.6, 0.9)):
        p.defoliation = d
        o2 = build_canopy(p, TT)
        t2, i2 = to_triangles(o2)
        cam = pose_grid([0.0], [90.0], [DIST], tgt)[0]
        idb, rgb, cov = render_view(o2, t2, i2, cam, res=384)
        m = openness_metrics(o2, cov)
        ax.imshow(crop(rgb))
        panel_title(ax, f"defoliation {d:.1f}   OB {m['OB']:.2f}")
        ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.02)
    fig.savefig(os.path.join(ASSETS, "defoliation_sequence.png"))
    plt.close(fig)
    print("-> defoliation_sequence.png")

    # organ-ID map
    p.defoliation = 0.0
    cam = pose_grid([30.0], [60.0], [DIST], tgt)[0]
    idb, _, _ = render_view(org, tris, tri, cam, res=512)
    rng = np.random.default_rng(0)
    lut = rng.random((idb.max() + 2, 3)) * 0.75 + 0.2
    id_c = crop(idb)
    id_rgb = lut[np.clip(id_c + 1, 0, idb.max() + 1)]
    id_rgb[id_c < 0] = 1.0
    plt.imsave(os.path.join(ASSETS, "organ_id_map.png"), id_rgb)
    print("-> organ_id_map.png")

    # orbit GIF
    import imageio.v2 as imageio
    frames = []
    for az in range(0, 360, 15):
        cam = pose_grid([float(az)], [60.0], [DIST], tgt)[0]
        idb, rgb, cov = render_view(org, tris, tri, cam, res=256)
        frames.append((crop(rgb) * 255).astype(np.uint8))
    imageio.mimsave(os.path.join(ASSETS, "orbit_nadir.gif"), frames, fps=8, loop=0)
    print("-> orbit_nadir.gif")


if __name__ == "__main__":
    main()
