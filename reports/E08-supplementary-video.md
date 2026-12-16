# E08 — Supplementary video

## Purpose
Generate a supplementary video of a 15-second growth sequence + camera sweep.

## Setup
12 fps, 960×540, 180 frames; Phase A accumulated temperature 250→1150 °C·d; Phase B elevation angle 90→15°.

## Results
Artifacts: `videos/01_growth_and_view_sweep.mp4`, `.gif`, and `.webp`; on-screen numbers are taken from the 840² instance ID buffer.

## Conclusion
The video is for demonstration only and does not contribute any numbers to the paper.

## Limitations
The frames show frame-by-frame growth, with no wind and no leaf motion; the mp4 is encoded with mp4v, which some browsers do not support.

## Reproduction and artifacts
Run `python experiments\E08_supplementary_video\run.py`.
