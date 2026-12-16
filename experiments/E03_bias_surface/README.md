# E03_bias_surface

**Bias surface (density × defoliation × topping × camera position)**

## Purpose
Scan the defoliation progression and camera pitch on the field-calibrated canopy to obtain the OB surface; resolution must be ≥512 px.

## Inputs
- Parameter set from E01

## Outputs
- `out/bias_surface.csv`
- `out/fig_bias_surface.webp`

## Run
```powershell
python experiments\E03_bias_surface\run.py
```

## Paper location
§4.2 Figure 3

## Conventions
- Read-only raw data (`DATA_ROOT`) (see data/README.md), outputs written to this directory's `out/`;
- Change parameters in `config.yaml`, do not modify code;
- Numbers are stored in `results/tables/` and `results/numbers.yaml`.
