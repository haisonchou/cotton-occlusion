# E10 — Reference seed intervals

## Purpose
Quantify the inter-implementation variability caused by plant-level jitter: reference configuration with 24 views, 10 seeds per view.

## Setup
Topping 15, 18.5 plants/m², full canopy, half-open state; 4 azimuths × 6 elevations; 384²; seeds 0–9.

## Results
10-seed mean/interval for the reference configuration (az=0):

| el | OB_mean | OB_lo | OB_hi | OB_count_mean | OB_det_mean |
|---|---|---|---|---|---|
| 15.000 | 1.544 | 1.512 | 1.575 | 1.148 | 1.107 |
| 30.000 | 1.342 | 1.308 | 1.376 | 1.063 | 1.116 |
| 45.000 | 0.958 | 0.926 | 0.990 | 1.009 | 1.155 |
| 60.000 | 0.603 | 0.578 | 0.629 | 0.959 | 1.262 |
| 75.000 | 0.357 | 0.340 | 0.373 | 0.884 | 1.439 |
| 90.000 | 0.328 | 0.311 | 0.345 | 0.959 | 1.788 |

10-seed mean/interval for readout errors (percentage points, az=0):

| el | n | err_area_pp_mean | err_area_pp_lo | err_area_pp_hi | err_count_pp_mean | err_count_pp_lo | err_count_pp_hi | err_det_pp_mean | err_det_pp_lo | err_det_pp_hi |
|---|---|---|---|---|---|---|---|---|---|---|
| 15.000 | 10.000 | -29.183 | -29.633 | -28.733 | 7.399 | 6.671 | 8.127 | 5.333 | 3.619 | 7.048 |
| 30.000 | 10.000 | -31.901 | -32.361 | -31.441 | 3.128 | 2.273 | 3.984 | 5.813 | 3.098 | 8.528 |
| 45.000 | 10.000 | -37.080 | -37.492 | -36.668 | 0.453 | -0.646 | 1.552 | 7.728 | 6.264 | 9.191 |
| 60.000 | 10.000 | -41.864 | -42.193 | -41.534 | -2.050 | -3.428 | -0.673 | 13.088 | 9.316 | 16.861 |
| 75.000 | 10.000 | -45.190 | -45.415 | -44.965 | -5.803 | -7.153 | -4.454 | 21.958 | 17.557 | 26.360 |
| 90.000 | 10.000 | -45.578 | -45.805 | -45.351 | -2.070 | -4.529 | 0.388 | 39.404 | 32.138 | 46.670 |

## Conclusion
Seed-to-seed differences cannot be ignored: the 95% CI of OB at nadir is approximately 0.31–0.34; the difference between 45° and 135° at 60° falls within the seed interval.

## Limitations
Only the reference configuration was repeated across seeds; the grid's defoliation/sensitivity panels still use seed 0.

## Reproduction and artifacts
Run `python experiments\E10_seed_intervals\run.py`; artifacts `results/tables/T10_seed_intervals.csv`, `T19_seed_readout_errors.csv`.
