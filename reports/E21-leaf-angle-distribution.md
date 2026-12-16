# E21 — Leaf-angle distribution

## Purpose
Replace the scalar ±15° leaf/branch inclination perturbation with per-leaf sampling from measured distributions (leaves n=29, branches n=33) to test the effect of leaf angle uncertainty on OB intervals; 100 canopies, two cameras, bootstrap 2000.

## Setup
Same 100 samples as E19 (leaf_scale/internode_scale/topping shared), leaf/branch inclination sampled per leaf from measured samples in Morphological.csv; views close 90/45, far 90/45/30; 384²; scalar control is the 100 samples from E19.

## Results
| variant | camera | el | n | p05 | p50 | p95 | p05_lo | p05_hi | p95_lo | p95_hi |
|---|---|---|---|---|---|---|---|---|---|---|
| empirical | close | 45.000 | 100 | 0.669 | 0.856 | 1.149 | 0.662 | 0.696 | 1.053 | 1.180 |
| empirical | close | 90.000 | 100 | 0.093 | 0.364 | 0.958 | 0.085 | 0.125 | 0.809 | 1.006 |
| empirical | far | 30.000 | 100 | 0.777 | 0.941 | 1.144 | 0.751 | 0.823 | 1.072 | 1.165 |
| empirical | far | 45.000 | 100 | 0.647 | 0.812 | 1.144 | 0.633 | 0.671 | 1.011 | 1.175 |
| empirical | far | 90.000 | 100 | 0.027 | 0.270 | 1.112 | 0.016 | 0.038 | 0.918 | 1.138 |
| scalar | close | 45.000 | 100 | 0.630 | 0.936 | 1.268 | 0.583 | 0.667 | 1.219 | 1.315 |
| scalar | close | 90.000 | 100 | 0.093 | 0.477 | 1.064 | 0.065 | 0.112 | 0.971 | 1.070 |
| scalar | far | 30.000 | 100 | 0.915 | 1.110 | 1.298 | 0.888 | 0.983 | 1.271 | 1.349 |
| scalar | far | 45.000 | 100 | 0.615 | 0.843 | 1.237 | 0.595 | 0.657 | 1.146 | 1.309 |
| scalar | far | 90.000 | 100 | 0.004 | 0.171 | 1.122 | 0.002 | 0.011 | 1.002 | 1.222 |

## Conclusion
Per-leaf sampling from the empirical distribution gives different intervals than the scalar ±15°: close 45° 5–95% is 0.67–1.15 (scalar 0.63–1.27), 20 m 30° is 0.78–1.14 (scalar 0.92–1.30). Leaf angle uncertainty still makes intervals near the optimal view very wide; using leaf/branch inclination samples from only 3 plants is the main limitation.

## Limitations
Only 3 plants provide leaf angle distributions; per-leaf sampling treats leaves as independent samples; only 5 views tested; no true oblique views; scalar and empirical share other parameter sampling.

## Reproduction and artifacts
Run `python experiments\E21_leaf_angle_empirical\run.py`, then `python tools\make_r5_tables.py`; table `T27_leaf_angle_empirical.csv`.
