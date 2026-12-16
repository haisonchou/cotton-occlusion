# E06_resolution_convergence

**Rendering Resolution Convergence**

## Purpose
OB of the same configuration at 256/384/512/768 px, to confirm that 512 has converged (avoiding quantization artifacts).

## Inputs
- Parameter set from E01

## Outputs
- `out/convergence.csv`
- `out/fig_convergence.webp`

## Run
```powershell
python experiments\E06_resolution_convergence\run.py
```

## Paper Location
§3.3 Method Description

## Conventions
- Read-only raw data (`HELIANG_ROOT`) (see data/README.md), outputs written to this directory's `out/`;
- To change parameters, edit `config.yaml`, do not modify the code;
- Before numbers enter the manuscript, they first go into `results/tables/`, then are collected into `numbers.yaml` by `tools/collect_numbers.py`.
