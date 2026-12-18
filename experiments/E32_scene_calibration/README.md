# E32 - boundary-controlled calibration transfer across scene scales

## Purpose

E32 tests whether the E28 small-scene (2x7) calibration survives a scene
expansion to 2x80, using the same 150 base canopies, parameters, seeds and
90/30/30 split.

## Data and design (`run.py`)

- Small scene: the E28 2x7 reference canopies (values are identical to E28:
  V/T/OB/T_count differences are zero).
- Expanded scene: 2x80.  The original seven columns are retained at their
  original positions with their original plant ids/seeds; 73 outer columns are
  added around them.  The central 2x2 target is the E28 target block (ids 3, 4,
  10, 11).
- The camera target is fixed at 55% of the 2x7 canopy height in both scenes.
- The primary label is the scene-level actual `T_count` of the expanded scene
  (all 160 plants, including off-frame plants); `V` uses visible pixels only.
- Three nominal checkpoints (TT 1000/1150/1300); two cameras x four along-row
  elevations; 384 x 384 px; 150 base canopies (per-canopy seed `sample % 10`).
- Outputs: `out/calibration_data.csv` (7,200 rows), `out/target_lock_check.csv`
  (450 rows), `out/generation_meta.csv`.

## Analysis

- `analyze.py` fits `trunc_nadir`, `multiview` (V only), `geometry` and
  `sameview` in each train/test regime, including the **large->small** reverse
  transfer.  Outputs: `e32_model_summary.csv`, `e32_paired.csv`,
  `e32_train_size_compare.csv`, `e32_target_summary.csv`, `e32_view_mae.csv`.
- `direct_tests.py` computes the direct paired tests and tail diagnostics
  (`e32_gain_change.csv`, `e32_tail_summary.csv`): geometry advantage change
  3.17 pp, cross-scale degradation 7.33 pp, retrain recovery -2.90 pp.
- `interaction_diagnostics.py` computes the exploratory camera-configuration x elevation
  interaction and same-canopy V/error changes
  (`e32_interaction.csv`, `e32_vchange.csv`).
- `repeated_splits.py` reruns five stratified 60/20/20 splits
  (`e32_repeated_splits.csv`).
- `pooled_control.py` fits the single-scale and pooled models on the same frozen
  rows and reports the E32-P control: S/L MAE, worst MAE, P95 per scale,
  D_pair, prediction SD, stage bias and the M7 validation self-check. Outputs:
  `e32_pooled_summary.csv`, `e32_pooled_paired.csv`, `e32_pooled_by_stage.csv`,
  `e32_pooled_m7.csv`; see supplement Table 51.

Main Table 1 reports all four transfer directions. The large->small results are
in `e32_model_summary.csv` and `e32_paired.csv`, and are reported in the supplement.

## Run

```bash
python experiments/E32_scene_calibration/run.py             # about 45 min, 8 workers
python experiments/E32_scene_calibration/analyze.py
python experiments/E32_scene_calibration/direct_tests.py
python experiments/E32_scene_calibration/interaction_diagnostics.py
python experiments/E32_scene_calibration/repeated_splits.py
python experiments/E32_scene_calibration/pooled_control.py
```

`E32_WORKERS` controls the process count (default 8) and `E32_SAMPLES` limits the
number of base canopies for a quick check.  `run.py` reads
`experiments/E28_bounded_calibration/out/calibration_data.csv` for the canopy
parameters and uses the frozen field parameters when the raw Changji data are
absent.  The analysis scripts need no rendering and no raw data.
