# E23 — Regression transfer

## Purpose
Using the 100 perturbed samples from E19, test the performance of parametric correction that predicts OB from canopy parameters within the same view and across views/cameras.

## Setup
Features leaf_scale, internode_scale, leaf_pitch, branch_angle, topping, LAI; two cameras × 6 views; linear regression, n=100; metrics R²/RMSE.

## Results
Same-view fits:

| camera | az | el | target | n | r2 | rmse |
|---|---|---|---|---|---|---|
| close | 0.000 | 15.000 | close_0_15 | 100 | 0.696 | 0.031 |
| close | 0.000 | 30.000 | close_0_30 | 100 | 0.843 | 0.041 |
| close | 0.000 | 45.000 | close_0_45 | 100 | 0.899 | 0.065 |
| close | 0.000 | 60.000 | close_0_60 | 100 | 0.867 | 0.102 |
| close | 0.000 | 90.000 | close_0_90 | 100 | 0.817 | 0.138 |
| close | 90.000 | 45.000 | close_90_45 | 100 | 0.841 | 0.077 |
| far | 0.000 | 15.000 | far_0_15 | 100 | 0.431 | 0.044 |
| far | 0.000 | 30.000 | far_0_30 | 100 | 0.841 | 0.046 |
| far | 0.000 | 45.000 | far_0_45 | 100 | 0.846 | 0.078 |
| far | 0.000 | 60.000 | far_0_60 | 100 | 0.796 | 0.119 |
| far | 0.000 | 90.000 | far_0_90 | 100 | 0.748 | 0.202 |
| far | 90.000 | 45.000 | far_90_45 | 100 | 0.822 | 0.083 |

Cross-view/cross-camera transfer:

| source | target | n | r2_source | r2_target | rmse_source | rmse_target | bias_target |
|---|---|---|---|---|---|---|---|
| close_0_90 | close_0_15 | 100 | 0.817 | -345.157 | 0.138 | 1.030 | -0.979 |
| close_0_90 | close_0_30 | 100 | 0.817 | -59.659 | 0.138 | 0.811 | -0.776 |
| close_0_90 | close_0_45 | 100 | 0.817 | -3.739 | 0.138 | 0.449 | -0.422 |
| close_0_90 | close_0_60 | 100 | 0.817 | 0.540 | 0.138 | 0.189 | -0.138 |
| close_0_90 | close_90_45 | 100 | 0.817 | -13.215 | 0.138 | 0.730 | -0.687 |
| close_0_90 | far_0_15 | 100 | 0.817 | -190.299 | 0.138 | 0.807 | -0.751 |
| close_0_90 | far_0_30 | 100 | 0.817 | -29.920 | 0.138 | 0.645 | -0.596 |
| close_0_90 | far_0_45 | 100 | 0.817 | -3.011 | 0.138 | 0.396 | -0.353 |
| close_0_90 | far_0_60 | 100 | 0.817 | 0.563 | 0.138 | 0.175 | -0.092 |
| close_0_90 | far_0_90 | 100 | 0.817 | 0.561 | 0.138 | 0.266 | 0.137 |
| close_0_90 | far_90_45 | 100 | 0.817 | -18.332 | 0.138 | 0.867 | -0.800 |
| close_0_45 | close_0_15 | 100 | 0.899 | -116.550 | 0.065 | 0.600 | -0.557 |
| close_0_45 | close_0_30 | 100 | 0.899 | -11.951 | 0.065 | 0.375 | -0.355 |
| close_0_45 | close_0_60 | 100 | 0.899 | -0.238 | 0.065 | 0.311 | 0.284 |
| close_0_45 | close_0_90 | 100 | 0.899 | -1.073 | 0.065 | 0.465 | 0.422 |
| close_0_45 | close_90_45 | 100 | 0.899 | -1.530 | 0.065 | 0.308 | -0.266 |
| close_0_45 | far_0_15 | 100 | 0.899 | -41.882 | 0.065 | 0.382 | -0.329 |
| close_0_45 | far_0_30 | 100 | 0.899 | -2.425 | 0.065 | 0.215 | -0.174 |
| close_0_45 | far_0_45 | 100 | 0.899 | 0.701 | 0.065 | 0.108 | 0.069 |
| close_0_45 | far_0_60 | 100 | 0.899 | -0.828 | 0.065 | 0.358 | 0.330 |
| close_0_45 | far_0_90 | 100 | 0.899 | -1.508 | 0.065 | 0.637 | 0.558 |
| close_0_45 | far_90_45 | 100 | 0.899 | -3.977 | 0.065 | 0.440 | -0.379 |
| far_0_45 | close_0_15 | 100 | 0.846 | -140.749 | 0.078 | 0.659 | -0.626 |
| far_0_45 | close_0_30 | 100 | 0.846 | -16.539 | 0.078 | 0.436 | -0.423 |
| far_0_45 | close_0_45 | 100 | 0.846 | 0.766 | 0.078 | 0.100 | -0.069 |
| far_0_45 | close_0_60 | 100 | 0.846 | 0.143 | 0.078 | 0.258 | 0.215 |
| far_0_45 | close_0_90 | 100 | 0.846 | -0.632 | 0.078 | 0.412 | 0.353 |
| far_0_45 | close_90_45 | 100 | 0.846 | -2.535 | 0.078 | 0.364 | -0.334 |
| far_0_45 | far_0_15 | 100 | 0.846 | -55.093 | 0.078 | 0.437 | -0.398 |
| far_0_45 | far_0_30 | 100 | 0.846 | -4.196 | 0.078 | 0.265 | -0.243 |
| far_0_45 | far_0_60 | 100 | 0.846 | -0.300 | 0.078 | 0.302 | 0.261 |
| far_0_45 | far_0_90 | 100 | 0.846 | -1.124 | 0.078 | 0.586 | 0.490 |
| far_0_45 | far_90_45 | 100 | 0.846 | -5.216 | 0.078 | 0.492 | -0.447 |
| far_0_30 | close_0_15 | 100 | 0.841 | -52.312 | 0.046 | 0.404 | -0.383 |
| far_0_30 | close_0_30 | 100 | 0.841 | -2.318 | 0.046 | 0.190 | -0.181 |
| far_0_30 | close_0_45 | 100 | 0.841 | -0.136 | 0.046 | 0.220 | 0.174 |
| far_0_30 | close_0_60 | 100 | 0.841 | -2.286 | 0.046 | 0.506 | 0.458 |
| far_0_30 | close_0_90 | 100 | 0.841 | -3.160 | 0.046 | 0.658 | 0.596 |
| far_0_30 | close_90_45 | 100 | 0.841 | 0.198 | 0.046 | 0.173 | -0.092 |
| far_0_30 | far_0_15 | 100 | 0.841 | -9.366 | 0.046 | 0.188 | -0.155 |
| far_0_30 | far_0_45 | 100 | 0.841 | -0.887 | 0.046 | 0.272 | 0.243 |
| far_0_30 | far_0_60 | 100 | 0.841 | -3.258 | 0.046 | 0.546 | 0.504 |
| far_0_30 | far_0_90 | 100 | 0.841 | -3.202 | 0.046 | 0.824 | 0.732 |
| far_0_30 | far_90_45 | 100 | 0.841 | -0.769 | 0.046 | 0.262 | -0.205 |

## Conclusion
Same-view R² is 0.43–0.90; across views/cameras only 7/44 combinations yield positive R² (best about 0.77). Parametric correction requires field-measurable canopy parameters and cannot be treated as a universal correction across views/cameras.

## Limitations
Features are model parameters rather than RGB-measurable features; linear model, only 100 samples, limited parameter range; no real field detector.

## Reproduction and artifacts
Run `python experiments\E23_regression_transfer\run.py`, then `python tools\make_r5_tables.py`; tables `T30_regression_transfer.csv`, `T42_regression_fit_by_view.csv`.
