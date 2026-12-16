# E05_three_date_validation

**Three-date UAV image validation**

## Purpose
White/green pixel proportions on 6/30, 7/30, 9/30 vs model predictions, to validate the evolution of canopy composition with defoliation.

## Inputs
- Visible&MultiSpecPhotos (20 visible-light images)
- Parameter set from E01

## Outputs
- `out/three_date_validation.csv`

## Run
```powershell
python experiments\E05_three_date_validation\run.py
```

## Paper location
§4.5 Table 3

## Conventions
- Read-only raw data (`HELIANG_ROOT`) (see data/README.md), outputs written to this directory's `out/`;
- Change parameters in `config.yaml`, do not modify code;
- Numbers must go into `results/tables/` before entering the manuscript, then be collected into `numbers.yaml` by `tools/collect_numbers.py`.
