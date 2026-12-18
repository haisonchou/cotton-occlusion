# Reproduce / inspect

## Environment

- Python 3.10+ (tested with Python 3.12.7).
- Install dependencies:

```bash
python -m pip install -r requirements.txt
```

- No GPU is needed. The simulation is CPU-only.
- Raw field data and UAV images are **not** included; see
  [data_availability.md](data_availability.md).
- E01–E26 read the raw Changji dataset (`DATA_ROOT`).  E27–E33 can be run from
  the frozen features and frozen field parameters in this repository.

## What is in the repository

- `paper/main.pdf` (6 pages) and `paper/supplementary.pdf`
- `results/tables/` — final tables, including T45–T93
- `results/numbers.yaml` — number → value map with experiment, table and status
- `figures/` — paper, supplement and foundation figures
- `experiments/E01_*` … `experiments/E26_*` — foundation code, README and
  small outputs (raw data required for the field-calibration/image steps)
- `experiments/E27_*` … `experiments/E33_*` — code, README, frozen
  per-view features and small outputs (E30 is a scope statement in the
  supplement, with no new code)
- `experiments/common/field_params.csv` — frozen field-informed parameters
- `tools/reproduce_stats.py`, `tools/verify_key_numbers.py` — data-free
  statistical reproduction and key-number checks

## Inspect without raw data

Open the paper and supplement, then use:

```text
figures/paper/           main Fig. 1–2
figures/supplement/      supplementary visual gallery
results/tables/          final CSV tables (T03–T93)
results/numbers.yaml     numeric map
experiments/E27_scene_convergence/out/           frozen features for E27
experiments/E28_bounded_calibration/out/         frozen features for E28
experiments/E29_projection_decomposition/out/    frozen features for E29
experiments/E32_scene_calibration/out/           frozen features for E32
docs/frozen_features.md  field dictionary, row counts, split/seeds
```

For the claim-to-evidence map, use
[reviewer_guide.md](reviewer_guide.md).  For any number, search
`results/numbers.yaml` for its key, follow its `source`/`table`, and open the
corresponding CSV.

## Statistics without raw data (E27–E33)

The E28/E31/E32/E33 analyses and the E32-P pooled-scale control read the frozen CSVs and need no rendering:

```bash
python tools/reproduce_stats.py
python tools/verify_key_numbers.py
```

`reproduce_stats.py` runs, in order:
`E28 analyze.py` → `E33 run.py`/`run_extra.py` → `E31 run.py` →
`E32 analyze.py`/`direct_tests.py`/`interaction_diagnostics.py`/`repeated_splits.py`/`pooled_control.py`,
then calls `verify_key_numbers.py`.  It writes the analysis tables in place
under each experiment's `out/`; use `git diff` to confirm that the regenerated
values match the committed copies.  The statistics run in minutes; E28
`analyze.py` needs `scikit-learn` (listed in `requirements.txt`).

Tested on 2026-12-18 with Python 3.12.7: the base environment had numpy 1.26.4,
pandas 2.2.2 and scikit-learn 1.5.1; a clean venv with numpy 2.5.5, pandas
3.1.2 and scikit-learn 1.10.0 (full `requirements.txt`) passed all key-number
checks.  Regenerated tables can differ in the last floating-point digits across
these versions; the committed `out/` CSVs are the canonical copies and the
verification tolerances cover the differences. The recorded clean-environment run is in [repro_log.md](repro_log.md).

## Rendering without raw data (E27/E28/E29/E32)

The render entry points use `experiments/common/field_params.csv` when
`DATA_ROOT` is not set and `data/changji` is absent:

```bash
python experiments/E29_projection_decomposition/run.py   # ~1.5 min
python experiments/E28_bounded_calibration/run.py       # ~9 min, 4 workers
python experiments/E27_scene_convergence/run.py         # ~21 min, 3 workers
python experiments/E32_scene_calibration/run.py         # ~45 min, 8 workers
```

`E27_WORKERS`, `E28_WORKERS`, `E29_WORKERS`, `E32_WORKERS` and `E32_SAMPLES`
control parallelism/quick checks.  With frozen parameters, E28 and E29
reproduce their committed per-view CSV files exactly (verified 2026-12-18).
E32 also reads the E28 frozen features for the 150 base canopies.

## Full simulation (E01–E26)

Set the data root first. On Windows PowerShell:

```powershell
$env:DATA_ROOT = "D:\path\to\CSAMD-Database-v1.6"
```

On Linux/macOS:

```bash
export DATA_ROOT=/path/to/CSAMD-Database-v1.6
```

Then run experiments from the repository root, for example:

```bash
python experiments/E01_field_calibration/run.py
python experiments/E19_camera_model/run.py
python experiments/E21_leaf_angle_empirical/run.py
python experiments/E22_recall_oracle/run.py
python experiments/E25_uav_composition/run.py
```

Each `experiments/E*/README.md` gives the inputs, parameters, outputs and paper
section. Approximate CPU costs of the largest foundation runs on the development
machine:

| Experiment | Content | Approximate cost |
|---|---|---|
| E19 | 10 seeds × 4 headings × 6 elevations × 2 cameras | ~25 min |
| E20 | calibration fits/transfers, 800–1300 thermal-time grid | several minutes |
| E21 | 100 canopies, empirical leaf/branch angles, 5 views | ~5 min |
| E22 | detector threshold grid, 10 seeds, 6 views, 2 cameras | several minutes |
| E25 | full-resolution UAV image audit/composition | ~1 min |
| E18 | 10 seeds × 4 layouts × 2 cameras × 5 elevations | several minutes |
| E24 | leaf-scale 1–4×, 2 dates, 2 cameras | <1 min |

## Number provenance

`results/numbers.yaml` records value, experiment, table and status. It includes
entries for E27–E33, including the E32 direct/tail/interaction/V-change/
repeated-split keys, the E33 feature/leave-out keys and the E28 unclipped
diagnostics. `tools/verify_key_numbers.py` records the expected values and
tolerances.
The corresponding CSV exports are under `results/tables/`.

## What is not included

- Raw UAV images, `CottonYield.csv`, agronomic tables and weather files
  (licence/redistribution restrictions).
- The LaTeX source of the anonymous paper (kept out of the anonymous mirror to
  avoid identity leakage). The compiled PDFs are in `paper/`.
- Intermediate rendering buffers and per-seed rasters (large, regenerable).
- No standalone raw-data simulator package for E27–E33 is needed for the
  statistics; the render scripts are included and use the frozen field
  parameters when the raw dataset is absent.
