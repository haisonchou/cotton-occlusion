# Figures

All figures are self-rendered or self-drawn. No raw UAV image is redistributed. See [data availability](../docs/data_availability.md).

## Current paper figures (`figures/paper/`)

- `scene_boundary.webp` — **main Fig. 1** (R6): 2×14 / 2×80 far-camera views and visible open bolls, with locked-target and full-frame OB curves.
- `projection_occlusion.webp` — **main Fig. 2** (R6): 300-view projection–occlusion plane, colored by OB.
- `fig01_teaser.webp` — supplementary visibility teaser: the same canopy at nadir, 60° along rows and 60° across rows.
- `readout_masks.webp` — supplementary readout illustration from E04 (visible white area / visible boll count / detector threshold).
- `render_nadir.webp`, `render_oblique.webp` — retained render assets.

## Supplementary figures (`figures/supplement/`)

| File | Figure | Experiment |
|---|---|---|
| `e27_full.webp` | Full E27 grid (all five elevations, both cameras) | E27 |
| `e28_calibration.webp` | E28 geometry-model predictions and seven-model MAE/P95 | E28 |
| `e29_profiles.webp` | E29 projection/occlusion profiles at 50% stage | E29 |
| `site_map.webp` | Field location in Xinjiang | data provenance |
| `defoliation_sequence.webp` | Illustrative defoliation sequence | foundation check |

The 15-page supplement also contains the E27–E31 tables and the readout/uncertainty checks.

## Foundation extra figures (`figures/extra/`)

Generated from the released CSV tables.

| Figure | Experiment | Content |
|---|---|---|
| `E19_camera_curves.webp` | E19 | mean OB vs elevation for close and 20 m cameras |
| `E20_calibration_transfer.webp` | E20 | residual after a nadir calibration vs test elevation |
| `E21_leaf_angle.webp` | E21 | empirical vs scalar leaf-angle intervals |
| `E22_oracle.webp` | E22 | oracle count bias by stage and view |
| `E24_leaf_area.webp` | E24 | model white/green shares vs leaf-length scale |
| `E25_real_composition.webp` | E25 | real-image white/green composition by date |

These are foundation analyses; where an earlier summary differs from the current R6 paper, the paper and supplement are authoritative.

## Archive (`figures/archive/`)

- `results_panel_r5.webp` — the R5 composite main-result figure, superseded by the R6 scene-boundary and projection/occlusion figures. Retained for transparency.

## Hero / README assets

`docs/assets/hero_scene_boundary.webp` is the current R6 homepage hero: 2×14 and 2×80 plots, camera views and visible open-boll maps, with 10-seed full-frame OB labels. It is derived from the R6 E27 scene-boundary renders and figures. The older `docs/assets/archive/hero_same_canopy_r5.webp` is retained only as a historical asset.
