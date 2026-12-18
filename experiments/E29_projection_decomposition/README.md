# E29 - projection x occlusion decomposition

## Purpose

E29 decomposes `OB = V/T` into two factor ratios:

```
OB = (P/T) * (V/P)
```

where `P_i` is the pixel count of organ `i` rendered alone (its own z-buffer),
`C_i` is its visible pixel count in the full scene, and `A_i` is its nominal
area.  Both factors may exceed one.  A scene without inter-organ occlusion tests
the occlusion factor against one, and the identity error is checked.

## Design

- Ten seeds x three stages (20/50/80% at TT 1000/1150/1300) x two cameras x five
  along-row elevations (90/60/45/30/15 deg), 384 x 384 px.
- Per view: `render_id` gives `C_i`; an independent per-organ render gives `P_i`;
  `A_i` comes from the model.
- Metrics: `T, P, V, OB`, `factor_proj = P/T`, `factor_occ = V/P`, identity
  error, clipped-organ area fraction, and flags for opposite deviations and
  deviations larger than 5%.
- No-occlusion control: ten isolated bolls (no overlap) should give occlusion
  factor 1.
- Analytic count-bias check: reproduces the oracle decomposition from E22.

## Outputs (`out/`)

- `decomposition_raw.csv` (300 rows), `decomposition_summary.csv`,
  `decomposition_cases.csv`, `identity_check.csv`, `oracle_formula_check.csv`
  and `view_risk.csv`.
- Main Fig. 2 and supplementary Fig. 7 come from `make_figure.py` and
  `make_figure_profiles.py`.

## Run

```bash
python experiments/E29_projection_decomposition/run.py
python experiments/E29_projection_decomposition/view_risk.py
python experiments/E29_projection_decomposition/make_figure.py
python experiments/E29_projection_decomposition/make_figure_profiles.py
```

`E29_WORKERS` controls the process count (default 3); 30 jobs took about 1.5
minutes on the development machine.  `DATA_ROOT` is optional: without the raw
Changji data the frozen parameters in `experiments/common/field_params.csv`
are used.
