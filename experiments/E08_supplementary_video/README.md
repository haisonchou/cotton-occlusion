# E08_supplementary_video

**Supplementary material video: growing degree day growth + camera position sweep**

## Purpose

Turn the two "static-image-only" processes in the paper into animations:

- **Phase A (12 s)**: A canopy grows on the growing degree day clock from t = 250 to 1150 °C·d (half of the bolls open).
  The left panel is the rendered image, the right panel shows "which open bolls the camera can actually see"; the footer gives t, number of open bolls, T, V, OB in real time.
  This segment directly demonstrates "growing degree day driving + the bias of the pixel-ratio method varies with phenology" (OB≈0.05 at early boll opening, OB=0.30 at half-open state).
- **Phase B (3 s)**: The canopy stays at t = 1150, and the camera position continuously tilts from 90° straight-down to 15° (along-row),
  with OB going from 0.30 to 1.51, i.e. the along-row curve of Fig. 4(a) in the main text.

## Inputs

- Raw data (`HELIANG_ROOT`) (same as E01, `HELIANG_ROOT` can be overridden), using only E01's field calibration parameters
- No random number changes, seed fixed, frame-by-frame identical when rerun on the same machine

## Outputs

| File | Description |
|---|---|
| `out/supp_video.gif` | Main file, 180 frames, 12 fps, 15 s, 960×540; playable in any environment |
| `out/supp_video.mp4` | Same content, mp4v encoding, smaller size, smoother playback (playable in VLC/WMP; browsers do not support mp4v) |
| `results/assets/growth_to_halfopen_poster.webp` | Still frame of the last frame (half-open canopy, straight-down view), usable as a figure caption illustration |

## Run

```powershell
python experiments\E08_supplementary_video\run.py          # full video, about 4 minutes
python experiments\E08_supplementary_video\run.py --test   # only 3 still frames to check layout
```

Panels are rendered at 840² and then 2×2 box-downsampled to 420², so the image is smooth; but every number in the footer comes from
the 840² instance ID buffer (same as the main text: numbers are computed on the original buffer, the image is only resampled for display).
The OB difference between 840² and the main text's 384² is < 0.005, consistent to two decimal places.

## Paper location

One sentence cited at the end of §3.2 in the main text; the "Supplementary video" section of the supplementary material PDF.

## Known "not photo-like" aspects (must be stated in the video description)

1. Organ sizes are step functions: leaves appear at their final size immediately, and the open-boll radius jumps from 17.5 mm to 37 mm,
   so the image is "frame-by-frame growth" rather than continuous deformation.
2. The model has no wind, no leaf motion, no natural senescence; when no organs appear / no bolls change stage, the image is completely static.
3. The camera position is relative to "55% of the current canopy height, distance 1.6 m", consistent with the main text, so the framing changes slightly with plant height during growth.

## Conventions

- Read-only raw data (`HELIANG_ROOT`); outputs written to this directory's `out/` and `results/assets/`;
- The video contains no author/institution information (usable for double-blind review).
