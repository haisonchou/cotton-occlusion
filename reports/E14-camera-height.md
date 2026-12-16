# E14 — Camera height

## Purpose
Compare OB of a 1.6 m / 45° close-range camera and a 20 m / equivalent narrow-field-of-view camera under the reference canopy.

## Setup
Reference canopy; elevation 90/60/45/30° along the row; 384²; the far-camera field of view is obtained by equivalence to the same ground coverage (about 3.8°).

## Results
| el | T | T_count | OB_close | OB_far | V_close | V_far |
|---|---|---|---|---|---|---|
| 90.000 | 0.136 | 0.500 | 0.303 | 0.059 | 0.041 | 0.008 |
| 60.000 | 0.136 | 0.500 | 0.537 | 0.464 | 0.073 | 0.063 |
| 45.000 | 0.136 | 0.500 | 0.877 | 0.798 | 0.119 | 0.108 |
| 30.000 | 0.136 | 0.500 | 1.318 | 1.101 | 0.179 | 0.150 |

## Conclusion
The absolute OB of the 20 m narrow-field-of-view camera is markedly lower (nadir 0.06 vs 0.30), but the elevation ordering and the 45° preference remain unchanged; absolute values depend on the camera model.

## Limitations
The 20 m camera is simulated with a sphere at the same distance plus an equivalent field of view, not a full UAV imaging model (no distortion/attitude variation).

## Reproduction and artifacts
Run `python experiments\E14_camera_height\run.py`; artifact `results/tables/T15_camera_height.csv`.
