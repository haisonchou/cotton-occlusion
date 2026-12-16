# Reviewer guide

This page maps each main claim to an experiment, a report, a table, and a figure. All numbers are generated from `results/numbers.yaml` / `results/tables/`.

## The 60-second story

1. **The camera model changes both the magnitude and the best elevation.** The same structural canopy is rendered with a close-range 1.6 m / 45° camera and a 20 m / 3.8° narrow-FOV camera. Along rows, the elevation closest to unity is 45° for the close camera but 30° for the 20 m camera.
2. **A nadir calibration does not transfer.** Fitting `T_count = a + bV` at nadir leaves residual errors of tens to hundreds of percentage points at oblique elevations.
3. **Counting is not a free lunch.** Oracle counts are not uniformly unbiased, and detector recall alone does not determine the error: only a small subset of threshold settings meets a ±10 pp tolerance.
4. **Real images expose a composition mismatch.** The real UAV image audit shows that, at 30 July, the model/image W/(W+G) ratio is about 3.4×. Increasing leaf length to match green share overshoots and pushes the ratio below the image.
5. **Uncertainty is not small where it matters.** Empirical leaf/branch-angle resampling gives wide 5–95% intervals near the "best" views.

## Claim → evidence

| Claim | Experiment | English summary | Full report | Tables / figures |
|---|---|---|---|---|
| Camera height changes OB and the optimal elevation | E19 | [E19](../reports/en/E19_camera_model.md) | [E19 full](../reports/E19-camera-model-curves.md) | [T23](../results/tables/T23_camera_height_curve.csv), [T24](../results/tables/T24_camera_joint_quantiles.csv), [T38](../results/tables/T38_camera_stage_summary.csv), [extra figure](../figures/extra/E19_camera_curves.webp) |
| Nadir calibration transfer | E20 | [E20](../reports/en/E20_calibration_transfer.md) | [E20 full](../reports/E20-calibration-transfer-delay.md) | [T25](../results/tables/T25_calibration_transfer.csv), [T26](../results/tables/T26_decision_delays.csv), [T39](../results/tables/T39_calibration_fit.csv), [T40](../results/tables/T40_calibration_joint.csv), [extra figure](../figures/extra/E20_calibration_transfer.webp) |
| Detector recall and oracle bias | E22 | [E22](../reports/en/E22_detector_oracle.md) | [E22 full](../reports/E22-detector-recall-oracle.md) | [T28](../results/tables/T28_detector_recall_summary.csv), [T29](../results/tables/T29_oracle_decomposition_summary.csv), [T43](../results/tables/T43_required_recall.csv), [extra figure](../figures/extra/E22_oracle.webp) |
| Real image audit and composition | E25/E26 | [E25/E26](../reports/en/E25_real_image_audit.md) | [E25 full](../reports/E25-real-image-composition.md), [E26 full](../reports/E26-20m-orthophoto-check.md) | [T33](../results/tables/T33_uav_composition_per_image.csv)–[T37](../results/tables/T37_uav_resolution_sensitivity.csv), [T41](../results/tables/T41_camera_20m_check.csv), [extra figure](../figures/extra/E25_real_composition.webp) |
| Leaf-angle uncertainty | E21 | [E21](../reports/en/E21_leaf_angle.md) | [E21 full](../reports/E21-leaf-angle-distribution.md) | [T27](../results/tables/T27_leaf_angle_empirical.csv), [extra figure](../figures/extra/E21_leaf_angle.webp) |
| Parameterized correction across views/cameras | E23 | [E23](../reports/en/E23_regression.md) | [E23 full](../reports/E23-regression-transfer.md) | [T30](../results/tables/T30_regression_transfer.csv), [T42](../results/tables/T42_regression_fit_by_view.csv) |
| Leaf area cannot explain the 3.4× July gap | E24 | [E24](../reports/en/E24_leaf_area.md) | [E24 full](../reports/E24-leaf-area-matching.md) | [T31](../results/tables/T31_leaf_area_match.csv), [T44](../results/tables/T44_leaf_area_match_fit.csv), [extra figure](../figures/extra/E24_leaf_area.webp) |
| Plot-boundary / layout effect | E18 | [E18](../reports/en/E18_boundary.md) | [E18 full](../reports/E18-boundary-effect.md) | [T32](../results/tables/T32_boundary_seeds.csv) |
| Field calibration and data provenance | E01/E05 | [E01/E05](../reports/en/E01_field_calibration.md) | [E01 full](../reports/E01-field-calibration.md), [E05 full](../reports/E05-three-date-validation.md) | [T03](../results/tables/T03_three_date_validation.csv), [data notes](data_availability.md) |

## What to read first if you have 5 minutes

1. The paper PDF: [paper/main.pdf](../paper/main.pdf) (6 pages).
2. The single supplementary PDF: [paper/supplementary.pdf](../paper/supplementary.pdf) (9 pages).
3. This page and the main result panels in [figures/](../figures/).
4. For any number: open `results/numbers.yaml` and search for the key; each entry records the source experiment and table.

## Important limitations

The simulation is not a real oblique field validation. MARS is cited but not analysed; MMCBE was not used. The model has a fixed boll count, fixed boll size and axil position, and only three plants inform the leaf/branch-angle distributions. These issues are listed in [limitations.md](limitations.md) and in the paper's Discussion.
