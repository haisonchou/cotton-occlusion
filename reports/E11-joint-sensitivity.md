# E11 — Joint sensitivity

## Purpose
Using 60-sample Latin hypercube joint sampling of leaf length, internode length, leaf inclination angle, and fruiting branch inclination angle (with three topping levels balanced), report the OB quantiles at 90/60/45/30° and along the 45° cross-row transect.

## Setup
Reference canopy, full canopy, 384², seed 0; four continuous parameters ±20%/±15%, topping 12/15/18 balanced.

## Results
| az | el | p05 | p25 | p50 | p75 | p95 |
|---|---|---|---|---|---|---|
| 0.000 | 30.000 | 1.132 | 1.245 | 1.317 | 1.366 | 1.421 |
| 0.000 | 45.000 | 0.628 | 0.802 | 0.950 | 1.098 | 1.209 |
| 0.000 | 60.000 | 0.254 | 0.443 | 0.653 | 0.839 | 1.040 |
| 0.000 | 90.000 | 0.102 | 0.241 | 0.488 | 0.738 | 1.031 |
| 90.000 | 45.000 | 0.917 | 1.092 | 1.227 | 1.374 | 1.515 |

## Conclusion
The median along the row at 45° is close to 1, but the 5–95% interval is wide (0.63–1.21); along the row at 30° it is high (1.13–1.42). Joint sampling supports "45° is only close in the median" and does not support invariance across canopies.

## Limitations
Limited parameter ranges; does not include real field canopy structural differences; single seed.

## Reproduction and artifacts
Run `python experiments\E11_joint_sensitivity\run.py`; artifact `results/tables/T11_joint_quantiles.csv`.
