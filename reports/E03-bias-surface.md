# E03 — Bias surface

## Purpose
Scan defoliation, density, topping, and camera pitch on a field-calibrated canopy to obtain the OB surface.

## Setup
3 topping × 3 density × 4 defoliation × 6 pitch × 4 azimuth = 864 views; 384²; seed 0.

## Results
Mean OB for the reference configuration (topping 15, density 18.5):

| el | 0.0 | 0.3 | 0.6 | 0.9 |
|---|---|---|---|---|
| 15.000 | 1.626 | 1.691 | 1.520 | 1.079 |
| 30.000 | 1.505 | 1.433 | 1.386 | 1.006 |
| 45.000 | 1.068 | 1.001 | 1.141 | 0.910 |
| 60.000 | 0.667 | 0.591 | 0.773 | 0.748 |
| 75.000 | 0.369 | 0.316 | 0.484 | 0.514 |
| 90.000 | 0.305 | 0.298 | 0.470 | 0.548 |

Old azimuth decomposition table: `T07_azimuth_effect.csv` (see `T10` for the 10-seed reference values of R2).

## Conclusion
Pitch and defoliation dominate OB; the seed interval and joint sampling of R2 (T10/T11) supplement the statistical uncertainty.

## Limitations
The `az` column of the old E03 CSV is lost at non-zero azimuths; the density/topping aggregation (E12) averages over the four azimuths and does not depend on that column.

## Reproduction and artifacts
Run `python experiments\E03_bias_surface\run.py`; artifact `out/bias_surface.csv`; tables `T07`, `T12`.
