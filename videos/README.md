# Videos

Videos are illustrative and not required to reproduce any paper result.

| File | Content | Length | Source |
|---|---|---|---|
| `01_growth_and_view_sweep.webp` | Animated WebP: canopy growth at nadir, then elevation sweep 90°→15° along rows; prints t, open bolls, V, T, OB | 15 s | `experiments/E08_supplementary_video` |
| `posters/01_growth_and_view_sweep.webp` | Poster frame | — | derived from the animation |

The original MP4/GIF files exist in the internal package; the animated WebP is the in-repository video preview.

Planned (camera-model, calibration-transfer, and composition) videos are described in the repository plan and will be added for the submission if time permits. To regenerate the existing video:

```bash
python experiments/E08_supplementary_video/run.py
```

The video uses no raw UAV images; it is a self-rendered simulation.
