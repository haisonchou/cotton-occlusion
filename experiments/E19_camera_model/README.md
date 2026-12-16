# E19_camera_model

**Comparison of near-range 1.6 m/45° and far-range 20 m/3.8° camera models (R5-E1)**

## Purpose
Address reviewer W1/Q1: OB and 10-seed intervals for the two camera models at 90/75/60/45/30/15° elevation angles and 0/45/90/135° orientations; additionally provide 100-sample joint perturbation and 20/50/60/80% bell-opening stages.

## Inputs
- E01 field parameters; `HELIANG_ROOT` can change the data root directory.

## Design
- close: distance 1.6 m, FOV 45°; far: 20 m, FOV back-calculated from the same ground coverage (about 3.8°).
- Reference canopy (topping 15, defoliation 0, treaty 1150 °C·d), 384², seeds 0–9.
- joint: 100 Latin hypercube samples (leaf length/internode ±20%, leaf inclination/branch inclination ±15°, topping 12/15/18), TT=1150.
- stages: 20/50/60/80% correspond to TT 1000/1150/1200/1300, looking at nadir, 45° along-row/cross-row.

## Outputs
- `out/camera_curves_raw.csv`, `out/camera_curves_summary.csv`
- `out/camera_joint_raw.csv`, `out/camera_joint_quantiles.csv`
- `out/camera_stage_raw.csv`, `out/camera_stage_summary.csv`
- `out/camera_model_meta.csv`

## Run
```powershell
python experiments\E19_camera_model\run.py
```
