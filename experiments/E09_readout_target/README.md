# E09_readout_target

**Unified comparison of three readouts against T_count (B1)**

## Purpose
On exactly the same renderings, re-score all three readouts—pixel proportion, oracle count, and detector proxy—against the agronomic target
$T_{\text{count}}$, with errors expressed in percentage points; also perform detector threshold sensitivity analysis.

## Inputs
- E01 parameter set (`HELIANG_ROOT`, default `data/heliang`)

## Outputs
- `out/readout_target.csv` — T, T_count, V, V_count, V_det, OB, and percentage-point errors for each view
- `out/detector_thresholds.csv` — threshold grid of visible proportion 10/20/40% × area 40/80/160 px²
- `out/readout_summary.csv` — mean/MAE for the full grid and the reference configuration

## Run
```powershell
python experiments\E09_readout_target\run.py
```

## Paper Location
§4.3 table/figure (R2 integration)
