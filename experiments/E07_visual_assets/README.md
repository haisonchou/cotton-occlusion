# E07_visual_assets

**3D visual assets (multimedia attributes for ICME)**

## Purpose
Every render saves both images and CSV, not just CSV. The paper's argument is itself visual:
what the camera can see and what it cannot see.

## Outputs
| File | Content |
|---|---|
| `results/figures/fig01_teaser.webp` | Three camera positions × two rows (top: render; bottom: visible open-bell mask + OB) |
| `results/figures/fig02_site_locator.webp` | Xinjiang location map (Fig. 2, Natural Earth boundaries) |
| `results/figures/fig02_sweep3.webp` | Compact version of the reference canopy at 90°/60°/15° three pitch angles (Fig. 3) |
| `results/assets/defoliation_sequence.webp` | Top-down sequence of defoliation 0/0.3/0.6/0.9 |
| `results/assets/organ_id_map.webp` | Organ instance ID map (source of visibility labels) |
| `results/assets/orbit_nadir.gif` | 24-frame orbit around the canopy (for supplementary material/demo) |
| `results/assets/teaser_*_rgb.webp` / `_vis.webp` | Individual high-resolution panels |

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
