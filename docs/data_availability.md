# Data availability, provenance, and licences

## Field / UAV data

The field campaign is the Changji cotton dataset:

- L. He, R. Xu, Y. Liu, et al., "Comprehensive climate, soil, and management dataset for cotton irrigation in Xinjiang, China," *Scientific Data*, 2026. doi:[10.1038/s41597-026-08656-4](https://doi.org/10.1038/s41597-026-08656-4).
- Dataset files: `All rights reserved` (© 2024 AuroraLab). The data are **not redistributed** in this repository. This repository contains only derived statistics, self-rendered figures, and videos generated from the simulator.
- We use:
  - `CottonYield.csv`: 22 treatments / 66 quadrats; open-boll fraction `T_count`, plant density, bolls per plant.
  - `Agronomic/Agronomic.csv`: plant height, leaf count, fruit-branch count, boll counts (50 plants, two dates).
  - `Agronomic/Morphological.csv`: internode length, leaf/branch inclination (3 plants).
  - `Weather/Weather.csv`: daily temperature for thermal time.
  - `Visible&MultiSpecPhotos/`: visible UAV images on 30 June, 30 July and 30 September 2024.
- The MARS multi-camera cotton dataset is cited but **not analysed**: it has six synchronized cameras, but no open-boll ground truth in the required form. MMCBE was considered (biomass tables only) and **not used** for the main results. The R6/R7/R8/R9/R10 revisions (E27–E33 plus the diagnostics) add no new raw field or UAV data; R9/R10 reuse the existing E32 per-view predictions; E30 documents the real-data scope used here. The E27–E33 simulations are generated from the field-informed canopy model and the camera configurations described in the paper.

To rerun the image audit or full simulator, point `DATA_ROOT` at a local copy of the dataset; see [reproduce.md](reproduce.md). The public repository does not contain the images or their paths.

## Frozen simulation features and field parameters

- `experiments/E27_*/out/convergence_raw.csv` (2,100 rows),
  `experiments/E28_*/out/calibration_data.csv` (3,600 rows, plus `splits.csv`),
  `experiments/E29_*/out/decomposition_raw.csv` (300 rows) and
  `experiments/E32_*/out/calibration_data.csv` (7,200 rows) are derived
  simulation outputs released for statistical reproduction. No raw field or UAV
  records are included.
- `experiments/common/field_params.csv` freezes the eight field-informed scalar
  parameters consumed by `field_params()` (density, nodes, internode length,
  leaf/branch inclination, blade width, bolls per plant, plant height). These
  are derived statistics obtained with the E01 definitions; they are not a
  redistribution of the raw dataset.
- `docs/frozen_features.md` gives the field dictionary, row counts, split and
  seed details. `tools/reproduce_stats.py` and `tools/verify_key_numbers.py`
  recompute and check the reported statistics without raw data.

## Image protocol (for the provenance audit)

- Primary set: 14 plot-strip visible images (5 on 30 June, 5 on 30 July, 4 on 30 September; `Cotton3Dt.webp` is absent from the archive).
- Additional 6 Z-block visible images on 30 July are reported separately; 108 single-band images and 6 Z-MultiSpec images are not used for RGB composition.
- Full-resolution, tiled processing (not downsampled); alpha mask `alpha > 127`.
- White: `V >= 0.55`, `S <= 0.10` in HSV.
- Green: `G > 1.10 R`, `G > 1.10 B`, `G >= 0.20`.
- `W/(W+G)` is computed from the two shares; the denominator is the visible crop/non-soil area in the frame. The source CSV uses `RedEdge`/`Rededge` variants and different Z names; the audit table in the supplement records them.
- The 20-image file list and naming audit are in the [supplementary PDF](../paper/supplementary.pdf) and `results/tables/T33`–`T37`.

## Derived data and code licences

- Code in this repository: MIT licence (see [LICENSE](../LICENSE)).
- Derived tables, self-rendered figures, and videos: released for research use; cite the paper and the field dataset above.
- No raw field or UAV data are redistributed. If you need the raw data, obtain it from the original dataset and follow its licence.
- During double-blind review, this repository is presented anonymously; author identities and final citation details will be added after acceptance.

## What is in `results/`

- `results/tables/T*.csv`: final tables, one table per experiment output; the current snapshot includes the R6–R10 tables T45–T89.
- `results/numbers.yaml`: canonical number → value mapping with source experiment, source table, and status; R6/R7/R8/R9/R10 keys `e27.*`–`e33.*` plus `e32.direct.*`, `e32.tail.*`, `e32.interaction.*`, `e32.vchange.*`, `e32.repeat.*`, `e33.extra.*`, `e33.leaveout.*` and `e28.unclipped.*` are included. R10 adds the frozen per-view features and verify tool, not new numeric keys.
- `reports/`: full reports for E01–E26; `reports/en/` contains short English summaries; each E27–E33 experiment has a README with design, outputs and run commands. The current R10 claims are documented in the paper, supplement and result tables listed above.

## How to cite (after publication)

The final citation, DOI, and author list will be added after acceptance. Until then, please cite the anonymised ICME 2027 submission.
