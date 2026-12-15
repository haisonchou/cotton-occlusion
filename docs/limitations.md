# Limitations and scope

This page lists what the paper does **not** establish, and where the caveats are documented.

## Simulation, not oblique field validation

- The main results are from a structural cotton canopy (`src/cotton/model.py`) rendered with two camera models: a 1.6 m / 45° close camera and a 20 m / ~3.8° narrow-FOV camera. This is not a real oblique UAV campaign.
- The local UAV images are 20 m nadir products only; they are used for a composition/provenance audit, not to validate the elevation dependence.
- The MARS multi-camera cotton dataset is cited but not analysed in this version. MMCBE was not used for the main results. See [data_availability.md](data_availability.md).

## Model structure

- One plant topology (`field`), one row geometry (2 rows × 7 plants), and one main plot layout are used for the main results. E18 varies the plot layout and finds a small effect, but no periodic boundary is implemented.
- Boll number, boll size, and axil position are fixed as functions of the structural parameters. The model predicts ~10 bolls/plant versus a harvest-quadrat mean of 8.3 (about 21% high); this is not varied in E24.
- Leaf angle and branch inclination are sampled from a distribution measured on only three plants (n=29 leaf / n=33 branch observations). E21 shows the resulting intervals; the small sample remains a limitation.
- The canopy has no wind, leaf motion, natural senescence, or pest/disease damage; organs appear at final size and bolls switch stage as a step function.
- A fixed thermal-time clock and fixed cultivar parameters are used; no field-level calibration transfer across sites or seasons is claimed.

## Readouts and metrics

- The pixel-share readout is `OB = V/T`, where `V` is the visible white share and `T` is the true white area share. It is a ratio, not an open-boll count.
- The oracle count is not uniformly unbiased: at 20/50/80% open, its nadir bias is +2.1/−2.1/−9.8 pp (10 seeds). The detector proxy is a hypothetical threshold model, not a trained detector.
- Only `T_count` is used as the count target in the revised analysis; other count definitions were examined but not made the main target.
- The image audit uses a fixed HSV rule set and a full-resolution tiled protocol; sensitivity to thresholds is reported in T35/T37, but different sensors, illumination, or calibrations could change the composition.

## Real-image composition

- The 30 September defoliation level in the simulator was chosen so that the model reaches the image green fraction; it is not an independent validation of that date.
- At 30 July, the model/image W/(W+G) ratio is about 3.4×; increasing leaf length to match green share overshoots and pushes the ratio below the image. This does not identify a single cause; boll number, white-class definition, and coverage all contribute.
- Only four plot-strip images exist for 30 September; the sample size is small.

## What would strengthen the evidence

Real oblique UAV imagery with a calibrated detector, a trained open/closed boll segmenter, and multi-site data remain future work. These are listed as backlog items, not claims of this paper.
