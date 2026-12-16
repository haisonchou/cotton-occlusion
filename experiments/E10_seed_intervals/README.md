# E10_seed_intervals

**Reference configuration 24 views × 10 seeds (B2)**

## Purpose
Quantify the inter-implementation variation caused by plant-level jitter: under the reference configuration (topping 15, 18.5 plants/m², full canopy, half-open state), 6 pitch × 4 azimuth, repeat 10 seeds per view, and report the mean and 95% interval.

## Inputs
- Parameter set from E01 (`HELIANG_ROOT`)

## Outputs
- `out/seed_raw.csv` — OB, T, V, T_count for each seed/view
- `out/seed_intervals.csv` — mean, SD, 95% CI, n for each view

## Run
```powershell
python experiments\E10_seed_intervals\run.py
```
