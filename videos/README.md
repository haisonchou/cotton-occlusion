# Videos

Videos are illustrative and not required to reproduce any paper result.

| File | Content | Length | Source |
|---|---|---|---|
| `01_growth_and_view_sweep.mp4` | Canopy growth at nadir, then elevation sweep 90°→15° along rows; prints t, open bolls, V, T, OB | 15 s | `experiments/E08_supplementary_video` |
| `01_growth_and_view_sweep.gif` | Same animation as GIF | 15 s | same |
| `01_growth_and_view_sweep.webp` | Same animation as animated WebP | 15 s | same |
| `posters/01_growth_and_view_sweep.webp` | Poster frame | — | same |
| `posters/01_growth_storyboard.webp` | Seven sampled frames | — | same |

The animation is illustrative and no paper result depends on it.

Planned (camera-model, calibration-transfer, and composition) videos are described in the repository plan and will be added for the submission if time permits. To regenerate the existing video:

```bash
python experiments/E08_supplementary_video/run.py
```

The video uses no raw UAV images; it is a self-rendered simulation.
