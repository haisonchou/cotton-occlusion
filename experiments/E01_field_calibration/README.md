# E01_field_calibration

**Model Parameter Calibration (Changji 2024)**

## Purpose
Derive model parameters from measured data and provide a model-field comparison table (plant height, boll count, node count, internode, leaf/fruiting branch angle, density, open-boll ratio).

## Inputs
- CottonYield.csv
- Agronomic/Agronomic.csv
- Agronomic/Morphological.csv
- Weather/Weather.csv

## Outputs
- `out/calibration_table.csv`
- `out/field_params.json`

## Run
```powershell
python experiments\E01_field_calibration\run.py
```

## Paper Location
Table 1, §4.1

## Conventions
- Read-only raw data (`HELIANG_ROOT`) (see data/README.md), outputs written to this directory's `out/`;
- To change parameters, edit `config.yaml`, do not modify code;
- Before numbers enter the manuscript, first put them into `results/tables/`, then collect them into `numbers.yaml` via `tools/collect_numbers.py`.
