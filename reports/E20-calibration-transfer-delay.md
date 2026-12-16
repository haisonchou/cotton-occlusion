# E20 — Calibration transfer and decision delay

## Purpose
First calibrate pixel fraction to T_count, then report residual error across elevation/azimuth/canopy/camera; and recompute 40%/60% threshold delays using the calibrated thermal time curves.

## Setup
E19 reference grid and 100 perturbed samples; this experiment 1000–1300 °C·d (step 25) × 10 seeds × two cameras × nadir/45° along-row/45° cross-row; per camera at each anchor fit T_count=a+bV (primary anchor nadir, secondary anchor 45° along-row).

## Results
Calibration fits:

| intercept | slope | r2 | rmse | n | x_min | x_max | camera | anchor | az | el |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.045 | 10.799 | 0.932 | 0.070 | 210 | 0.000 | 0.091 | close | nadir | 0.000 | 90.000 |
| 0.006 | 3.756 | 0.980 | 0.038 | 210 | 0.000 | 0.245 | close | along45 | 0.000 | 45.000 |
| 0.160 | 19.947 | 0.726 | 0.139 | 210 | 0.000 | 0.051 | far | nadir | 0.000 | 90.000 |
| -0.002 | 4.583 | 0.972 | 0.045 | 210 | 0.000 | 0.196 | far | along45 | 0.000 | 45.000 |

Own-camera transfer error on the half-open reference grid (az=0, percentage points):

| el | close | far |
|---|---|---|
| 15.000 | 179.328 | 293.964 |
| 30.000 | 149.978 | 261.648 |
| 45.000 | 94.044 | 187.533 |
| 60.000 | 42.386 | 101.701 |
| 75.000 | 6.462 | 15.445 |
| 90.000 | 2.271 | -16.005 |

Transfer error on perturbed canopy (T40):

| data_camera | az | el | n | err_mean_pp | err_sd_pp | err_lo_pp | err_hi_pp | true_mean | pred_mean | scope | anchor | calib_camera |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| close | 0.000 | 15.000 | 100 | 188.649 | 47.374 | 179.363 | 197.934 | 0.558 | 2.444 | own | nadir | close |
| close | 0.000 | 30.000 | 100 | 158.502 | 53.208 | 148.073 | 168.931 | 0.558 | 2.143 | own | nadir | close |
| close | 0.000 | 45.000 | 100 | 105.309 | 60.755 | 93.401 | 117.217 | 0.558 | 1.611 | own | nadir | close |
| close | 0.000 | 60.000 | 100 | 62.452 | 64.872 | 49.737 | 75.167 | 0.558 | 1.182 | own | nadir | close |
| close | 0.000 | 90.000 | 100 | 41.755 | 67.753 | 28.475 | 55.034 | 0.558 | 0.975 | own | nadir | close |
| close | 90.000 | 45.000 | 100 | 143.773 | 54.840 | 133.024 | 154.522 | 0.558 | 1.996 | own | nadir | close |
| far | 0.000 | 15.000 | 100 | 338.223 | 89.333 | 320.714 | 355.732 | 0.558 | 3.940 | own | nadir | far |
| far | 0.000 | 30.000 | 100 | 294.706 | 96.709 | 275.751 | 313.661 | 0.558 | 3.505 | own | nadir | far |
| far | 0.000 | 45.000 | 100 | 228.260 | 111.796 | 206.348 | 250.172 | 0.558 | 2.840 | own | nadir | far |
| far | 0.000 | 60.000 | 100 | 156.545 | 121.717 | 132.688 | 180.401 | 0.558 | 2.123 | own | nadir | far |
| far | 0.000 | 90.000 | 100 | 97.314 | 155.776 | 66.782 | 127.847 | 0.558 | 1.531 | own | nadir | far |
| far | 90.000 | 45.000 | 100 | 348.578 | 91.824 | 330.581 | 366.575 | 0.558 | 4.044 | own | nadir | far |

40%/60% threshold delays (T26):

| camera | az | el | threshold | n | days_mean | days_sd | days_min | days_max | tt_shift_mean |
|---|---|---|---|---|---|---|---|---|---|
| close | 0.000 | 45.000 | 0.400 | 10 | -6.600 | 0.699 | -7 | -5 | -142.391 |
| close | 0.000 | 45.000 | 0.600 | 10 | -10.100 | 0.316 | -11 | -10 | -172.688 |
| close | 0.000 | 90.000 | 0.400 | 10 | 1.900 | 0.738 | 0 | 3 | 29.700 |
| close | 0.000 | 90.000 | 0.600 | 10 | 2.000 | 1.563 | -1 | 4 | 34.983 |
| close | 90.000 | 45.000 | 0.400 | 10 | -5.000 | 0.000 | -5 | -5 | -111.625 |
| close | 90.000 | 45.000 | 0.600 | 10 | -11.000 | 0.000 | -11 | -11 | -203.079 |
| far | 0.000 | 45.000 | 0.400 | 10 | -8.000 | 0.000 | -8 | -8 | -165.367 |
| far | 0.000 | 45.000 | 0.600 | 10 | -13.100 | 0.316 | -14 | -13 | -257.352 |
| far | 0.000 | 90.000 | 0.400 | 10 | 5.400 | 1.265 | 3 | 8 | 86.423 |
| far | 0.000 | 90.000 | 0.600 | 10 | 2.700 | 0.949 | 2 | 4 | 49.779 |
| far | 90.000 | 45.000 | 0.400 | 10 | -6.000 | 0.000 | -6 | -6 | -122.923 |
| far | 90.000 | 45.000 | 0.600 | 10 | -12.000 | 0.000 | -12 | -12 | -219.164 |

## Conclusion
The coefficients calibrated at nadir are only valid near nadir; after transfer across elevation/azimuth the error increases significantly, and cross-camera transfer likewise fails; decision delay days should be recomputed from the calibrated readings and can no longer be obtained by directly subtracting T_count from the area fraction.

## Limitations
The calibration is an empirical linear fit on the reference canopy; T_count is determined by the model stage; there are no real oblique-view images; threshold dates still depend on thermal time parameters of unfitted field phenology.

## Reproduction and artifacts
First run E19, then run `python experiments\E20_calibration_transfer\run.py`, then `python tools\make_r5_tables.py`; tables `T39_calibration_fit.csv`, `T25_calibration_transfer.csv`, `T40_calibration_joint.csv`, `T26_decision_delays.csv`.
