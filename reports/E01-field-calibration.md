# E01 — Field calibration

## Purpose
Derive model parameters from the Changji 2024 data and provide a model–field comparison table.

## Setup
22 treatments × 3 quadrats = 66 harvest quadrats; two 50-plant surveys; 3 plants × 16 nodes morphological survey; accumulated temperature from Weather.csv.

## Results
| quantity | model | field | model_sd | field_sd | kind |
|---|---|---|---|---|---|
| plant height (m) | 0.727 | 0.793 | 0.015 | 0.070 | predicted |
| bolls per plant | 10.000 | 8.251 | 0.000 | 2.766 | predicted |
| fruiting branches per plant | 10.000 | 10.860 | 0.000 | 3.017 | predicted |
| nodes on main stem | 16.000 | 16.000 | nan | nan | calibrated |
| internode length (cm) | 5.581 | 5.581 | nan | 2.170 | calibrated |
| leaf inclination (deg) | 65.900 | 65.900 | nan | 19.583 | calibrated |
| branch inclination (deg) | 56.700 | 56.700 | nan | 12.421 | calibrated |
| density (plants m-2) | 18.527 | 18.527 | nan | 5.724 | calibrated |
| open boll fraction at harvest | 1.000 | 0.952 | 0.000 | 0.051 | predicted |
| canopy height LAI | 2.318 | nan | nan | nan | diagnostic |

## Conclusion
Model plant height and boll number are predictions of the field; node number, internode length, inclination angles, and density are set from the survey.

## Limitations
Leaf/branch inclination angles come from a single survey of 3 plants; boll position within fruiting branches was not recorded; plant height uses only the August 3 survey.

## Reproduction and artifacts
Run `python experiments\E01_field_calibration\run.py`; artifacts `out/calibration_table.csv`, `out/boll_profile.csv`.
