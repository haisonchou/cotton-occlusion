"""Generate public README/showcase figures from released CSV tables.

These are not the manuscript figures; they make the extra evidence easy to
browse on GitHub. Run from the repository root:

    python tools/make_public_figures.py
"""
from __future__ import annotations

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "results", "tables")
OUT = os.path.join(ROOT, "figures", "extra")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Serif",
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 160,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    print("wrote", name)


def camera_curves():
    d = pd.read_csv(os.path.join(T, "T23_camera_height_curve.csv"))
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for cam, color in (("close", "#1f77b4"), ("far", "#d62728")):
        g = d[(d.camera == cam) & (d.az == 0)].sort_values("el")
        ax.plot(g.el, g["mean"], marker="o", color=color, label=cam)
        ax.fill_between(g.el, g.lo, g.hi, color=color, alpha=0.15)
    ax.axhline(1.0, color="k", lw=0.8, ls="--")
    ax.set_xlabel("elevation (degrees)")
    ax.set_ylabel("OB (mean, 95% CI)")
    ax.set_title("Camera model shifts OB and the best elevation")
    ax.legend(title="camera", frameon=False)
    save(fig, "E19_camera_curves.webp")


def calibration_transfer():
    d = pd.read_csv(os.path.join(T, "T25_calibration_transfer.csv"))
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for cam, color in (("close", "#1f77b4"), ("far", "#d62728")):
        g = d[(d.data_camera == cam) & (d.calib_camera == cam) &
              (d.scope == "own") & (d.anchor == "nadir") & (d.az == 0)].sort_values("el")
        ax.errorbar(g.el, g.err_mean_pp, yerr=[g.err_mean_pp - g.err_lo_pp,
                    g.err_hi_pp - g.err_mean_pp], marker="o", color=color,
                    capsize=2, label=cam)
    ax.axhline(0, color="k", lw=0.8, ls="--")
    ax.set_xlabel("test elevation (degrees)")
    ax.set_ylabel("mean error vs T_count (pp)")
    ax.set_title("A nadir calibration does not transfer")
    ax.legend(title="camera", frameon=False)
    save(fig, "E20_calibration_transfer.webp")


def leaf_angle():
    d = pd.read_csv(os.path.join(T, "T27_leaf_angle_empirical.csv"))
    views = [("close", 90), ("close", 45), ("far", 90), ("far", 45), ("far", 30)]
    labels = ["close 90", "close 45", "20m 90", "20m 45", "20m 30"]
    x = np.arange(len(views))
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    for variant, off, color in (("empirical", -0.14, "#2ca02c"),
                                ("scalar", 0.14, "#9467bd")):
        vals = []
        for cam, el in views:
            r = d[(d.variant == variant) & (d.camera == cam) & (d.el == el)].iloc[0]
            vals.append((r.p05, r.p50, r.p95))
        vals = np.array(vals)
        ax.errorbar(x + off, vals[:, 1],
                    yerr=[vals[:, 1] - vals[:, 0], vals[:, 2] - vals[:, 1]],
                    fmt="o", color=color, capsize=3, label=variant)
    ax.axhline(1.0, color="k", lw=0.8, ls="--")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=25, ha="right")
    ax.set_ylabel("OB (5-50-95%)")
    ax.set_title("Per-leaf empirical angles vs scalar +/-15 deg")
    ax.legend(frameon=False)
    save(fig, "E21_leaf_angle.webp")


def real_composition():
    d = pd.read_csv(os.path.join(T, "T34_uav_composition_by_date.csv"))
    d = d[d.group == "strip"].copy()
    dates = ["2024-06-30", "2024-07-30", "2024-09-30"]
    lab = ["30 Jun", "30 Jul", "30 Sep"]
    x = np.arange(3)
    w = [d.loc[d.date == z, "white_mean"].iloc[0] for z in dates]
    g = [d.loc[d.date == z, "green_mean"].iloc[0] for z in dates]
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    ax.bar(x - 0.18, w, 0.36, label="white", color="#e6ab02")
    ax.bar(x + 0.18, g, 0.36, label="green", color="#33a02c")
    ax.set_xticks(x)
    ax.set_xticklabels(lab)
    ax.set_ylabel("share of visible canopy pixels")
    ax.set_title("Real UAV images: white and green composition")
    ax.legend(frameon=False)
    save(fig, "E25_real_composition.webp")


def leaf_area():
    d = pd.read_csv(os.path.join(T, "T31_leaf_area_match.csv"))
    d = d[(d.date == "2024-07-30") & (d.el == 90)].sort_values("leaf_scale")
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for cam, color in (("close", "#1f77b4"), ("far", "#d62728")):
        g = d[d.camera == cam]
        ax.plot(g.leaf_scale, g.model_green, marker="o", color=color, label=f"{cam} model green")
        ax.plot(g.leaf_scale, g.model_white, marker="s", ls="--", color=color, alpha=0.8,
                label=f"{cam} model white")
    ax.axhline(d.image_green.iloc[0], color="g", lw=0.8, ls=":", label="image green")
    ax.axhline(d.image_white.iloc[0], color="orange", lw=0.8, ls=":", label="image white")
    ax.set_xlabel("leaf-length scale")
    ax.set_ylabel("share of frame")
    ax.set_title("Leaf-length matching overshoots white share")
    ax.legend(frameon=False, fontsize=7, ncol=2)
    save(fig, "E24_leaf_area.webp")


def oracle():
    d = pd.read_csv(os.path.join(T, "T29_oracle_decomposition_summary.csv"))
    stages = ["20pct", "50pct", "80pct"]
    x = np.arange(3)
    fig, ax = plt.subplots(figsize=(5.2, 3.2))
    for el, off, color in ((90.0, -0.18, "#1f77b4"), (45.0, 0.18, "#ff7f0e")):
        v = [d[(d.stage == s) & (d.el == el) & (d.az == 0)].bias_pp.iloc[0] for s in stages]
        ax.bar(x + off, v, 0.36, color=color, label=f"{int(el)} deg")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(["20% open", "50% open", "80% open"])
    ax.set_ylabel("oracle bias (pp)")
    ax.set_title("Oracle count is not uniformly unbiased")
    ax.legend(frameon=False)
    save(fig, "E22_oracle.webp")


def main():
    camera_curves()
    calibration_transfer()
    leaf_angle()
    real_composition()
    leaf_area()
    oracle()


if __name__ == "__main__":
    main()
