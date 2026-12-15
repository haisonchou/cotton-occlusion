# Videos

Videos are illustrative and not required to reproduce any paper result.

| File | Content | Length | Source |
|---|---|---|---|
| `posters/01_growth_and_view_sweep.webp` | Poster frame | — | `experiments/E08_supplementary_video` |
| `posters/01_growth_storyboard.webp` | Seven sampled frames of the 15 s growth/elevation sweep | — | same |

The full 15 s animation (15 s, 960×540, 180 frames) and its internal WebP/MP4/GIF variants are in the submission media package; this repository shows the storyboard and poster. The animation is illustrative and no paper result depends on it.

Planned (camera-model, calibration-transfer, and composition) videos are described in the repository plan and will be added for the submission if time permits. To regenerate the existing video:

```bash
python experiments/E08_supplementary_video/run.py
```

The video uses no raw UAV images; it is a self-rendered simulation.
