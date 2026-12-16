# E13 — Opening stages and decisions

## Purpose
Examine OB at the 20/50/60/80% boll opening stages, and convert the pixel fraction deviation at the 40%/60% thresholds into boll opening percentage points and threshold trigger days.

## Setup
Reference canopy, nadir/45° along-row/45° across-row, 384²; thresholds 40% and 60% correspond to 1100/1200 °C·d; days are mapped from the daily accumulated temperature in the data file Weather.csv.

## Results
| stage | tt | az | el | T_count | T | V | OB |
|---|---|---|---|---|---|---|---|
| 20pct | 1000.000 | 0.000 | 90.000 | 0.200 | 0.059 | 0.010 | 0.169 |
| 20pct | 1000.000 | 0.000 | 45.000 | 0.200 | 0.059 | 0.040 | 0.689 |
| 20pct | 1000.000 | 90.000 | 45.000 | 0.200 | 0.059 | 0.059 | 1.002 |
| 50pct | 1150.000 | 0.000 | 90.000 | 0.500 | 0.136 | 0.041 | 0.303 |
| 50pct | 1150.000 | 0.000 | 45.000 | 0.500 | 0.136 | 0.119 | 0.877 |
| 50pct | 1150.000 | 90.000 | 45.000 | 0.500 | 0.136 | 0.170 | 1.252 |
| 60pct | 1200.000 | 0.000 | 90.000 | 0.600 | 0.162 | 0.044 | 0.273 |
| 60pct | 1200.000 | 0.000 | 45.000 | 0.600 | 0.162 | 0.159 | 0.985 |
| 60pct | 1200.000 | 90.000 | 45.000 | 0.600 | 0.162 | 0.193 | 1.192 |
| 80pct | 1300.000 | 0.000 | 90.000 | 0.800 | 0.207 | 0.080 | 0.388 |
| 80pct | 1300.000 | 0.000 | 45.000 | 0.800 | 0.207 | 0.230 | 1.109 |
| 80pct | 1300.000 | 90.000 | 45.000 | 0.800 | 0.207 | 0.281 | 1.358 |

| threshold | tt | date | az | el | T_count | V | err_pp | tt_shift | days_shift |
|---|---|---|---|---|---|---|---|---|---|
| 40pct | 1100.000 | 2024-07-03 | 0.000 | 90.000 | 0.400 | 0.029 | -37.058 | 185.290 | 11 |
| 40pct | 1100.000 | 2024-07-03 | 0.000 | 45.000 | 0.400 | 0.097 | -30.279 | 151.394 | 9 |
| 40pct | 1100.000 | 2024-07-03 | 90.000 | 45.000 | 0.400 | 0.103 | -29.720 | 148.599 | 9 |
| 60pct | 1200.000 | 2024-07-09 | 0.000 | 90.000 | 0.600 | 0.044 | -55.589 | 277.947 | 14 |
| 60pct | 1200.000 | 2024-07-09 | 0.000 | 45.000 | 0.600 | 0.159 | -44.090 | 220.450 | 11 |
| 60pct | 1200.000 | 2024-07-09 | 90.000 | 45.000 | 0.600 | 0.193 | -40.743 | 203.713 | 11 |

## Conclusion
The pixel fraction underestimates by 37/56 percentage points at the 40%/60% thresholds (nadir), corresponding to the threshold arriving about 11/14 days late; at 45° along-row it still underestimates by about 30/44 percentage points and arrives 9/11 days late. OB also differs between the 20% and 80% stages, indicating that the deviation varies with the boll opening stage.

## Limitations
The accumulated temperature parameters were not fitted to field boll opening dates, so the date conversion is only illustrative within the model; the threshold days depend on the linear segment of thermal time (1000–1400 °C·d).

## Reproduction and artifacts
Run `python experiments\E13_thermal_stages\run.py`; artifacts `results/tables/T13_thermal_stages.csv`, `T14_decision_conversion.csv`.
