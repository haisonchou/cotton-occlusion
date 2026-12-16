# E26 — 20 m orthophoto check

## Purpose
Use the real 20 m orthographic image shares recomputed in E25 to check the nadir-level and composition of the close/far models on three dates; explicitly state that this cannot replace oblique-view validation.

## Setup
Same date/accumulated temperature/defoliation settings as E05 (6/30 full, 7/30 full, 9/30 defoliation 95%), seed 0, 384²; image shares come from the 14 plot-strip full-resolution protocol of E25.

## Results
| date | camera | tt | model_white | model_green | model_wg | image_white | image_green | image_wg | white_ratio | green_ratio | wg_ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2024-06-30 | close | 1055.700 | 0.002 | 0.200 | 0.011 | 0.005 | 0.880 | 0.006 | 0.472 | 0.227 | 2.069 |
| 2024-06-30 | far | 1055.700 | 0.000 | 0.134 | 0.002 | 0.005 | 0.880 | 0.006 | 0.047 | 0.152 | 0.311 |
| 2024-07-30 | close | 1641.900 | 0.043 | 0.162 | 0.209 | 0.022 | 0.327 | 0.062 | 1.970 | 0.495 | 3.358 |
| 2024-07-30 | far | 1641.900 | 0.026 | 0.109 | 0.192 | 0.022 | 0.327 | 0.062 | 1.192 | 0.334 | 3.077 |
| 2024-09-30 | close | 2456.500 | 0.129 | 0.033 | 0.799 | 0.218 | 0.005 | 0.977 | 0.593 | 6.214 | 0.818 |
| 2024-09-30 | far | 2456.500 | 0.087 | 0.022 | 0.800 | 0.218 | 0.005 | 0.977 | 0.398 | 4.128 | 0.820 |

## Conclusion
7/30 white frame share: model/image close=1.97, far=1.19; green close=0.49, far=0.33; W/(W+G) ratio close=3.36, far=3.08. The far camera brings the absolute white level closer to the real 20 m image, but does not eliminate the roughly 3× composition gap; the latter is mainly due to low model coverage/leaf area (E24), not the camera model.

## Limitations
The orthographic image is a multi-frame rectified mosaic, not a single-frame perspective camera; among the three dates, only 7/30 is an independent white point; the image segmentation protocol and thresholds are sensitive (E25); there is no oblique view, so view-angle bias cannot be validated.

## Reproduction and artifacts
Run `python experiments\E26_camera_20m_check\run.py`; table `T41_camera_20m_check.csv`; depends on E25.
