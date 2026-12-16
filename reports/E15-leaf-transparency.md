# E15 — Leaf-transparency control

## Purpose
Separate the two mechanisms of leaf occlusion of bolls and leaf/stem denominator by a control render that removes leaves from the occlusion depth test (keeping leaf area in T).

## Setup
Reference canopy; elevation 90/60/45/15° along the row and 45° across the row; 384².

## Results
| az | el | OB_normal | OB_leaf_transparent | OBb_normal | OBb_transparent | V_normal | V_transparent | T | T_count |
|---|---|---|---|---|---|---|---|---|---|
| 0.000 | 90.000 | 0.303 | 2.407 | 1.051 | 0.797 | 0.041 | 0.327 | 0.136 | 0.500 |
| 0.000 | 60.000 | 0.537 | 2.506 | 0.975 | 0.815 | 0.073 | 0.340 | 0.136 | 0.500 |
| 0.000 | 45.000 | 0.877 | 2.519 | 0.952 | 0.816 | 0.119 | 0.342 | 0.136 | 0.500 |
| 0.000 | 15.000 | 1.514 | 2.334 | 0.984 | 0.846 | 0.206 | 0.317 | 0.136 | 0.500 |
| 90.000 | 45.000 | 1.252 | 2.063 | 0.989 | 0.862 | 0.170 | 0.280 | 0.136 | 0.500 |

## Conclusion
Under normal rendering, the nadir-view OB is 0.30; after removing leaf occlusion it rises to 2.41, indicating that both leaf occlusion and the leaf/stem denominator contribute and act in opposite directions.

## Limitations
The transparency treatment is a counterfactual: leaves still occupy pixels at the background but no longer occlude non-leaf organs; it is not equivalent to real light-transmitting leaves.

## Reproduction and artifacts
Run `python experiments\E15_leaf_transparency\run.py`; artifact `results/tables/T16_leaf_transparency.csv`.
