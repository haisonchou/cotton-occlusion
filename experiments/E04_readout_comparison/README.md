# E04_readout_comparison

**Three readout conventions**

## Purpose
Comparison of deviations among the area / count / detector readouts on the same batch of renders.

## Inputs
- The parameter set from E01

## Outputs
- `out/readouts.csv`
- `out/fig_readouts.webp`

## Run
```powershell
python experiments\E04_readout_comparison\run.py
```

## Paper Location
§4.3 Figure 4

## Conventions
- Read only the raw data (`HELIANG_ROOT`) (see data/README.md), and write outputs to `out/` in this directory;
- To change parameters, edit `config.yaml`; do not modify the code;
- Before numbers go into the manuscript, they must first go into `results/tables/`, and then be collected into `numbers.yaml` by `tools/collect_numbers.py`.
