# Experiment index

Each experiment directory contains a `run.py`, a `README.md`, and the small result files used by the paper. Raw field/UAV data are not included; set `HELIANG_ROOT` to rerun. All final tables are in `results/tables/`.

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

Key experiments for the main claims: **E19, E20, E21, E22, E23, E24, E25/E26, E18**. The reviewer guide maps them to tables and figures.

Run one experiment (with the dataset available):

```bash
export HELIANG_ROOT=/path/to/CSAMD-Database-v1.6
python experiments/E19_camera_model/run.py
```

See [docs/reproduce.md](../docs/reproduce.md) for runtimes and the lightweight checks that work without raw data.
