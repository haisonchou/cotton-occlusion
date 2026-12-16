# E09 — Unified readout target

## Purpose
Re-score pixel fraction, oracle count, and detector proxy against the same agronomic target T_count, expressed in percentage points; also check detector threshold sensitivity.

## Setup
Reference grid: topping 12/15/18 × defoliation 0/0.3/0.6/0.9 × azimuth 0/90° × elevation 90/60/45/30/15°, 384², seed 0; detector thresholds φ=10/20/40%, A_min=40/80/160 px².

## Results
Summary table:

| subset | n | area_vs_T_mean_pp | area_vs_T_mae_pp | area_vs_Tcount_mean_pp | area_vs_Tcount_mae_pp | count_vs_Tcount_mean_pp | count_vs_Tcount_mae_pp | det_vs_Tcount_mean_pp | det_vs_Tcount_mae_pp |
|---|---|---|---|---|---|---|---|---|---|
| all_grid | 120 | -0.456 | 7.793 | -28.476 | 28.540 | 3.907 | 5.515 | 15.662 | 15.699 |
| reference_el | 5 | -1.225 | 5.742 | -37.646 | 37.646 | 3.111 | 3.450 | 9.100 | 9.100 |
| reference_nadir | 1 | -9.461 | 9.461 | -45.883 | 45.883 | 3.333 | 3.333 | 16.667 | 16.667 |
| reference_45 | 1 | -1.665 | 1.665 | -38.086 | 38.086 | 0.746 | 0.746 | 5.556 | 5.556 |
| reference_60 | 1 | -6.290 | 6.290 | -42.712 | 42.712 | -0.847 | 0.847 | 14.706 | 14.706 |

Threshold sensitivity for the reference configuration at nadir:

| phi_min | a_min | err_det_vs_Tcount_mean_pp | OB_det_mean |
|---|---|---|---|
| 0.100 | 40.000 | 13.636 | 1.273 |
| 0.100 | 80.000 | 13.636 | 1.273 |
| 0.100 | 160.000 | 50.000 | 2.000 |
| 0.200 | 40.000 | 16.667 | 1.333 |
| 0.200 | 80.000 | 16.667 | 1.333 |
| 0.200 | 160.000 | 50.000 | 2.000 |
| 0.400 | 40.000 | 50.000 | 2.000 |
| 0.400 | 80.000 | 50.000 | 2.000 |
| 0.400 | 160.000 | 50.000 | 2.000 |

## Conclusion
Pixel fraction as an estimate of T_count substantially underestimates; oracle count is close to T_count in the reference canopy; the detector proxy shifts from underestimation to overestimation with threshold and is uncalibrated.

## Limitations
The grid uses seed 0; the detector is a hypothetical recall model, not a real detector; T and T_count are different targets and cannot be ranked solely by distance from 1.

## Reproduction and artifacts
Run `python experiments\E09_readout_target\run.py`; artifacts `results/tables/T08_readout_target.csv`, `T09_readout_target_summary.csv`, `T18_detector_thresholds_summary.csv`; regenerate tables: `python tools\make_r2_tables.py`.
