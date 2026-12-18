# Limitations and scope

This page lists what the paper does **not** establish, and where the caveats are
documented. It reflects the current revision (R10: public E27–E33 code, frozen
features and field parameters, data-free statistics, abstract conditions and
main-text exploratory diagnostics; R9 camera-distance definition, 15° cross-scale
failure, bootstrap scope, E32++ diagnostics and repeated-split robustness remain;
E34 is still deferred).

## Simulation, not oblique field validation

- The results come from a structural cotton canopy (`src/cotton/model.py`) rendered with two camera models: a 1.6 m / 45° close camera and a 20 m / ~3.8° narrow-FOV camera. The 20 m is the target-to-camera Euclidean distance, not flight altitude; the camera height relative to the target changes with elevation (5.2 m at 15°). There is no real oblique UAV campaign.
- The R6 locked-target experiment varies plot size and frame coverage; the **central 2×2 target** is a diagnostic, not a deployable camera readout. It shows how much of the readout is a property of the observation geometry rather than of the field.
- The real UAV images are 20 m nadir orthomosaics only. They support a composition/provenance audit, not the elevation or frame-coverage results.
- The MARS multi-camera cotton dataset is cited but not analysed; it has no open-boll ground truth in the form needed here. MMCBE was not used. See [data_availability.md](data_availability.md).

## Model structure

- One plant topology (`field`) and one row geometry (two rows, field-calibrated 2×7 reference) underpin the main results. E27 varies the wider grid (2×8 to 2×80 plants and 2/4/6 rows) while keeping the central 2×2 target fixed. E32 varies only 2×7 to 2×80 (not intermediate sizes); its scene-level labels include all 160 plants, including off-frame plants, so scene scale and frame coverage are coupled.
- Boll number, boll size and axil position are fixed as functions of the structural parameters. The model predicts about 10 bolls per plant versus a harvest-quadrat mean of 8.3 (about 21% high); this is not varied in E24.
- Leaf and branch inclinations are sampled from a distribution measured on only three plants (n = 29 leaf / n = 33 branch observations). E21 reports the resulting intervals; the small sample remains a limitation.
- The canopy has no wind, leaf motion, natural senescence, or pest/disease damage; organs appear at final size and bolls switch stage as a step function.
- A fixed thermal-time clock and fixed cultivar parameters are used; no field-level transfer across sites or seasons is claimed.

## Readouts, targets and calibration

- The pixel-share readout is `OB = V/T`, where `V` is the visible white share and `T` is the true white area share. It is a ratio, not an open-boll count.
- The calibration target is `T_count` (open bolls over all bolls), not `OB`. On the 2×7 reference, geometry conditioning reaches an MAE of about 11.1 pp, but its advantage is no longer evident at 2×80 without retraining; the per-canopy paired change in geometry−V-only is +3.17 pp (95% CI +2.69 to +3.60), and retraining on 2×80 still leaves 15.5 pp MAE. The stage names 20/50/80% are nominal; actual `T_count` varies by topping (0.286/0.714/1.000 at topping 12, 0.200/0.500/0.800 at 15, 0.182/0.455/0.727 at 18). Exploratory diagnostics (30 held-out base canopies, 2000 bootstrap resamples, seed 7) give a camera-configuration × elevation interaction of +17.82 pp (95% CI 14.62–20.83); at far 15° the visible share `V` falls from 0.167 to 0.051 and all 90 test views underestimate. These are post hoc group summaries, not pre-specified tests.
- All fitted models other than the linear baseline are clipped to [0, 1] before scoring; the main table's out-of-range column is therefore after clipping. Raw geometry OLS has 23/720 out-of-range predictions and 11.63 pp MAE, versus 11.13 pp after clipping (T82).
- E32's unchanged target `T_count` across scene sizes follows from all plants sharing the checkpoint opening fraction; it cannot validate heterogeneous canopy labels. It is a mechanism diagnostic, not a deployment label check.
- The E20 reference nadir calibration applied to unseen canopies has extreme residual error (170.8 pp unbounded, 34.8 pp after truncation). Raw calibration residuals from the older 2×7 analysis are not the current test metric.
- The oracle count is not uniformly unbiased (nadir mean bias +2.1 / −2.1 / −9.8 pp at 20 / 50 / 80% open). The detector proxy is a hypothetical threshold model, not a trained detector.
- E29 decomposes `OB` into projection and occlusion factors. A value near one can be cancellation between the factors, not evidence of an accurate readout.
- E31 found no reliable two-view gain; a second image is not a general solution under the tested design.
- E34 (occluder-type attribution for occluded open bolls) was not executed; E29 and E32 report projection/occlusion and scene-transfer readouts, not organ-class or outer-plant attribution. E32 changes outer occlusion, the visible plant set and frame coverage at once, so its degradation is a combined scene-extension effect. The repeated-split check uses five fixed 60/20/20 splits and keeps the frozen split as the primary analysis; it does not redo model selection. MARS is not analysed.

## Real-image composition

- The image audit uses a fixed RGB/HSV rule set and a full-resolution tiled protocol. The 30 September defoliation level in the simulator was chosen so that the model reaches the image green fraction; it is not an independent validation of that date.
- At 30 July the model/image `W/(W+G)` ratio is about 3.4×; increasing leaf length to match green share overshoots and pushes the ratio below the image. This does not identify a single cause; boll number, white-class definition and coverage all contribute.
- Only four plot-strip images exist for 30 September; the sample size is small. There are no raw overlapping frames, intrinsics or camera poses in the public dataset, so no real oblique view can be reconstructed.
- Date-level image `W/(W+G)` uses the ratio of mean white and mean green shares; T34 also reports the mean of per-image ratios. These aggregation conventions are not interchangeable.
- CSAMD-derived files are `All rights reserved`; this repository redistributes only derived statistics, self-rendered figures and videos. It does not redistribute raw UAV or field files.

## What would strengthen the evidence

Real oblique UAV imagery with a calibrated detector, a trained open/closed-boll segmenter, multi-site/multi-season data, and a wider set of canopy architectures remain future work. These are backlog items, not claims of the paper.
