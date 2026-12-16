# E25_uav_composition

**Local real UAV image inventory audit and three-date composition recalculation (R5-E9)**

## Purpose
- Audit the differences between the 134 PNGs in `Visible&MultiSpecPhotos` (20 visible-light + 108 single-band + 6 Z-MultiSpec) and the dataset CSV;
- Recalculate the white/green shares for 6/30, 7/30, and 9/30 from the original images using a fixed, reproducible RGB protocol, replacing the hand-written `MEASURED` in E05;
- Provide threshold, denominator, and resolution sensitivity.

## Inputs
- `data/heliang\29250797\CSAMD-Database-v1.6\CSAMD-Database-v1.6\Visible&MultiSpecPhotos`
- The environment variable `HELIANG_ROOT` can be used to change the root directory.

## Method (fixed protocol)
- Main analysis: 14 plot-strip visible-light images (5 on 6/30, 5 on 7/30, 4 on 9/30; `Cotton3Dt` visible-light is missing).
- The 6 `CottonZ*Visible.webp` images (author-confirmed 7/30) are used for sensitivity only; the 6 `CottonZ*MultiSpec.webp` images (inferred 9/30) and single-band images are not used for RGB composition.
- Valid pixels: alpha > 127; full resolution, 2048² tiling.
- Primary white rule: V=max(R,G,B) >= 0.55 and S <= 0.10.
- Primary green rule: G > 1.10R, G > 1.10B, G >= 0.20.
- Threshold sensitivity: 3 levels each for white/green; denominator also tested as alpha mask vs axis-aligned bbox; resolution 800/1600/3200/full.

## Outputs
- `out/uav_composition_per_image.csv`
- `out/uav_composition_by_date.csv`
- `out/uav_composition_sensitivity.csv`
- `out/uav_inventory.csv`
- `out/uav_resolution_sensitivity.csv`
- `out/e05_measured.csv` (read by E05)

## Run
```powershell
python experiments\E25_uav_composition\run.py
python experiments\E05_three_date_validation\run.py
python tools\make_r5_tables.py
python tools\make_reports.py
```

## Notes
- The original manual values 0.017/0.027/0.240 have no recorded protocol and cannot be reproduced; see the report for the new values.
- The image license is All rights reserved: output statistics only; do not copy the original images into the manuscript/supplementary materials.
- The white share is extremely sensitive to downsampling (see `uav_resolution_sensitivity.csv`); full resolution must be used.
