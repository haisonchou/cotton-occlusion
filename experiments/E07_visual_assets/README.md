# E07_visual_assets

**3D visual assets (multimedia attributes for ICME)**

## Purpose
Every render saves both images and CSV, not just CSV. The paper's argument is itself visual:
what the camera can see and what it cannot see.

## Outputs
The public repository keeps the curated display figures under `figures/`; the scripts below regenerate the underlying R5 image assets.

| File | Content |
|---|---|
| `figures/paper/fig01_teaser.webp` | Three camera positions × two rows (top: render; bottom: visible open-boll mask + OB) |
| `figures/paper/readout_masks.webp` | Readout illustration from E04 |
| `figures/paper/render_nadir.webp`, `render_oblique.webp` | Retained render assets |
| `figures/archive/results_panel_r5.webp` | R5 composite main-result figure (superseded; archived) |
| `docs/assets/hero_scene_boundary.webp` | Current R6 homepage hero (derived from E27 renders) |
| `docs/assets/archive/hero_same_canopy_r5.webp` | R5 hero (superseded; archived) |

The R6 main figures (`scene_boundary.webp`, `projection_occlusion.webp`) and supplement figures are produced by the R6 analysis scripts; their results are documented in the paper and supplement. The archived R5 hero is reproduced by `archive/make_public_hero_r5.py`.

## Run
```powershell
python experiments\E07_visual_assets\run.py
python experiments\E07_visual_assets\make_fig_sweep3.py
python experiments\E07_visual_assets\make_site_locator.py
```

## Notes
- Rendering uses 512², with the depth buffer for Lambert pseudo-lighting (`depth_shading`), which looks more 3D than flat color blocks;
- The camera geometry is exactly the same as in E03 (distance 1.6 m, 45° field of view), so the OB in the figures matches the numbers in the tables;
- Parameters use the measured topology (E01's `topology="field"`).
