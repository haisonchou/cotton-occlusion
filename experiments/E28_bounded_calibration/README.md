# E28 - bounded cross-view calibration with grouped splits

## Purpose

E28 separates "cross-view calibration fails" from "unconstrained linear
extrapolation leaves [0, 1]".  On unseen canopies it compares linear, truncated,
fractional-logit, isotonic, pooled V-only, geometry-conditioned and target-view
dedicated calibration, with splits grouped by base canopy.

## Design (`run.py`)

- 150 base canopies drawn by Latin hypercube: leaf length/internode +/-20%,
  leaf/branch inclination +/-15 deg, topping nodes 12/15/18, seed `sample % 10`.
- Three nominal thermal-time checkpoints (TT 1000/1150/1300; at topping 15 these
  are approximately 20/50/80% open, while the actual `T_count` depends on
  topping).
- Two cameras (close 1.6 m / 45 deg, far 20 m / 3.8 deg) x four along-row
  elevations (90/45/30/15 deg), 384 x 384 px.
- Split by base canopy 60/20/20 (90/30/30 canopies, stratified by topping): all
  stages, views and camera copies of a canopy stay in one split.
- Outputs: `out/calibration_data.csv` (3,600 rows), `out/splits.csv` (150 rows),
  `out/generation_meta.csv`.

## Analysis (`analyze.py`)

Models: `linear_nadir`, `trunc_nadir`, `logit_nadir`, `iso_nadir` (per camera),
`multiview` (V only, all views), `geometry` (V + elevation + camera + V x
geometry interactions, selected on validation), and `sameview` (target-view
reference).  Extra splits cover leave-one-view, cross-camera nadir calibration
and leave-one-management.  Metrics are MAE, signed bias and P95 in percentage
points, out-of-range rates, threshold decisions, and a paired bootstrap grouped
by base canopy (2,000 resamples).

Final tables: `T49`-`T55`, `T68`-`T70`, `T82`.  The main-text numbers are 11.1 pp
geometry MAE and -3.14 pp geometry minus V-only (95% CI -3.79 to -2.40).

## Run

```bash
python experiments/E28_bounded_calibration/run.py       # about 8-10 min
python experiments/E28_bounded_calibration/analyze.py   # needs scikit-learn
python experiments/E28_bounded_calibration/audit_labels.py
python experiments/E28_bounded_calibration/unclipped_metrics.py
python experiments/E28_bounded_calibration/make_figure.py
```

Set `E28_WORKERS` to control the process count (default 4).  `DATA_ROOT` is
optional: without the raw Changji data the frozen parameters in
`experiments/common/field_params.csv` are used.
