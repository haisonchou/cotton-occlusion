# E18 — Boundary effect

## Purpose
Compare OB of 2×7, 4×7, 2×14, 4×14 plant plots along rows at 90/60/45/30/15°, to test row-end/plot boundary effects; the analysis extends to 10 seeds and close/far two cameras.

## Setup
Reference density, topping 15, full canopy; 384²; original table seed 0; extended table seeds 0–9, two cameras, azimuth 0.

## Results
Original seed0 close table:

| n_rows | n_per_row | 15.0 | 30.0 | 45.0 | 60.0 | 90.0 |
|---|---|---|---|---|---|---|
| 2.000 | 7.000 | 1.514 | 1.318 | 0.877 | 0.537 | 0.303 |
| 2.000 | 14.000 | 1.551 | 1.221 | 0.761 | 0.451 | 0.279 |
| 4.000 | 7.000 | 1.554 | 1.334 | 0.949 | 0.485 | 0.240 |
| 4.000 | 14.000 | 1.500 | 1.199 | 0.826 | 0.509 | 0.348 |

10-seed close means:

| n_rows | n_per_row | 15.0 | 30.0 | 45.0 | 60.0 | 90.0 |
|---|---|---|---|---|---|---|
| 2.000 | 7.000 | 1.544 | 1.342 | 0.958 | 0.603 | 0.328 |
| 2.000 | 14.000 | 1.518 | 1.226 | 0.808 | 0.492 | 0.328 |
| 4.000 | 7.000 | 1.528 | 1.323 | 0.958 | 0.597 | 0.326 |
| 4.000 | 14.000 | 1.553 | 1.242 | 0.814 | 0.492 | 0.332 |

10-seed 20 m means:

| n_rows | n_per_row | 15.0 | 30.0 | 45.0 | 60.0 | 90.0 |
|---|---|---|---|---|---|---|
| 2.000 | 7.000 | 1.219 | 1.099 | 0.824 | 0.505 | 0.067 |
| 2.000 | 14.000 | 0.993 | 0.818 | 0.556 | 0.329 | 0.051 |
| 4.000 | 7.000 | 1.222 | 1.084 | 0.809 | 0.500 | 0.062 |
| 4.000 | 14.000 | 1.012 | 0.833 | 0.566 | 0.335 | 0.050 |

## Conclusion
Under 10 seeds, layout has little effect on nadir OB (close 0.326–0.332; 20 m 0.050–0.067), and the pitch ordering remains unchanged; the previous 20% difference for seed 0 is not robust to seed.

## Limitations
Periodic boundaries were not implemented; only the reference configuration was compared; the 4×14 plot cannot represent a full large field; the extension is only az=0.

## Reproduction and artifacts
Run `python experiments\E18_boundary\run.py`; tables `T22_boundary.csv`, `T32_boundary_seeds.csv`.
