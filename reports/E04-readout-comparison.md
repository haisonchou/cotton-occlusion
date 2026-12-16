# E04 — Readout comparison

## Purpose
Compare three readouts—pixel fraction, oracle count, and detector proxy—on the same rendering.

## Setup
Reference configuration, azimuth 0/90, elevation 90/60/45/30/15, 384², seed 0.

## Results
| el | OB_area | OB_count | OB_det | n_det | n_boll |
|---|---|---|---|---|---|
| 90.000 | 0.303 | 1.067 | 1.333 | 9.000 | 140.000 |
| 60.000 | 0.537 | 0.983 | 1.294 | 17.000 | 140.000 |
| 45.000 | 0.877 | 1.015 | 1.111 | 27.000 | 140.000 |
| 30.000 | 1.318 | 1.073 | 1.029 | 35.000 | 140.000 |
| 15.000 | 1.514 | 1.173 | 1.143 | 35.000 | 140.000 |

## Conclusion
The three measure different targets; E09 in R2 has already unified the comparison against T_count and presents it in percentage points.

## Limitations
The detector threshold is a hypothetical value; it has not been calibrated on a real detector.

## Reproduction and artifacts
Run `python experiments\E04_readout_comparison\run.py`; artifacts `out/readouts.csv`, `out/readout_masks.webp`.
