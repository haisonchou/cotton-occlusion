# E19 — Camera-model curves

## Purpose
Compare OB of the 1.6 m/45° close camera and the 20 m/3.8° far camera across all elevation angles/orientations; answer W1/Q1: whether 45° along-row is still closest to 1, and whether the optimal elevation angle changes with the camera model.

## Setup
Reference canopy (topping 15, defoliation 0, TT 1150), 384²; 10 seeds × 4 orientations × 6 elevation angles × two cameras; additionally 100-sample joint perturbation and 20/50/60/80% stages.

## Results
Along-row (az=0) OB means at each elevation angle:

| el | close | far |
|---|---|---|
| 15.000 | 1.544 | 1.219 |
| 30.000 | 1.342 | 1.099 |
| 45.000 | 0.958 | 0.824 |
| 60.000 | 0.603 | 0.505 |
| 75.000 | 0.357 | 0.184 |
| 90.000 | 0.328 | 0.067 |

Orientations at 60°:

| az | close | far |
|---|---|---|
| 0.000 | 0.603 | 0.505 |
| 45.000 | 0.719 | 0.779 |
| 90.000 | 0.768 | 1.012 |
| 135.000 | 0.706 | 0.732 |

Joint perturbation quantiles (T24):

| camera | az | el | p05 | p25 | p50 | p75 | p95 | n |
|---|---|---|---|---|---|---|---|---|
| close | 0.000 | 15.000 | 1.406 | 1.461 | 1.501 | 1.531 | 1.597 | 100 |
| close | 0.000 | 30.000 | 1.128 | 1.208 | 1.312 | 1.374 | 1.453 | 100 |
| close | 0.000 | 45.000 | 0.630 | 0.791 | 0.936 | 1.107 | 1.268 | 100 |
| close | 0.000 | 60.000 | 0.245 | 0.427 | 0.622 | 0.893 | 1.126 | 100 |
| close | 0.000 | 90.000 | 0.093 | 0.262 | 0.477 | 0.834 | 1.064 | 100 |
| close | 90.000 | 45.000 | 0.881 | 1.066 | 1.217 | 1.357 | 1.483 | 100 |
| far | 0.000 | 15.000 | 1.178 | 1.232 | 1.275 | 1.305 | 1.363 | 100 |
| far | 0.000 | 30.000 | 0.915 | 1.042 | 1.110 | 1.189 | 1.298 | 100 |
| far | 0.000 | 45.000 | 0.615 | 0.720 | 0.843 | 1.007 | 1.237 | 100 |
| far | 0.000 | 60.000 | 0.266 | 0.413 | 0.550 | 0.805 | 1.134 | 100 |
| far | 0.000 | 90.000 | 0.004 | 0.033 | 0.171 | 0.709 | 1.122 | 100 |
| far | 90.000 | 45.000 | 0.979 | 1.176 | 1.340 | 1.442 | 1.607 | 100 |

Boll-opening stages (T38):

| stage | camera | az | el | n | OB_mean | OB_sd | V_mean | T_mean | T_count_mean |
|---|---|---|---|---|---|---|---|---|---|
| 20pct | close | 0.000 | 45.000 | 10 | 0.783 | 0.081 | 0.045 | 0.057 | 0.200 |
| 20pct | close | 0.000 | 90.000 | 10 | 0.211 | 0.045 | 0.012 | 0.057 | 0.200 |
| 20pct | close | 90.000 | 45.000 | 10 | 1.012 | 0.032 | 0.058 | 0.057 | 0.200 |
| 20pct | far | 0.000 | 45.000 | 10 | 0.644 | 0.056 | 0.037 | 0.057 | 0.200 |
| 20pct | far | 0.000 | 90.000 | 10 | 0.004 | 0.008 | 0.000 | 0.057 | 0.200 |
| 20pct | far | 90.000 | 45.000 | 10 | 1.276 | 0.027 | 0.073 | 0.057 | 0.200 |
| 50pct | close | 0.000 | 45.000 | 10 | 0.958 | 0.052 | 0.129 | 0.135 | 0.500 |
| 50pct | close | 0.000 | 90.000 | 10 | 0.328 | 0.027 | 0.044 | 0.135 | 0.500 |
| 50pct | close | 90.000 | 45.000 | 10 | 1.277 | 0.026 | 0.172 | 0.135 | 0.500 |
| 50pct | far | 0.000 | 45.000 | 10 | 0.824 | 0.055 | 0.111 | 0.135 | 0.500 |
| 50pct | far | 0.000 | 90.000 | 10 | 0.067 | 0.017 | 0.009 | 0.135 | 0.500 |
| 50pct | far | 90.000 | 45.000 | 10 | 1.403 | 0.028 | 0.189 | 0.135 | 0.500 |
| 60pct | close | 0.000 | 45.000 | 10 | 1.028 | 0.058 | 0.163 | 0.159 | 0.600 |
| 60pct | close | 0.000 | 90.000 | 10 | 0.297 | 0.027 | 0.047 | 0.159 | 0.600 |
| 60pct | close | 90.000 | 45.000 | 10 | 1.213 | 0.020 | 0.193 | 0.159 | 0.600 |
| 60pct | far | 0.000 | 45.000 | 10 | 0.837 | 0.057 | 0.133 | 0.159 | 0.600 |
| 60pct | far | 0.000 | 90.000 | 10 | 0.099 | 0.018 | 0.016 | 0.159 | 0.600 |
| 60pct | far | 90.000 | 45.000 | 10 | 1.325 | 0.016 | 0.211 | 0.159 | 0.600 |
| 80pct | close | 0.000 | 45.000 | 10 | 1.139 | 0.046 | 0.232 | 0.204 | 0.800 |
| 80pct | close | 0.000 | 90.000 | 10 | 0.403 | 0.030 | 0.082 | 0.204 | 0.800 |
| 80pct | close | 90.000 | 45.000 | 10 | 1.393 | 0.031 | 0.284 | 0.204 | 0.800 |
| 80pct | far | 0.000 | 45.000 | 10 | 0.919 | 0.041 | 0.187 | 0.204 | 0.800 |
| 80pct | far | 0.000 | 90.000 | 10 | 0.208 | 0.020 | 0.042 | 0.204 | 0.800 |
| 80pct | far | 90.000 | 45.000 | 10 | 1.392 | 0.024 | 0.284 | 0.204 | 0.800 |

## Conclusion
Elevation angle along-row closest to 1: close=45°, far=30°; under the far camera, 45° is no longer the view closest to 1 (far along-row OB: 90° 0.067, 45° 0.824, 30° 1.099). Both the absolute level and the optimal view change with the camera model.

## Limitations
Two rows of 14 plants, no periodic boundary; far is a narrow-field-of-view camera with the same ground coverage, not a full wide-field-of-view UAV model; no real oblique-view validation.

## Reproduction and artifacts
Run `python experiments\E19_camera_model\run.py`, then `python tools\make_r5_tables.py`; tables `T23_camera_height_curve.csv`, `T24_camera_joint_quantiles.csv`, `T38_camera_stage_summary.csv`.
