# E02_parameter_sensitivity

**Parameter sensitivity (±20%)**

## Purpose
Perturb leaf length, leaf inclination angle, internode length, and fruit branch angle by ±20% each, and check whether the topping ranking and deviation magnitude are robust.

## Inputs
- Parameter set from E01

## Outputs
- `out/sensitivity.csv`

## Run
```powershell
python experiments\E02_parameter_sensitivity\run.py
```

## Paper Location
§4.4 Robustness

## Conventions
- Read-only raw data (`DATA_ROOT`) (see data/README.md), outputs written to this directory's `out/`;
- Change parameters in `config.yaml`, do not modify code;
- Numbers are stored in `results/tables/` and `results/numbers.yaml`.
