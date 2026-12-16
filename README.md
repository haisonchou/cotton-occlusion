<div align="center">

# What the Camera Cannot See

### How Acquisition Geometry and Canopy Management Bias Image-Based Cotton Boll-Openness Estimation

**ICME 2027 submission**

[Paper PDF](paper/main.pdf) · [Supplementary PDF](paper/supplementary.pdf) · [Videos](videos/) · [Experiments](experiments/) · [Reports](reports/) · [Reviewer guide](docs/reviewer_guide.md)

</div>

![Same canopy, same bolls, different camera.](docs/assets/hero_same_canopy.webp)

*Same canopy, same bolls, different camera. Example (seed 0) reference canopy. OB is the visible white-area share divided by the canopy's true white-area share.*

> **A boll counts as open only if the camera can see it.** We build a controlled structural cotton canopy, render it with close-range and 20 m narrow-FOV camera models, and measure how the same ground truth turns into different openness readings. The camera model changes both the magnitude of the readout and the elevation that looks "best".

## At a glance

1. **The camera changes the answer.** With 10-seed mean curves, pixel-share openness is `0.33` at 1.6 m nadir and `0.07` at 20 m nadir. Along rows, the elevation closest to unity moves from **45°** (close) to **30°** (20 m): at 45° the value is `0.96` (close) versus `0.82` (20 m).
2. **Nadir calibration is not portable.** After fitting `T_count = a + bV` at nadir, the residual at 45° is **94.0 pp** (close) and **187.5 pp** (20 m). Delaying harvest to 40%/60% open shifts the threshold date by +1.9/+2.0 days (close nadir) and +5.4/+2.7 days (20 m nadir), but triggers early at 45°.
3. **Counting is not a free lunch.** Oracle count bias at 20/50/80% open is **+2.1/−2.1/−9.8 pp** at nadir, so the oracle is not uniformly unbiased. At close nadir only **3 of 45** detector threshold settings remain within ±10 pp; at 20 m nadir none do.
4. **Real images test composition, not just white pixels.** A full-resolution audit of 14 plot-strip images gives white/green shares of `0.005/0.880`, `0.022/0.327`, and `0.218/0.005` on 30 June, 30 July, and 30 September. At 30 July the model/image W/(W+G) ratio is about **3.4×**; matching green share by leaf length alone overshoots and pushes the ratio below the image.
5. **Uncertainty is large near the "best" view.** Per-leaf resampling from the measured leaf/branch-angle distributions (n = 29 / 33) gives 5–95% intervals of **0.67–1.15** at close 45° and **0.78–1.14** at 20 m 30°; scalar ±15° perturbations give wider intervals.

**Why trust the numbers?** Every pixel in a render is an organ ID, so visible white area and true white area are computed exactly rather than estimated from segmentation; 10 seeds, 384² resolution, and a convergence check are reported. The simulation is not a substitute for real oblique imagery — see [Limitations](docs/limitations.md).

## Quick links

| If you want to check... | Start here |
|---|---|
| 60-second claim → evidence map | [Reviewer guide](docs/reviewer_guide.md) |
| What each experiment does | [Experiment index](experiments/README.md) |
| Reports (English one-pagers first) | [Reports](reports/) |
| Reproduce / inspect | [Reproduce](docs/reproduce.md) |
| Data sources and restrictions | [Data & licenses](docs/data_availability.md) |
| What this study does **not** establish | [Limitations](docs/limitations.md) |

## Visual tour

![Main result panels](figures/paper/results_panel.webp)

*Main result panels: (a) close/far camera curves, (b) harvest-aid defoliation, (c) residual after a nadir calibration, (d) modelled versus image composition.*

![One frame, three readouts](figures/paper/readout_masks.webp)

*One frame, three readouts (supplement Fig. 1; [E04 report](reports/E04-readout-comparison.md)): (a) visible white pixels only; (b) every visible boll counts once, with open bolls in orange; (c) a detector discards bolls with visible fraction below 20% or unoccluded projected area below 80 px², keeping 17 of 140 bolls. For this 60° along-row frame the three readouts are 0.54, 0.98, and 1.29; at nadir they are 0.30, 1.07, and 1.33.*

![Same canopy at three camera elevations](figures/paper/fig01_teaser.webp)

*Visibility changes with camera elevation and heading: RGB (top) and the open bolls the camera can actually see (bottom).*

More figures: [camera-model curves](figures/extra/E19_camera_curves.webp) · [calibration transfer](figures/extra/E20_calibration_transfer.webp) · [real-image composition](figures/extra/E25_real_composition.webp) · [leaf-angle intervals](figures/extra/E21_leaf_angle.webp) · [oracle bias](figures/extra/E22_oracle.webp) · [leaf-area matching](figures/extra/E24_leaf_area.webp). Each figure is linked from the relevant report and [figures/README.md](figures/README.md).

## Videos

[![Canopy growth and elevation sweep](videos/01_growth_and_view_sweep.gif)](videos/01_growth_and_view_sweep.mp4)

*15-second growth and elevation sweep: one canopy from thermal time 250 to 1150 °C·d at nadir, then elevations 90°→15° along rows. [MP4](videos/01_growth_and_view_sweep.mp4) · [GIF preview](videos/01_growth_and_view_sweep.gif) · [Animated WebP](videos/01_growth_and_view_sweep.webp) · [Video notes](videos/README.md)*

Additional camera-model, calibration-transfer, and composition videos are planned in [videos/README.md](videos/README.md). Videos are illustrative; none of the paper's results depends on them.

## Reviewer quick map

| Question | Experiment | Report | Table / figure |
|---|---|---|---|
| Does the camera height change OB and the best elevation? | E19 | [E19](reports/en/E19_camera_model.md) | T23, T24, T38 |
| Does a nadir calibration transfer to other elevations/cameras? | E20 | [E20](reports/en/E20_calibration_transfer.md) | T25, T26, T39, T40 |
| Is oracle counting unbiased? Is detector recall enough? | E22 | [E22](reports/en/E22_detector_oracle.md) | T28, T29, T43 |
| Do real UAV images support the simulation? | E25/E26 | [E25/E26](reports/en/E25_real_image_audit.md) | T33–T37, T41 |
| How much does leaf-angle uncertainty matter? | E21 | [E21](reports/en/E21_leaf_angle.md) | T27 |
| Can a parameterized correction transfer across views? | E23 | [E23](reports/en/E23_regression.md) | T30, T42 |
| Does leaf area alone explain the July composition gap? | E24 | [E24](reports/en/E24_leaf_area.md) | T31, T44 |
| How large is the plot-boundary effect? | E18 | [E18](reports/en/E18_boundary.md) | T32 |
| Where do the field parameters and image dates come from? | E01/E05 | [E01/E05](reports/en/E01_field_calibration.md) | T03, [data notes](docs/data_availability.md) |

## What is in this repository

```text
paper/            anonymous paper PDF + single supplementary PDF
figures/          paper figures and additional figures not in the paper
videos/           canopy / camera / calibration videos and previews
reports/          full experiment reports + English one-page summaries
experiments/      E01–E26: run.py, README, small result tables
results/tables/   all final CSV tables (T03–T44)
results/numbers.yaml   single source of truth for every number in the paper
src/              structural cotton model, renderer, readout metrics
docs/             reviewer guide, reproduction, data/licences, limitations
```

## Reproduce / inspect

```bash
python -m pip install -r requirements.txt
```

Full simulation runs need the public Changji dataset (not redistributed here); see [docs/reproduce.md](docs/reproduce.md) for `DATA_ROOT`, experiment commands, and runtimes.

## Data, licences, and scope

- Raw UAV images and field data are **not** redistributed. Derived tables, self-rendered figures, and videos generated from the model are included.
- Field data: He et al., *Scientific Data* (2026), doi:[10.1038/s41597-026-08656-4](https://doi.org/10.1038/s41597-026-08656-4); dataset files are `All rights reserved`. The MARS dataset is cited but not analysed; MMCBE was not used.
- Code: see [LICENSE](LICENSE). During review the repository is anonymised; author information and final citation will be added after acceptance.
- Scope: synthetic canopies plus a real-image composition audit; no real oblique validation, no trained detector, and no universal calibration is claimed. See [Limitations](docs/limitations.md).

---

*This repository is an anonymised ICME 2027 submission. Please cite the paper when it becomes available.*
