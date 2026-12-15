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
- The MARS multi-camera cotton dataset is cited but **not analysed** in this version. MMCBE was considered (biomass tables only) and **not used** for the main results.

To rerun the image audit or full simulator, point `HELIANG_ROOT` at a local copy of the dataset; see [reproduce.md](reproduce.md). The public repository does not contain the images or their paths.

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
- During double-blind review, this repository is mirrored through `anonymous.4open.science`; author identities and final citation details will be added after acceptance.

## What is in `results/`

- `results/tables/T*.csv`: final tables, one table per experiment output.
- `results/numbers.yaml`: canonical number → value mapping with source experiment, source table, and status.
- `reports/`: six-part reports for every experiment; `reports/en/` contains short English summaries for the reviewer-facing claims.

## How to cite (after publication)

The final citation, DOI, and author list will be added after acceptance. Until then, please cite the anonymised ICME 2027 submission.
