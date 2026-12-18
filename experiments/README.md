# Experiment index

Each experiment directory contains a `run.py`, a `README.md`, and the small result files used by the paper. Raw field/UAV data are not included. E01–E26 read `DATA_ROOT`; E27–E33 run from the frozen features and frozen field parameters shipped here. All final tables are in `results/tables/`.

> **Current public snapshot.** This code snapshot covers E01–E33 (E30 is the real-data scope statement in the supplement, with no new code). E27–E33 include the label/scene audits, E32 scene-scale transfer with direct paired tests and tail diagnostics, E33 feature ablation/leave-out checks, and the E32 interaction/V-change/repeated-split diagnostics plus the pooled-scale control. Frozen per-view features and the field parameters are under the experiment `out/` directories and `experiments/common/`; the statistics can be rerun with `python tools/reproduce_stats.py`. See the [paper](../paper/main.pdf) and [supplement](../paper/supplementary.pdf) for claims, and `results/tables/` for T45–T93.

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
| E27 | Scene-boundary convergence with a locked central target |
| E28 | Bounded cross-view calibration and grouped splits |
| E29 | Projection × occlusion decomposition |
| E30 | Real-data scope statement (in the supplement; no new code) |
| E31 | Two-image acquisition decisions |
| E32 | Scene-scale calibration transfer (2×7→2×80; includes large→small) |
| E33 | Geometry feature ablation and leave-one-view diagnostics |

Foundation experiments most relevant to the current paper: **E01/E05** (calibration/data), **E18** (boundary), and **E19–E26** (camera model, calibration transfer, uncertainty, readout and real-image composition). The current claims use E27–E33 and the associated diagnostics, documented in the paper/supplement. The reviewer guide maps both layers.

Run an experiment with the dataset available:

```bash
export DATA_ROOT=/path/to/CSAMD-Database-v1.6
python experiments/E19_camera_model/run.py
```

The E27–E33 render experiments use `experiments/common/field_params.csv` when the raw data are absent; the statistics need no raw data:

```bash
python experiments/E27_scene_convergence/run.py
python tools/reproduce_stats.py
```

See [docs/reproduce.md](../docs/reproduce.md) for runtimes and the lightweight checks that work without raw data.
