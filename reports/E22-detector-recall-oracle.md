# E22 — Detector recall and oracle decomposition

## Purpose
Examine the recall–error relationship of the detector proxy, and decompose the bias of oracle counts by flowering stage and visibility rate (E16 extended to 10 seeds).

## Setup
Reference canopy (topping 15, defoliation 0, TT 1150); two cameras × 6 views (along-row 90/60/45/30/15° and 90° cross-row 45°) × 10 seeds; φ_min=0.05..0.8, A_min=20..320 px². Oracle: 20/50/80% flowering, nadir and 45° along-row, 10 seeds, close camera.

## Results
Detector grid error ranges (by camera/view):

| camera | az | el | err_min | err_max | recall_min | recall_max |
|---|---|---|---|---|---|---|
| close | 0.000 | 15.000 | -10.248 | 50.000 | 0.090 | 0.560 |
| close | 0.000 | 30.000 | -9.444 | 50.000 | 0.046 | 0.496 |
| close | 0.000 | 45.000 | -29.238 | 50.000 | 0.014 | 0.410 |
| close | 0.000 | 60.000 | -50.000 | 50.000 | 0.000 | 0.343 |
| close | 0.000 | 90.000 | 6.173 | 50.000 | 0.000 | 0.270 |
| close | 90.000 | 45.000 | -9.677 | 50.000 | 0.023 | 0.617 |
| far | 0.000 | 15.000 | -38.333 | 50.000 | 0.007 | 0.309 |
| far | 0.000 | 30.000 | -32.167 | 50.000 | 0.011 | 0.300 |
| far | 0.000 | 45.000 | -4.410 | 50.000 | 0.011 | 0.246 |
| far | 0.000 | 60.000 | -7.311 | 50.000 | 0.000 | 0.203 |
| far | 0.000 | 90.000 | -50.000 | 50.000 | 0.000 | 0.044 |
| far | 90.000 | 45.000 | -36.361 | 50.000 | 0.011 | 0.643 |

Minimum recall settings achieving |mean error|≤10 percentage points:

| camera | az | el | n_settings | min_recall | min_recall_visible | phi_min | a_min | err_mean_pp |
|---|---|---|---|---|---|---|---|---|
| close | 0.000 | 15.000 | 23 | 0.090 | 0.143 | 0.800 | 20.000 | 0.900 |
| close | 0.000 | 30.000 | 27 | 0.046 | 0.077 | 0.800 | 20.000 | -9.444 |
| close | 0.000 | 45.000 | 21 | 0.084 | 0.172 | 0.500 | 20.000 | -8.749 |
| close | 0.000 | 60.000 | 15 | 0.030 | 0.072 | 0.500 | 80.000 | -9.167 |
| close | 0.000 | 90.000 | 3 | 0.270 | 0.834 | 0.050 | 20.000 | 6.173 |
| close | 90.000 | 45.000 | 18 | 0.107 | 0.156 | 0.800 | 20.000 | -9.677 |
| far | 0.000 | 15.000 | 10 | 0.114 | 0.242 | 0.400 | 20.000 | 5.451 |
| far | 0.000 | 30.000 | 16 | 0.091 | 0.210 | 0.600 | 20.000 | 7.349 |
| far | 0.000 | 45.000 | 18 | 0.011 | 0.034 | 0.800 | 20.000 | 4.167 |
| far | 0.000 | 60.000 | 8 | 0.119 | 0.401 | 0.150 | 20.000 | 8.146 |
| far | 0.000 | 90.000 | 0 | nan | nan | nan | nan | nan |
| far | 90.000 | 45.000 | 11 | 0.013 | 0.019 | 0.800 | 80.000 | -9.375 |

Oracle visibility rates and bias:

| stage | az | el | n | n_open | n_closed | vis_open | vis_closed | vis_rate_open | vis_rate_closed | oracle_readout | T_count | bias_pp | bias_sd_pp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20pct | 0.000 | 45.000 | 10 | 28.000 | 112.000 | 16.300 | 49.800 | 0.582 | 0.445 | 0.247 | 0.200 | 4.691 | 1.386 |
| 20pct | 0.000 | 90.000 | 10 | 28.000 | 112.000 | 9.200 | 32.600 | 0.329 | 0.291 | 0.221 | 0.200 | 2.124 | 3.243 |
| 50pct | 0.000 | 45.000 | 10 | 70.000 | 70.000 | 34.400 | 33.800 | 0.491 | 0.483 | 0.505 | 0.500 | 0.453 | 1.773 |
| 50pct | 0.000 | 90.000 | 10 | 70.000 | 70.000 | 22.700 | 24.800 | 0.324 | 0.354 | 0.479 | 0.500 | -2.070 | 3.967 |
| 80pct | 0.000 | 45.000 | 10 | 112.000 | 28.000 | 51.800 | 19.900 | 0.463 | 0.711 | 0.723 | 0.800 | -7.743 | 1.611 |
| 80pct | 0.000 | 90.000 | 10 | 112.000 | 28.000 | 42.200 | 17.900 | 0.377 | 0.639 | 0.702 | 0.800 | -9.791 | 3.003 |

## Conclusion
At close nadir, only 3 of 45 threshold settings achieve |error|≤10 points, with a minimum all-flowering recall of about 0.27 and a visible-flowering recall of about 0.83; at 20 m nadir no setting satisfies this, so "sufficient recall is enough" must be judged by view and threshold.

## Limitations
The detector is a hypothetical threshold model, not a trained real detector; recall is derived from visible score/area thresholds, not recall in the annotation sense; oracle bias varies with stage and view (with 10 seeds, 20/50/80% nadir is about +2.1/−2.1/−9.8 points, and 45° along-row is about +4.7/+0.5/−7.7 points).

## Reproduction and artifacts
Run `python experiments\E22_recall_oracle\run.py`, then `python tools\make_r5_tables.py`; tables `T28_detector_recall_summary.csv`, `T29_oracle_decomposition_summary.csv`, `T43_required_recall.csv`.
