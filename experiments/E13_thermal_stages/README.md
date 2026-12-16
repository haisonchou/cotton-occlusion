# E13_thermal_stages

**Boll-opening stages 20/50/60/80% and decision-layer conversion (B5/B6)**

## Purpose
On the reference canopy, provide OB (nadir / 45° along-row / 45° across-row) at 20%, 50%, 60%, and 80% boll-opening states,
and convert the pixel proportion deviation at the 40% and 60% thresholds into boll-opening percentage points and threshold-trigger days.

## Inputs
- E01 parameter set, raw weather (used for accumulated temperature–date)
- Reference configuration: topping 15, 18.5 plants/m², full canopy

## Outputs
- `out/thermal_stages.csv`
- `out/decision_conversion.csv`

## Run
```powershell
python experiments\E13_thermal_stages\run.py
```
