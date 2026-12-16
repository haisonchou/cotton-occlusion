# E25 — Real-image composition

## Purpose
Audit the inventory of the local 20 visible-light + 108 single-band + 6 Z-MultiSpec images; recompute the white/green fractions for the three dates from the original images using a fixed RGB protocol, replacing the hand-written `MEASURED` in E05, and provide threshold, denominator, and resolution sensitivity.

## Setup
DJI Mavic 3M, 20 m nadir orthophoto, 2024-06-30/07-30/09-30. Main analysis = 14 plot-strip visible-light images (6/30 5 images, 7/30 5 images, 9/30 4 images; `Cotton3Dt` visible-light missing), full-resolution tiling, alpha>127 as valid pixels; white = V>=0.55 and S<=0.10, green = G>1.10R and G>1.10B and G>=0.20. The 6 Z visible-light images (7/30) are used for sensitivity only; the 6 Z-MultiSpec and 108 single-band images are not used for RGB composition.

## Results
By date and image group:

| group | date | n_images | white_mean | green_mean | wg_mean |
|---|---|---|---|---|---|
| strip | 2024-06-30 | 5 | 0.005 | 0.880 | 0.006 |
| strip | 2024-07-30 | 5 | 0.022 | 0.327 | 0.073 |
| strip | 2024-09-30 | 4 | 0.218 | 0.005 | 0.976 |
| all_visible | 2024-06-30 | 5 | 0.005 | 0.880 | 0.006 |
| all_visible | 2024-07-30 | 11 | 0.014 | 0.612 | 0.038 |
| all_visible | 2024-09-30 | 4 | 0.218 | 0.005 | 0.976 |
| z_block | 2024-07-30 | 6 | 0.008 | 0.850 | 0.009 |

Threshold sensitivity (plot strips, alpha-mask denominator; ranges from 3x3 white/green rules):

| date | white_min | white_max | green_min | green_max | wg_min | wg_max |
|---|---|---|---|---|---|---|
| 2024-06-30 | 0.002 | 0.015 | 0.819 | 0.923 | 0.003 | 0.020 |
| 2024-07-30 | 0.012 | 0.059 | 0.182 | 0.523 | 0.025 | 0.270 |
| 2024-09-30 | 0.184 | 0.277 | 0.002 | 0.013 | 0.935 | 0.991 |

Comparison of the main protocol under two denominators:

| date | denominator | white_mean | green_mean | wg_mean |
|---|---|---|---|---|
| 2024-06-30 | bbox | 0.002 | 0.305 | 0.006 |
| 2024-07-30 | bbox | 0.007 | 0.117 | 0.073 |
| 2024-09-30 | bbox | 0.078 | 0.002 | 0.976 |

File audit:

| kind | n_files |
|---|---|
| band | 108 |
| visible | 20 |
| multispec | 6 |
| visible (expected missing) | 1 |

| name_match | n_files |
|---|---|
| exact | 76 |
| new | 25 |
| case | 22 |
| renamed | 12 |

Files present on disk but not listed in the CSV: 24; expected visible-light missing: Cotton3Dt.webp

Resolution sensitivity:

| file | max_side | width_px | height_px | white_primary | green_primary | wg_primary |
|---|---|---|---|---|---|---|
| Cotton1T1.webp | full | nan | nan | 0.001 | 0.874 | 0.001 |
| Cotton1T1.webp | 800 | 428.000 | 800.000 | 0.000 | 0.930 | 0.000 |
| Cotton1T1.webp | 1600 | 856.000 | 1600.000 | 0.000 | 0.910 | 0.000 |
| Cotton1T1.webp | 3200 | 1712.000 | 3200.000 | 0.000 | 0.896 | 0.000 |
| Cotton2T1.webp | full | nan | nan | 0.004 | 0.414 | 0.009 |
| Cotton2T1.webp | 800 | 444.000 | 800.000 | 0.000 | 0.574 | 0.000 |
| Cotton2T1.webp | 1600 | 888.000 | 1600.000 | 0.000 | 0.504 | 0.000 |
| Cotton2T1.webp | 3200 | 1776.000 | 3200.000 | 0.000 | 0.445 | 0.001 |
| Cotton3T1.webp | full | nan | nan | 0.231 | 0.001 | 0.996 |
| Cotton3T1.webp | 800 | 450.000 | 800.000 | 0.089 | 0.000 | 0.998 |
| Cotton3T1.webp | 1600 | 901.000 | 1600.000 | 0.193 | 0.001 | 0.997 |
| Cotton3T1.webp | 3200 | 1802.000 | 3200.000 | 0.228 | 0.001 | 0.997 |
| CottonZ1Visible.webp | full | nan | nan | 0.014 | 0.853 | 0.016 |
| CottonZ1Visible.webp | 800 | 404.000 | 800.000 | 0.014 | 0.888 | 0.015 |
| CottonZ1Visible.webp | 1600 | 809.000 | 1600.000 | 0.014 | 0.866 | 0.016 |
| CottonZ1Visible.webp | 3200 | 1618.000 | 3200.000 | 0.014 | 0.855 | 0.016 |

## Conclusion
The white fractions for the three dates (plot strips) are 06-30 0.005, 07-30 0.022, 09-30 0.218; the green fractions are 06-30 0.880, 07-30 0.327, 09-30 0.005. The old hard-coded 0.017/0.027/0.240 (white) and 0.50/0.41/0.00 (green) have no reproducible source and are replaced by the new values; the differences are large, and the main text/Table 2 must be rewritten accordingly. The white fraction is extremely sensitive to downsampling (T37), so full resolution must be used; threshold sensitivity is likewise large, so image fractions can only serve as an order-of-magnitude composition check, not as precise validation.

## Limitations
The original segmentation protocol was not recorded, so the old values cannot be reproduced; the current protocol is a fixed RGB heuristic, not a multispectral/NDVI method; of the 20 visible-light images, the 6 Z-block images and 108 single-band images did not enter the main analysis; there is no oblique view, so viewing-angle bias cannot be validated; the image license is All rights reserved, so only statistics are output and the original images are not copied.

## Reproduction and artifacts
Run `python experiments\E25_uav_composition\run.py`, then `python tools\make_r5_tables.py`; tables `T33_uav_composition_per_image.csv`, `T34_uav_composition_by_date.csv`, `T35_uav_composition_sensitivity.csv`, `T36_uav_inventory.csv`, `T37_uav_resolution_sensitivity.csv`. E05 reads `experiments/E25_uav_composition/out/e05_measured.csv`.
