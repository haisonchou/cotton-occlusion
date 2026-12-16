# E12 — Density and topping

## Purpose
Reuse the 864 views from E03 to summarize the effect of density × topping on elevation-averaged OB.

## Setup
From `experiments/E03_bias_surface/out/bias_surface.csv`; four azimuths, six elevations, four defoliation levels; this table uses the full canopy (defoliation=0).

## Results
| topping | 12.0 | 18.5 | 24.0 |
|---|---|---|---|
| 12.000 | 1.019 | 1.060 | 1.044 |
| 15.000 | 0.888 | 0.923 | 0.916 |
| 18.000 | 0.894 | 0.930 | 0.920 |

## Conclusion
Density and topping have a limited effect on the full-canopy mean OB (approximately 0.89–1.06), far smaller than the effect of elevation angle; this result does not change the main conclusion.

## Limitations
The az column of the old E03 CSV is lost at non-zero azimuths, so the summary is aggregated over four azimuths; no seed replication was performed for density/topping.

## Reproduction and artifacts
Run `python experiments\E12_density_topping\run.py`; artifact `results/tables/T12_density_topping.csv`.
