# Experiment index

Each experiment directory contains a `run.py`, a `README.md`, and the small result files used by the paper. Raw field/UAV data are not included; set `DATA_ROOT` to rerun. All final tables are in `results/tables/`.

> **Current revision.** This public code snapshot covers E01–E26, the foundation experiments. The R6/R7 revisions add E27–E33 (locked-target scene boundary, bounded calibration, label/scene audits, E32 scene-controlled calibration transfer, E33 geometry ablation, projection/occlusion decomposition, real-data scope, two-image acquisition); those analyses are documented in the [paper](../paper/main.pdf) and [supplement](../paper/supplementary.pdf), with result tables T45–T82 in `results/tables/`.

| ID | Question / content |
|---|---|
| E01 | Calibrate canopy parameters from the Changji field data |
| E02 | Parameter sensitivity (±20% etc.) |
| E03 | Bias surface over density, defoliation, topping, and camera |
| E04 | Compare area / count / detector readouts |
| E05 | Three-date image validation (updated by E25) |
| E06 | Render-resolution convergence |
| E07 | Visual assets and the public hero image |
| E08 | 15 s growth and elevation-sweep video |
| E09 | Unify the count target (`T_count`) |
| E10 | Seed intervals at the reference configuration |
| E11 | Joint Latin-hypercube sensitivity (60 samples) |
| E12 | Density and topping sensitivity |
| E13 | Opening stages and harvest-decision conversion |
| E14 | Camera-height sweep (early version) |
| E15 | Leaf-transparent counterfactual |
| E16 | Boll-height distribution / visibility |
| E17 | OB regression (single-view) |
| E18 | Plot-boundary and layout effect (10 seeds, close/far) |
| E19 | Close vs 20 m camera-model curves, joint sample, stages |
| E20 | Nadir calibration transfer and threshold delays |
| E21 | Empirical leaf/branch-angle uncertainty |
| E22 | Detector recall grid and oracle-count decomposition |
| E23 | Parameterized OB regression across views/cameras |
| E24 | Leaf-area matching against image green share |
| E25 | Full-resolution UAV image audit and composition recomputation |
| E26 | 20 m orthophoto/nadir camera-model check |

Foundation experiments most relevant to the current paper: **E01/E05** (calibration/data), **E18** (boundary), and **E19–E26** (camera model, calibration transfer, uncertainty, readout and real-image composition). The current R7 claims are E27–E33, documented in the paper/supplement. The reviewer guide maps both layers.

Run one experiment (with the dataset available):

```bash
export DATA_ROOT=/path/to/CSAMD-Database-v1.6
python experiments/E19_camera_model/run.py
```

See [docs/reproduce.md](../docs/reproduce.md) for runtimes and the lightweight checks that work without raw data.
