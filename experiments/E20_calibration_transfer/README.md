# E20_calibration_transfer

**Calibration from pixel fraction to T_count, cross-geometry/cross-camera transfer, and decision delays (R5-E2)**

## Purpose
Reviewer W2/3.9-2/3.10-2/Q2/Q3: replace the percentage-point error from directly subtracting count share from area share with the residual error of "calibrating on a reference geometry and then transferring"; also recompute the 40%/60% threshold delay days.

## Inputs
- E19's `camera_curves_raw.csv` (half-open grid) and `camera_joint_raw.csv` (100 perturbation samples).
- Dense-stage curves rendered by this experiment itself for 1000–1300 °C·d (step 25), 10 seeds, two cameras, nadir/45° along-row/45° cross-row.

## Method
- For each camera at each anchor (primary: nadir; secondary: 45° along-row), fit $T_{count} = a + bV$.
- Transfer: other elevation angles/orientations of the same camera, 100 perturbed canopies, cross-camera.
- Decision delay: use the calibrated $\\hat T_{count}(t)$ to find the first 0.40/0.60 crossings on the dense thermal-time curves, then map to dates using Weather.csv.

## Outputs
- `out/calibration_stage_raw.csv`
- `out/calibration_fit.csv`
- `out/calibration_transfer_view.csv`
- `out/calibration_transfer_joint.csv`
- `out/decision_delays_raw.csv`, `out/decision_delays_summary.csv`

## Run
```powershell
python experiments\E19_camera_model\run.py
python experiments\E20_calibration_transfer\run.py
```
