# E27 - scene-boundary convergence with a locked central target

## Purpose

E27 separates three effects that are confounded in a legacy plot-size sweep:
row-end exposure, frame clipping, and a change of the plants being evaluated.
The central 2x2 target is locked across plot sizes: plant positions and random
seeds are keyed by relative `(row, col)` offsets, and the camera target height
is `0.55 x target-set height`.  Both a target-only diagnostic and the original
full-frame readout are reported.

## Design

- Even grids: `n_rows in {2, 4, 6}`, `n_per_row in {8, 14, 20, 28, 40, 56, 80}`.
- Cameras: close (1.6 m / 45 deg) and far (20 m / 3.8 deg); elevation
  {90, 60, 45, 30, 15} deg, azimuth 0 (along rows); 10 seeds; 384 x 384 px.
- Target metrics: `target_V/T/OB/T_count` for the central 2x2 plants.
- Full-frame metrics: `full_V/T/OB/T_count` for the whole frame.
- Target-lock check: target geometry and seeds are compared across plot sizes
  (210/210 configurations locked).
- A 2x80 / 2x14 comparison at 20 m and 15 deg keeps the central target
  identical while the full-frame OB drops from 0.997 to 0.128 (target OB 0.214
  to 0.110).

## Outputs (`out/`)

- `convergence_raw.csv` - one row per (plot size, seed, camera, elevation), with
  both target and full-frame metrics (2,100 rows).
- `convergence_summary.csv` - mean/SD/95% CI by configuration.
- `convergence_steps.csv` - paired adjacent-size differences.
- `angle_rank.csv` - the elevation closest to OB = 1 for each size/camera.
- `target_lock_check.csv` - geometry/seed lock verification.
- `scene_meta.csv` - grid, cameras, resolution and target definition.

Final tables: `results/tables/T45_scene_convergence_summary.csv` through
`T48_scene_target_lock.csv`.  Main Fig. 1 and supplementary Fig. 5 are generated
by `make_figure.py` and `make_figure_full.py` (they read `results/tables` and
write `results/figures`).

## Run

```bash
python experiments/E27_scene_convergence/run.py
python experiments/E27_scene_convergence/angle_pairwise.py
python experiments/E27_scene_convergence/make_figure.py
python experiments/E27_scene_convergence/make_figure_full.py
```

Set `E27_WORKERS` to control the process count (default 3).  On the development
machine 210 jobs took about 21 minutes with 3 workers.  `DATA_ROOT` is optional:
if the raw Changji data are absent, the frozen parameters in
`experiments/common/field_params.csv` are used (see that folder's README).
