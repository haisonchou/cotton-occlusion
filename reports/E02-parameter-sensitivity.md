# E02 — Parameter sensitivity

## Purpose
OB changes under single-factor perturbations of leaf length, leaf pitch, internode length, and branch angle.

## Setup
Reference configuration; ±20% leaf length/internode, ±15° leaf/branch angle; three topping levels; nadir and 60°; 384²; seed 0.

## Results
| variant | 12 | 15 | 18 |
|---|---|---|---|
| baseline | 0.629 | 0.303 | 0.315 |
| branch_angle +15 | 0.567 | 0.097 | 0.102 |
| branch_angle -15 | 0.963 | 0.833 | 0.855 |
| internode +20% | 0.644 | 0.347 | 0.359 |
| internode -20% | 0.603 | 0.262 | 0.267 |
| leaf_len +20% | 0.337 | 0.114 | 0.118 |
| leaf_len -20% | 0.991 | 0.609 | 0.622 |
| leaf_pitch +15 | 0.884 | 0.144 | 0.148 |
| leaf_pitch -15 | 0.641 | 0.582 | 0.600 |
| no jitter | 0.593 | 0.330 | 0.344 |

## Conclusion
Both single-factor perturbations and topping significantly change nadir OB; no single parameter explains the full range.

## Limitations
Only covers nadir/60°, not 45° or joint interactions; R2's E11 has already added joint sampling.

## Reproduction and artifacts
Run `python experiments\E02_parameter_sensitivity\run.py`; artifact `out/sensitivity.csv`.
