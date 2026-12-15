"""E25 - reproducible composition of the real nadir UAV images (R5-E9).

The original three-date image shares (0.017/0.050, 0.027/0.41, 0.240/0.00 in
the old hard-coded table) had no script or protocol in the repository.  This
experiment fixes that: it audits every PNG in Visible&MultiSpecPhotos and
recomputes white / green pixel shares with an explicit, fixed RGB rule and a
sensitivity sweep.

Primary analysis: the 14 plot-strip visible images (the "plot strips" the old
table referred to), at FULL resolution with tiled uint8 processing.  The six
Z-visible block images (2024-07-30, confirmed by the authors) are reported as
a sensitivity set.  Downsampling changes the white fraction substantially
because white bolls become sub-pixel; T37 documents this.

Do not copy the raw images into the manuscript or supplement: the dataset is
"All rights reserved".  Only derived statistics are written here.

    python experiments/E25_uav_composition/run.py
"""
from __future__ import annotations

import os
import re
import time

import numpy as np
import pandas as pd
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
IMG_DIR = os.path.join(DATA, "29250797", "CSAMD-Database-v1.6",
                       "CSAMD-Database-v1.6", "Visible&MultiSpecPhotos")
if not os.path.isdir(IMG_DIR):
    IMG_DIR = os.path.join(DATA, "Visible&MultiSpecPhotos")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

WHITE_RULES = {
    # Low saturation is the lint-specific part: bright pale leaves are rejected
    # while white lint is retained.  Full-resolution thresholds; see T37 for why
    # white shares must not be measured on down-sampled images.
    "primary": dict(v_min=0.55, s_max=0.10),
    "strict": dict(v_min=0.60, s_max=0.08),
    "loose": dict(v_min=0.50, s_max=0.15),
}
GREEN_RULES = {
    "primary": dict(ratio=1.10, g_min=0.20),
    "strict": dict(ratio=1.15, g_min=0.25),
    "loose": dict(ratio=1.05, g_min=0.15),
}

T_DATES = {"1": "2024-06-30", "2": "2024-07-30", "3": "2024-09-30"}
Z_DATES = {"1": "2024-07-30", "2": "2024-09-30"}
Z_VISIBLE_DATE = "2024-07-30"      # confirmed by the authors (2026-12-15)
Z_MULTISPEC_DATE = "2024-09-30"    # inferred from the Readme period mapping
STRIP_RE = re.compile(r"^Cotton([123])(Dt|T1|T2|T3|Tw)\.png$")
ZVIS_RE = re.compile(r"^CottonZ([1-6])Visible\.png$")
ZMULTI_RE = re.compile(r"^CottonZ([1-6])MultiSpec\.png$")
T_BAND_RE = re.compile(r"^Cotton([123])(Dt|T1|T2|T3|Tw)(Green|Nir|Red|Rededge)\.png$")
Z_BAND_RE = re.compile(r"^Cotton([12])Z([1-6])(Green|Nir|Red|Rededge)\.png$")
TILE = 2048


def visible_inventory():
    """Audit disk vs the dataset CSV without hiding naming differences.

    The CSV uses 'RedEdge' while the files use 'Rededge', and it names the
    Z-block visible products Cotton1Z*.png / Cotton2Z*.png while the files on
    disk are CottonZ*Visible.png (2024-07-30) and CottonZ*MultiSpec.png
    (2024-09-30, inferred).  These are recorded as case/renamed matches rather
    than as missing files.
    """
    rows = []
    names = sorted(n for n in os.listdir(IMG_DIR) if n.endswith(".png"))
    csv_path = os.path.join(IMG_DIR, "Visible&MultiSpecPhotos.csv")
    csv_orig = []
    if os.path.exists(csv_path):
        csv_orig = sorted(set(pd.read_csv(csv_path)["image_name"].astype(str)))

    def canon_csv(n):
        if n.endswith("RedEdge.png"):
            return n[: -len("RedEdge.png")] + "Rededge.png", "case"
        m = re.match(r"^Cotton([12])Z([1-6])\.png$", n)
        if m:
            period, idx = m.group(1), m.group(2)
            target = (f"CottonZ{idx}Visible.png" if period == "1"
                      else f"CottonZ{idx}MultiSpec.png")
            return target, "renamed"
        return n, "exact"

    csv_map = {}
    for orig in csv_orig:
        can, match = canon_csv(orig)
        csv_map[can] = (orig, match)

    def csv_info(n):
        if n in csv_map:
            return True, csv_map[n][0], csv_map[n][1]
        return False, "", "new"

    def add(n, kind, group, date, treatment, band, used_p, used_s,
            on_disk=True, note=""):
        in_csv, csv_name, match = csv_info(n)
        rows.append(dict(file=n, csv_name=csv_name, name_match=match,
                         in_csv=in_csv, on_disk=on_disk, kind=kind, group=group,
                         date=date, treatment=treatment, band=band,
                         used_primary=used_p, used_sensitivity=used_s,
                         note=note))

    for n in names:
        m = STRIP_RE.match(n)
        if m:
            add(n, "visible", "strip", T_DATES[m.group(1)], m.group(2), "",
                True, True)
            continue
        m = ZVIS_RE.match(n)
        if m:
            add(n, "visible", "z_block", Z_VISIBLE_DATE, "Z" + m.group(1), "",
                False, True, note="Z-visible date confirmed by authors 2026-12-15")
            continue
        m = ZMULTI_RE.match(n)
        if m:
            add(n, "multispec", "z_block", Z_MULTISPEC_DATE, "Z" + m.group(1), "",
                False, False, note="date inferred as 2024-09-30; not used in RGB composition")
            continue
        m = T_BAND_RE.match(n)
        if m:
            add(n, "band", "strip", T_DATES[m.group(1)], m.group(2), m.group(3),
                False, False)
            continue
        m = Z_BAND_RE.match(n)
        if m:
            add(n, "band", "z_block", Z_DATES[m.group(1)], "Z" + m.group(2), m.group(3),
                False, False)
            continue
        add(n, "other", "", "", "", "", False, False)

    # CSV canonical entries that are still absent from disk.
    for can in sorted(set(csv_map) - set(names)):
        orig, match = csv_map[can]
        rows.append(dict(file=can, csv_name=orig, name_match=match,
                         in_csv=True, on_disk=False, kind="CSV only", group="",
                         date="", treatment="", band="", used_primary=False,
                         used_sensitivity=False, note="listed in CSV but not on disk"))

    # The T-visible set is 5 treatments x 3 dates = 15; Cotton3Dt.png is absent.
    present = set(r["file"] for r in rows if r["on_disk"])
    for d, key in T_DATES.items():
        for tr in ("Dt", "T1", "T2", "T3", "Tw"):
            n = f"Cotton{d}{tr}.png"
            if n not in present:
                add(n, "visible (expected missing)", "strip", key, tr, "",
                    False, False, on_disk=False,
                    note="T-visible set has 15 expected files; this one is missing")
    out = pd.DataFrame(rows)
    for c in ("date", "group", "treatment", "band", "csv_name", "note"):
        if c in out:
            out[c] = out[c].fillna("")
    return out


def analyze_image(name, max_side=None):
    """Return pixel shares for one faintly-transparent orthomosaic.

    Full resolution is used when max_side is None.  The image is read as uint8
    and processed tile by tile so that 100+ MP PNGs do not need float copies of
    the whole array.
    """
    t0 = time.time()
    im = Image.open(os.path.join(IMG_DIR, name)).convert("RGBA")
    if max_side is not None and max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    a = np.asarray(im)
    h, w = a.shape[:2]
    counts = {}
    for wr in WHITE_RULES:
        counts[f"white_{wr}"] = 0
    for gr in GREEN_RULES:
        counts[f"green_{gr}"] = 0
    nvalid = 0
    minx, miny, maxx, maxy = w, h, -1, -1
    for y0 in range(0, h, TILE):
        for x0 in range(0, w, TILE):
            tile = a[y0:y0 + TILE, x0:x0 + TILE]
            valid = tile[..., 3] > 127
            if not valid.any():
                continue
            nvalid += int(valid.sum())
            rows = np.where(valid.any(axis=1))[0]
            cols = np.where(valid.any(axis=0))[0]
            miny = min(miny, y0 + int(rows[0]))
            maxy = max(maxy, y0 + int(rows[-1]))
            minx = min(minx, x0 + int(cols[0]))
            maxx = max(maxx, x0 + int(cols[-1]))
            rgb = tile[..., :3].astype(np.float32) / 255.0
            r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
            mx = rgb.max(-1)
            mn = rgb.min(-1)
            sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
            for wr, rule in WHITE_RULES.items():
                m = valid & (mx >= rule["v_min"]) & (sat <= rule["s_max"])
                counts[f"white_{wr}"] += int(m.sum())
            for gr, rule in GREEN_RULES.items():
                m = valid & (g > rule["ratio"] * r) & (g > rule["ratio"] * b) \
                    & (g >= rule["g_min"])
                counts[f"green_{gr}"] += int(m.sum())
    bbox_px = (maxx - minx + 1) * (maxy - miny + 1) if nvalid else 0
    res = dict(width_px=w, height_px=h, valid_px=nvalid, bbox_px=bbox_px)
    for k, v in counts.items():
        res[k] = v / nvalid if nvalid else np.nan
    res["white_bbox"] = counts["white_primary"] / bbox_px if bbox_px else np.nan
    res["green_bbox"] = counts["green_primary"] / bbox_px if bbox_px else np.nan
    res["wg_primary"] = (res["white_primary"] /
                         max(res["white_primary"] + res["green_primary"], 1e-12))
    res["wg_bbox"] = (res["white_bbox"] /
                      max(res["white_bbox"] + res["green_bbox"], 1e-12))
    res["seconds"] = round(time.time() - t0, 1)
    return res


def main():
    inv = visible_inventory()
    inv.to_csv(os.path.join(OUT, "uav_inventory.csv"), index=False)

    vis = inv[(inv["kind"] == "visible") & inv["on_disk"]].copy()
    per = []
    full_primary = {}
    for _, row in vis.sort_values(["date", "file"]).iterrows():
        n = row["file"]
        r = analyze_image(n)
        rec = dict(file=n, group=row["group"], date=row["date"],
                   treatment=row["treatment"])
        rec.update(r)
        per.append(rec)
        full_primary[n] = (r["white_primary"], r["green_primary"], r["wg_primary"])
        print(f"  {n:24s} {r['width_px']}x{r['height_px']} "
              f"white={r['white_primary']:.4f} green={r['green_primary']:.4f} "
              f"({r['seconds']:.1f}s)")
    per = pd.DataFrame(per)
    per.to_csv(os.path.join(OUT, "uav_composition_per_image.csv"), index=False)

    by = []
    for group in ("strip", "all_visible", "z_block"):
        if group == "strip":
            sub = per[per["group"] == "strip"]
        elif group == "z_block":
            sub = per[per["group"] == "z_block"]
        else:
            sub = per
        for date, g in sub.groupby("date"):
            by.append(dict(
                group=group, date=date, n_images=len(g),
                white_mean=g["white_primary"].mean(),
                white_sd=g["white_primary"].std(ddof=1) if len(g) > 1 else np.nan,
                green_mean=g["green_primary"].mean(),
                green_sd=g["green_primary"].std(ddof=1) if len(g) > 1 else np.nan,
                wg_mean=g["wg_primary"].mean(),
                wg_sd=g["wg_primary"].std(ddof=1) if len(g) > 1 else np.nan,
                white_min=g["white_primary"].min(),
                white_max=g["white_primary"].max(),
                green_min=g["green_primary"].min(),
                green_max=g["green_primary"].max(),
            ))
    by = pd.DataFrame(by)
    by.to_csv(os.path.join(OUT, "uav_composition_by_date.csv"), index=False)

    # Input for E05: primary plot-strip means only.
    e05 = by[by["group"] == "strip"][["date", "white_mean", "green_mean",
                                       "n_images"]].copy()
    e05 = e05.rename(columns={"white_mean": "white", "green_mean": "green"})
    e05["white_thresholds"] = "V>=0.55,S<=0.10"
    e05["green_thresholds"] = "G>1.10R,G>1.10B,G>=0.20"
    e05["denominator"] = "opaque (alpha>127) plot pixels; full resolution"
    e05.to_csv(os.path.join(OUT, "e05_measured.csv"), index=False)

    # Threshold sensitivity (all white x green rules, both denominators).
    sens = []
    for group in ("strip", "all_visible"):
        sub = per if group == "all_visible" else per[per["group"] == "strip"]
        for date, g in sub.groupby("date"):
            for wr in WHITE_RULES:
                for gr in GREEN_RULES:
                    wv = g[f"white_{wr}"]
                    gv = g[f"green_{gr}"]
                    wgv = wv / np.maximum(wv + gv, 1e-12)
                    sens.append(dict(group=group, date=date, n_images=len(g),
                                     white_rule=wr, green_rule=gr,
                                     denominator="alpha_mask",
                                     white_mean=wv.mean(), green_mean=gv.mean(),
                                     wg_mean=wgv.mean()))
            for wr, gr in (("primary", "primary"),):
                wb = g["white_bbox"]
                gb = g["green_bbox"]
                wgb = wb / np.maximum(wb + gb, 1e-12)
                sens.append(dict(group=group, date=date, n_images=len(g),
                                 white_rule=wr, green_rule=gr, denominator="bbox",
                                 white_mean=wb.mean(), green_mean=gb.mean(),
                                 wg_mean=wgb.mean()))
    pd.DataFrame(sens).to_csv(os.path.join(OUT, "uav_composition_sensitivity.csv"),
                              index=False)

    # Resolution sensitivity: full resolution plus three downsampled scales.
    res_rows = []
    for n in ("Cotton1T1.png", "Cotton2T1.png", "Cotton3T1.png", "CottonZ1Visible.png"):
        wf, gf, wgf = full_primary[n]
        res_rows.append(dict(file=n, max_side="full", width_px=None, height_px=None,
                             white_primary=wf, green_primary=gf, wg_primary=wgf))
        for max_side in (800, 1600, 3200):
            r = analyze_image(n, max_side=max_side)
            res_rows.append(dict(file=n, max_side=str(max_side),
                                 width_px=r["width_px"], height_px=r["height_px"],
                                 white_primary=r["white_primary"],
                                 green_primary=r["green_primary"],
                                 wg_primary=r["wg_primary"]))
    pd.DataFrame(res_rows).to_csv(os.path.join(OUT, "uav_resolution_sensitivity.csv"),
                                  index=False)

    print("\nprimary (strip) composition (full resolution):")
    print(by[by.group == "strip"][["date", "n_images", "white_mean",
                                   "green_mean", "wg_mean"]].round(4)
          .to_string(index=False))
    print("->", OUT)


if __name__ == "__main__":
    main()
