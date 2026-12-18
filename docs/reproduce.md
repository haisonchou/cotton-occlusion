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

The current paper, supplement, result tables, numbers and figures are included so readers can inspect every claim without rerunning the simulator:

- `paper/main.pdf` (6 pages) and `paper/supplementary.pdf` (21 pages, 7 figures, 50 tables)
- `results/tables/` — final tables, including the R6/R7/R8/R9 tables T45–T89
- `results/numbers.yaml` — number → value map with experiment, table and status; R6/R7/R8/R9 keys `e27.*`–`e33.*` plus `e32.direct.*`, `e32.tail.*`, `e32.interaction.*`, `e32.vchange.*`, `e32.repeat.*`, `e33.extra.*`, `e33.leaveout.*` and `e28.unclipped.*` are included
- `figures/paper/` (main figures), `figures/supplement/` (R6/R7/R8 supplement figures), `figures/extra/` (foundation analyses), `figures/archive/` (superseded images)

The public simulation code snapshot covers **E01–E26**, the foundation experiments: field calibration, camera-model curves, readout comparisons, image composition and uncertainty analyses. The additional R6/R7/R8/R9 analyses (E27–E33, plus R8/R9 diagnostics) are reported in the paper and supplement; their result tables and numeric entries are included here. The experiment/report archive is therefore the foundation provenance, not a complete standalone R9 simulator package.

## Inspect without raw data

Open the paper and supplement, then use:

```text
figures/paper/           main Fig. 1–2
figures/supplement/      supplementary visual gallery
results/tables/          final CSV tables (T03–T89)
results/numbers.yaml     numeric map
reports/en/              English one-pagers for E01–E26
```

For the current claim-to-evidence map, use [reviewer_guide.md](reviewer_guide.md). For any number, search `results/numbers.yaml` for its key, follow its `source`/`table`, and open the corresponding CSV.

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

Each `experiments/E*/README.md` gives the inputs, parameters, outputs and paper section. Approximate CPU costs of the largest foundation runs on the development machine:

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

`results/numbers.yaml` records value, experiment, table and status. For R9, the new entries cover the E32++ interaction, V-change/underestimation and repeated-split diagnostics (`e32.interaction.*`, `e32.vchange.*`, `e32.repeat.*`); R8 entries cover the E32 direct paired tests and tail diagnostics, E33+ eight-parameter/leave-out checks, and corrected register metadata; R7 entries refer to E32/E33, the label/scene audits and the T82 unclipped diagnostics; R6 entries refer to E27–E31. The corresponding CSV exports are under `results/tables/`. Where a number in the current paper is not present in the public code snapshot, the supplement and the table export are the point of verification.

## What is not included

- Raw UAV images, `CottonYield.csv`, agronomic tables and weather files (licence/redistribution restrictions).
- The LaTeX source of the anonymous paper (kept out of the anonymous mirror to avoid identity leakage). The compiled PDFs are in `paper/`.
- Intermediate rendering buffers and per-seed rasters (large, regenerable).
- A standalone runnable R6/R7/R8/R9 simulator package (E27–E33); the current public code snapshot covers E01–E26. See the paper and supplement for the R6/R7/R8/R9 analysis details and result tables.
