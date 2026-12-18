# Frozen simulation features

These per-view CSV files are the frozen inputs for the statistics reported in
the paper.  They are derived simulation outputs; no raw field or UAV data are
included.  They can be used to rerun every statistic in E28, E31, E32 and E33
without a renderer.

## Files and row counts

| file | rows | experiment | contents |
|---|---:|---|---|
| `experiments/E28_bounded_calibration/out/calibration_data.csv` | 3,600 | E28 | 150 base canopies × 3 checkpoints × 8 views (2×7 scene) |
| `experiments/E28_bounded_calibration/out/splits.csv` | 150 | E28 | frozen 90/30/30 base-canopy split and canopy parameters |
| `experiments/E32_scene_calibration/out/calibration_data.csv` | 7,200 | E32 | same 150 canopies × 3 checkpoints × 8 views × 2 scene sizes |
| `experiments/E32_scene_calibration/out/target_lock_check.csv` | 450 | E32 | 150 canopies × 3 checkpoints target-lock check |
| `experiments/E27_scene_convergence/out/convergence_raw.csv` | 2,100 | E27 | 210 configurations × 10 seeds (plot-size grid) |
| `experiments/E29_projection_decomposition/out/decomposition_raw.csv` | 300 | E29 | 10 seeds × 3 stages × 2 cameras × 5 elevations |

Final summary tables are in `results/tables/` (`T45`–`T93`); the per-row files
above are the inputs for independent recomputation. The E32-P control outputs (`e32_pooled_*.csv`) are derived from the same E32 features; see `experiments/E32_scene_calibration/README.md`.

## E32/E28 column dictionary

The E28 and E32 tables share the per-view schema.  The reviewer-suggested names
are listed in parentheses.

| column | meaning |
|---|---|
| `sample` (`canopy_id`) | base-canopy index, 0–149 |
| `split` | `train` / `val` / `test`, assigned by base canopy (90/30/30) |
| `stage` | nominal checkpoint name (`20pct`, `50pct`, `80pct`) |
| `tt` (`thermal_time`) | nominal thermal time: 1000 / 1150 / 1300 °C·d |
| `topping` | topping node 12 / 15 / 18 |
| `camera` | `close` (1.6 m / 45°) or `far` (20 m / ~3.8°) |
| `az` | azimuth (0° along rows; these experiments use 0) |
| `el` (`elevation`) | camera elevation in degrees: 90, 45, 30, 15 (E28/E32); E27 adds 60 |
| `scene` (`scene_size`) | E32 only: `small` (2×7) or `large` (2×80) |
| `n_rows`, `n_per_row` | planted layout; E32 small = 2×7, large = 2×80 |
| `target_height` | camera target height (m); fixed at 0.55 × 2×7 canopy height in E32 |
| `V` (`visible_white_share`) | visible open-boll white pixels / visible pixels |
| `T` (`nominal_white_share`) | nominal open-boll organ area / nominal organ area |
| `OB` | `V / T` (occlusion-bias ratio) |
| `T_count` (`Tcount`) | open bolls / all bolls (target label); scene-level for E32 (all 160 plants) |
| `n_open` (`open_boll_count`), `n_boll` (`total_boll_count`) | counts behind `T_count` |
| `leaf_scale`, `internode_scale`, `leaf_pitch`, `branch_angle`, `seed` | canopy parameter draw and seed for the base canopy |
| `target_*` (E32 only) | same metrics restricted to the fixed central 2×2 target block |

The E27 table uses `full_*` and `target_*` prefixes (`full_V`, `full_T`,
`full_OB`, `full_T_count`, etc.) for the full-frame and locked-target readouts.
The E29 table stores `T`, `P`, `V`, `OB`, `factor_proj = P/T`,
`factor_occ = V/P` and the identity error per view.

## Frozen split and seeds

- E28 `splits.csv` is the single source of the 90/30/30 base-canopy split
  (stratified by topping).  E32 reuses the same split and the same 150 base
  canopies.
- E28 canopy parameters are drawn with `numpy.random.default_rng(20261217)`
  and `make_samples()` in `experiments/E28_bounded_calibration/run.py`; each
  canopy seed is `sample % 10`.
- E27 uses seeds 0–9 for every plot configuration; E29 uses seeds 0–9 for the
  three stages.
- E32's extended scene keeps the original 2×7 columns at their original
  positions, plant ids and seeds; the target block is plant ids 3, 4, 10, 11.

## Field parameters

`experiments/common/field_params.csv` freezes the eight field-informed scalars
consumed by `field_params()` (density, nodes, internode length, leaf/branch
inclination, blade width, bolls per plant, plant height).  They are derived
statistics from the Changji dataset with the E01 definitions; see
`experiments/common/README.md`.  E27/E28/E29/E32 use them when `DATA_ROOT` is
not present.  E01–E26 still need the raw dataset.

## Verify

```bash
python tools/reproduce_stats.py
python tools/verify_key_numbers.py
```

`verify_key_numbers.py` recomputes the headline numbers from these frozen
features and compares them with the expected values/tolerances recorded in the
script (not with `numbers.yaml`).
