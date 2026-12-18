# E31 - two-image acquisition decisions

## Purpose

With a budget of two images per scene, E31 compares a single view, random image
pairs, nadir plus a fixed oblique view, and validation-selected best/robust
pairs.  It also compares a simple average of two single-view estimates with a
joint regression using both views.

## Data and design

- Reuses the E28 150 base canopies x 3 checkpoints x 8 views.
- Each `(sample, stage)` is a scene.  Single-view estimates use the E28
  geometry-conditioned model (V + elevation + camera + interactions), trained on
  train, with views/pairs selected on validation; test is evaluated once.
- Two-view estimators: simple average of the two single-view estimates; joint
  OLS on `[V1, V2, pred1, pred2]`, clipped to [0, 1].
- Leave-one-management retrain for topping 12/15/18; paired bootstrap over the
  30 test canopies (2,000 resamples).

## Outputs (`out/`)

`dual_view_summary.csv`, `dual_view_pairs.csv`, `dual_view_selection.csv`,
`dual_view_thresholds.csv`, `dual_view_lom.csv`, `dual_view_joint.csv`,
`dual_view_bootstrap.csv`, `dual_view_meta.csv`.

Final tables: `T61`-`T67`.  The best single-view MAE is 7.4 pp and the best
two-view joint estimate is 7.0 pp (difference CI includes zero).

## Run

```bash
python experiments/E31_dual_view/run.py
```

No rendering is performed; it reads the E28 frozen features and runs in
seconds.
