r"""Observable side of the paper: white-fraction estimation from field images.

The field can only give us V (what is visible).  This script measures exactly
that on UAV / phone imagery:

    white_frac = white (open-boll) pixels / crop pixels

Caveats baked into the options:
  * white plastic mulch is the main confounder in Xinjiang  -> --crop-only and
    --bottom-crop/--top-crop let you exclude soil/mulch regions;
  * shadows darken bolls -> the brightness threshold is tunable;
  * run with --debug to dump the masks and check them by eye before trusting any
    number.

    python scripts/uav_visible.py --images D:\data\uav\2026-09-20 --out out/uav
"""

from __future__ import annotations

import argparse
import csv
import glob
import os

import cv2
import numpy as np


def masks(img_bgr, white_v=140, white_s=60, min_area=12, max_area=4000,
          fill_min=0.45):
    """Return (crop_mask, white_mask) as boolean arrays."""
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1].astype(np.int16), hsv[..., 2].astype(np.int16)
    b, g, r = (img_bgr[..., i].astype(np.int16) for i in range(3))

    green = (g > r + 8) & (g > b + 8) & (v > 25)
    white = (v >= white_v) & (s <= white_s)

    # 1) drop white regions connected to the border (sky, bright soil, film)
    w8 = white.astype(np.uint8)
    n, lab = cv2.connectedComponents(w8, connectivity=8)
    if n > 1:
        border = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
        border.discard(0)
        if border:
            white &= ~np.isin(lab, list(border))

    # 2) a boll is white *inside or adjacent to* the canopy, not on its own
    near_canopy = cv2.dilate(green.astype(np.uint8),
                             np.ones((15, 15), np.uint8)).astype(bool)
    white &= near_canopy
    white = cv2.morphologyEx(white.astype(np.uint8), cv2.MORPH_OPEN,
                             np.ones((3, 3), np.uint8)).astype(bool)

    # 3) keep only blob-like white objects (a boll is compact, a specular streak is not)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(white.astype(np.uint8), 8)
    keep = np.zeros(n, bool)
    for k in range(1, n):
        x, y, w_, h_, area = stats[k]
        if area < min_area or area > max_area:
            continue
        fill = area / float(max(1, w_ * h_))
        aspect = max(w_, h_) / float(max(1, min(w_, h_)))
        if fill >= fill_min and aspect <= 3.0:
            keep[k] = True
    white = keep[lab]
    crop = green | white
    return crop, white


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True, help="folder or glob")
    ap.add_argument("--out", default="out/uav")
    ap.add_argument("--white-v", type=int, default=140)
    ap.add_argument("--white-s", type=int, default=60)
    ap.add_argument("--top-crop", type=float, default=0.0,
                    help="ignore the top fraction of the image (sky)")
    ap.add_argument("--bottom-crop", type=float, default=0.0,
                    help="ignore the bottom fraction (soil / mulch)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--debug", type=int, default=3,
                    help="dump overlay images for the first N files")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    files = sorted(glob.glob(os.path.join(args.images, "*.jpg")) +
                   glob.glob(os.path.join(args.images, "*.JPG")) +
                   glob.glob(os.path.join(args.images, "*.png")))
    if args.limit:
        files = files[:args.limit]
    if not files:
        raise SystemExit(f"no images found in {args.images}")

    rows = []
    for i, path in enumerate(files):
        img = cv2.imread(path)
        if img is None:
            continue
        hgt = img.shape[0]
        y0 = int(args.top_crop * hgt)
        y1 = int((1.0 - args.bottom_crop) * hgt)
        roi = img[y0:y1]

        crop, white = masks(roi, args.white_v, args.white_s)
        n_crop = int(crop.sum())
        n_white = int((white & crop).sum())
        rows.append(dict(file=os.path.basename(path), px=int(roi.size // 3),
                         crop_px=n_crop, white_px=n_white,
                         white_frac=round(n_white / n_crop, 4) if n_crop else 0.0))

        if i < args.debug:
            vis = roi.copy()
            vis[crop] = (vis[crop] * 0.55).astype(np.uint8)
            vis[white & crop] = (0, 0, 255)
            cv2.imwrite(os.path.join(args.out, f"debug_{i:03d}.png"), vis)

    path = os.path.join(args.out, "uav_visible.csv")
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    vals = np.array([r["white_frac"] for r in rows])
    print(f"{len(rows)} images | white_frac mean={vals.mean():.3f} "
          f"sd={vals.std():.3f} min={vals.min():.3f} max={vals.max():.3f}")
    print(f"-> {os.path.abspath(path)}")
    print("check the debug overlays before trusting these numbers "
          "(red = detected open boll)")


if __name__ == "__main__":
    main()
