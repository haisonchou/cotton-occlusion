# Reproduce / inspect

## Environment

- Python 3.10+ (tested with Python 3.12).
- Install dependencies:

```bash
python -m pip install -r requirements.txt
```

- No GPU is needed. The simulation is CPU-only.
- Raw field data and UAV images are **not** included; see [data_availability.md](data_availability.md). Set `DATA_ROOT` to the dataset location.

## What is in the repository

The final tables, `results/numbers.yaml`, English reports, figures, and videos are included, so readers can inspect every claim without rerunning the simulator. The camera-model hero and full result panels can be regenerated with the experiment scripts and the Changji dataset:

```bash
# only if the Changji dataset is available locally
$env:DATA_ROOT = "path/to/CSAMD-Database-v1.6"
python experiments/E07_visual_assets/make_public_hero.py
```

## Full simulation pipeline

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

Each `experiments/E*/README.md` gives the inputs, parameters, outputs, and paper section. The approximate CPU cost of the largest runs on the development machine was:

| experiment | content | approximate cost |
|---|---|---|
| E19 | 10 seeds × 4 headings × 6 elevations × 2 cameras | ~25 min |
| E20 | calibration fits/transfers, 800–1300 thermal-time grid | several minutes |
| E21 | 100 canopies, empirical leaf/branch angles, 5 views | ~5 min |
| E22 | detector threshold grid, 10 seeds, 6 views, 2 cameras | several minutes |
| E25 | full-resolution UAV image audit/composition | ~1 min |
| E18 | 10 seeds × 4 layouts × 2 cameras × 5 elevations | several minutes |
| E24 | leaf-scale 1–4×, 2 dates, 2 cameras | <1 min |

## Number provenance

The public repository includes `results/tables/T*.csv` and `results/numbers.yaml`. Every value in `numbers.yaml` records its source experiment, table, and status. The internal build/check scripts are not part of this review snapshot; the released tables and the English reports are sufficient to inspect the numbers.

## What is not included

- Raw UAV images, `CottonYield.csv`, agronomic tables, and weather files (licence/redistribution restrictions).
- The LaTeX source of the anonymous paper (kept out of the anonymous mirror to avoid identity leakage). The compiled PDFs are in `paper/`.
- Intermediate rendering buffers and per-seed rasters (large, regenerable).

## Checks before relying on a number

1. Open `results/numbers.yaml` and find the key.
2. Follow its `source` and `table` fields to `results/tables/T*.csv`.
3. Open the report named in the table's `reports/` entry.
4. For a claim, use the [reviewer guide](reviewer_guide.md).
