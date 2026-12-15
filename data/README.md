# Data

Raw field data and UAV images are **not** included in this repository. This folder contains the field dictionary; the original data must be obtained from the published dataset.

## Source

L. He, R. Xu, Y. Liu, et al., "Comprehensive climate, soil, and management dataset for cotton irrigation in Xinjiang, China," *Scientific Data*, 2026, doi:[10.1038/s41597-026-08656-4](https://doi.org/10.1038/s41597-026-08656-4).

- Dataset files: `All rights reserved` (© 2024 AuroraLab).
- The dataset contains 22 treatments / 66 quadrats, agronomic measurements, weather, and UAV imagery from 2024-06-30, 2024-07-30 and 2024-09-30.
- We use `CottonYield.csv`, `Agronomic/Agronomic.csv`, `Agronomic/Morphological.csv`, `Weather/Weather.csv` and the visible UAV images.
- The MARS dataset is cited but not analysed; MMCBE was not used for the main results.

## Local layout

Set `HELIANG_ROOT` to the dataset root (the folder containing `CottonYield.csv`). The code defaults to `data/heliang` relative to the repository; the raw data are not shipped.

```text
$HELIANG_ROOT/
├── CottonYield.csv
├── Agronomic/Agronomic.csv
├── Agronomic/Morphological.csv
├── Weather/Weather.csv
└── Visible&MultiSpecPhotos/
```

## Fields

See [schema/fields.md](schema/fields.md) for the column dictionary. The image protocol and the list of 20 visible images are in [docs/data_availability.md](../docs/data_availability.md) and the [supplementary PDF](../paper/supplementary.pdf).

## Licence and redistribution

No raw UAV image or field data file is redistributed here. Derived tables, figures and videos are provided for research use with the paper and the original dataset citation. See [docs/data_availability.md](../docs/data_availability.md).
