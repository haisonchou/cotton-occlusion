"""Figure 1 (R6): visual scene-boundary summary and convergence curves.

Top row: the 2x14 and 2x80 far-camera views at 15 degrees and their visible
open-boll maps.  Bottom row: the locked 2x2 target and full-frame OB curves.

Run:  python experiments/E27_scene_convergence/make_figure.py
"""
from __future__ import annotations

import importlib.util
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))
from cotton.plotstyle import use_paper_style, W_FULL  # noqa: E402

use_paper_style()

OUT = os.path.join(HERE, "out")
FIG = os.path.join(ROOT, "results", "figures")
ASSETS = os.path.join(ROOT, "results", "assets")
os.makedirs(FIG, exist_ok=True)
os.makedirs(ASSETS, exist_ok=True)

spec = importlib.util.spec_from_file_location("e27run", os.path.join(HERE, "run.py"))
e27 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e27)

PALETTE = {"stem": (0.40, 0.28, 0.15), "branch": (0.46, 0.33, 0.19),
           "leaf": (0.10, 0.42, 0.14)}
SOIL = (0.80, 0.75, 0.65)
COLORS = {15.0: "#b2182b", 30.0: "#ef8a62"}


def colour_of(o):
    if o.kind == "boll":
        return (1.0, 0.48, 0.05) if o.stage >= 3 else (0.56, 0.72, 0.30)
    return PALETTE.get(o.kind, (0.45, 0.45, 0.45))


def depth_shading(rgb, zbuf, strength=0.40, light=(-0.35, -0.45, 0.82)):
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


def scene_view(n_per_row, seed=0, res=1100):
    """Far-camera RGB view and visible-open-boll map for a 2 x n plot."""
    f = e27._field()
    p = e27.field_params(f, topping=15)
    p.defoliation = 0.0
    p.seed = seed
    p.n_rows = 2
    p.n_per_row = n_per_row
    organs = e27.build_locked(p, e27.TT, 2, n_per_row, seed)
    tris, tri = e27.to_triangles(organs)
    zmax_t = max(o.verts[:, 2].max() for o in organs
                 if o.plant in e27.TARGET_IDS)
    tgt = np.array([0.0, 0.0, 0.55 * zmax_t])
    cam = e27.pose_grid([0.0], [15.0], [20.0], tgt,
                        fov_y_deg=e27.FOV_FAR)[0]
    idb, zbuf, cov = e27.render_id(tris, tri, cam, res, res)
    rgb = np.ones((res, res, 3)) * np.array(SOIL)
    vis = np.ones((res, res, 3)) * np.array(SOIL)
    for i, o in enumerate(organs[: idb.max() + 1]):
        m = idb == i
        if not m.any():
            continue
        rgb[m] = colour_of(o)
        if o.kind == "boll" and o.stage >= 3:
            vis[m] = (1.0, 0.48, 0.05)
        else:
            vis[m] = (0.69, 0.69, 0.67)
    rgb = depth_shading(rgb, zbuf)
    return rgb, vis


def _line(ax, s, camera, el, metric, ls):
    d = s[(s.camera == camera) & (s.el == el)].sort_values("n_per_row")
    col = COLORS[el]
    ax.plot(d.n_per_row, d[f"{metric}_OB_mean"], marker="o", ms=3.5,
            lw=1.55, color=col, ls=ls, mfc=col, mec="white", mew=0.45,
            zorder=3)


def _axis(ax, ylim, yticks, title):
    ax.axhline(1.0, ls=(0, (4, 2)), c="0.25", lw=0.65, zorder=1)
    ax.set_yscale("log")
    ax.set_ylim(*ylim)
    ax.set_yticks(yticks)
    ax.set_yticklabels([f"{v:g}" for v in yticks])
    ax.set_xscale("log")
    ax.set_xticks([8, 14, 20, 28, 40, 56, 80])
    ax.set_xticklabels(["8", "14", "20", "28", "40", "56", "80"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_xlim(7.3, 90)
    ax.set_xlabel("plants per row (two rows)", labelpad=1.0)
    ax.set_title(title, loc="left", fontsize=8.2, pad=3)
    ax.grid(alpha=0.18, lw=0.35)


def main():
    s = pd.read_csv(os.path.join(OUT, "convergence_summary.csv"))
    s = s[s.n_rows == 2]
    t14 = s[(s.camera == "far") & (s.el == 15.0) & (s.n_per_row == 14)]
    t80 = s[(s.camera == "far") & (s.el == 15.0) & (s.n_per_row == 80)]
    ob14 = t14.full_OB_mean.iloc[0] if len(t14) else float("nan")
    ob80 = t80.full_OB_mean.iloc[0] if len(t80) else float("nan")

    fig = plt.figure(figsize=(W_FULL, 4.0))
    outer = fig.add_gridspec(2, 1, height_ratios=[1.12, 1.0],
                             hspace=0.34, left=0.055, right=0.985,
                             top=0.945, bottom=0.225)
    top = outer[0].subgridspec(1, 4, wspace=0.06)
    bot = outer[1].subgridspec(1, 3, wspace=0.34)

    panels = ((14, "rgb", "a"), (14, "vis", "b"),
              (80, "rgb", "c"), (80, "vis", "d"))
    for j, (npr, kind, letter) in enumerate(panels):
        rgb, vis = scene_view(npr)
        img = rgb if kind == "rgb" else vis
        ax = fig.add_subplot(top[0, j])
        ax.imshow(img, aspect="auto")
        ax.axis("off")
        ax.set_title(f"({'abcd'[j]}) 2×{npr}"
                     + (" view" if kind == "rgb" else " visible bolls"),
                     fontsize=7.4, pad=2.5)
        if kind == "vis":
            ax.text(0.975, 0.965,
                    f"OB {ob14 if npr == 14 else ob80:.3f}",
                    transform=ax.transAxes, va="top", ha="right",
                    fontsize=6.9, color="#b2182b",
                    bbox=dict(facecolor="white", alpha=0.82,
                              edgecolor="none", pad=1.0))
        else:
            plt.imsave(os.path.join(ASSETS, f"e27_view_n{npr}.png"), rgb)
            plt.imsave(os.path.join(ASSETS, f"e27_vis_n{npr}.png"), vis)

    ax = fig.add_subplot(bot[0, 0])
    _line(ax, s, "close", 30.0, "target", "-")
    _line(ax, s, "far", 15.0, "target", "--")
    _line(ax, s, "far", 30.0, "target", "--")
    _axis(ax, (0.08, 1.35), [0.1, 0.2, 0.5, 1.0],
          "(e) locked 2×2 target")
    ax.set_ylabel("OB (log scale)")

    ax = fig.add_subplot(bot[0, 1])
    _line(ax, s, "close", 15.0, "full", "-")
    _line(ax, s, "close", 30.0, "full", "-")
    _axis(ax, (0.08, 2.2), [0.1, 0.2, 0.5, 1.0, 2.0],
          "(f) full frame, close")

    ax = fig.add_subplot(bot[0, 2])
    _line(ax, s, "far", 15.0, "full", "--")
    _line(ax, s, "far", 30.0, "full", "--")
    _axis(ax, (0.08, 2.2), [0.1, 0.2, 0.5, 1.0, 2.0],
          "(g) full frame, 20 m")

    handles = [
        Line2D([0], [0], color="0.25", lw=1.4, ls="-", label="close camera"),
        Line2D([0], [0], color="0.25", lw=1.4, ls="--", label="20 m camera"),
        Line2D([0], [0], color=COLORS[15.0], lw=1.4, marker="o",
               ms=3.5, label="15°"),
        Line2D([0], [0], color=COLORS[30.0], lw=1.4, marker="o",
               ms=3.5, label="30°"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4,
               bbox_to_anchor=(0.5, 0.035), frameon=False,
               columnspacing=1.2, handlelength=1.8)
    fig.savefig(os.path.join(FIG, "fig10_scene_convergence.png"))
    plt.close(fig)
    print("->", os.path.join(FIG, "fig10_scene_convergence.png"))


if __name__ == "__main__":
    main()
