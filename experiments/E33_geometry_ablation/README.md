# E33 - geometry feature ablation and the same-view reference

## Purpose

E33 compares, on the same E28 training data:

1. `V` only;
2. `V` plus camera / elevation metadata (additive);
3. continuous geometry interactions (the E28 geometry D model);
4. a full categorical view model;
5. a separate `sameview` fit per camera x elevation.

It also reports leave-one-view and leave-both-cameras-elevation diagnostics and
the eight-parameter `elevation x camera` check.

## Data and models

- Reuses E28: 150 base canopies x 3 nominal checkpoints x 2 cameras x 4
  elevations; 60/20/20 split by base canopy; 30 test canopies (720 views).
- No new rendering and no new model selection; E28's validation-selected model
  is geometry D: `V, elevation/90, camera, V*elevation/90, V*camera,
  V*elevation/90*camera` with an intercept (6 features + intercept).
- `categorical_full` has a separate intercept and slope for each of 8 views (16
  parameters); with unregularised OLS it is equivalent to `sameview`.

## Outputs (`out/`)

- `calibration_feature_ablation.csv`, `calibration_geometry_compare.csv`,
  `calibration_geometry_coefs.csv`, `geometry_predictions.csv`.
- `e33_extra_models.csv` (seven- vs eight-parameter check) and
  `e33_leaveout.csv` (single camera-elevation and both-camera leave-out).
- Corresponding tables: `T72`-`T74`, `T85`-`T86`.

Key results: geometry minus V-only = -3.14 pp (95% CI -3.79 to -2.40); geometry
minus sameview = +0.06 pp (geometry slightly worse, but small); the eight-parameter
`e x c` term changes test MAE from 11.13 to 11.11 pp.

## Run

```bash
python experiments/E33_geometry_ablation/run.py
python experiments/E33_geometry_ablation/run_extra.py
```

No rendering, no raw data; runs in seconds from the E28 frozen features.
