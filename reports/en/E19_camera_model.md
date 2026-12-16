# E19 — Camera-model curves

**Question.** Does the camera model change the magnitude of the openness readout and the elevation that appears best?

**Setup.** Reference canopy (topping 15, no defoliation, thermal time 1150 °C·d), 10 seeds, 4 headings, 6 elevations (15°–90°), two camera models: close 1.6 m / 45° FOV and 20 m / ~3.8° narrow FOV. A separate 100-sample joint perturbation set is in T24.

**Key numbers (10-seed means, along rows).**

| elevation | close OB | 20 m OB |
|---|---|---|
| 15° | 1.54 | 1.22 |
| 30° | 1.34 | 1.10 |
| 45° | 0.96 | 0.82 |
| 90° (nadir) | 0.33 | 0.07 |

The elevation closest to unity is 45° for the close camera and 30° for the 20 m camera. The 60° heading range is 0.60–0.77 for close and 0.51–1.01 for 20 m.

**Interpretation.** Camera geometry changes both the magnitude of OB and the optimal elevation; "45° is best" is a property of the close camera model. A 100-sample joint set gives 5–95% intervals of 0.63–1.27 (close 45°) and 0.62–1.24 (20 m 45°), so no single elevation is near unity across canopy perturbations.

**Limitations.** Two parameterised camera models, not real oblique imagery. See the full report and [limitations](../../docs/limitations.md).

**Verify.** [T23](../../results/tables/T23_camera_height_curve.csv), [T24](../../results/tables/T24_camera_joint_quantiles.csv), [T38](../../results/tables/T38_camera_stage_summary.csv). Full report: [E19](../E19-camera-model-curves.md). Extra figure: [E19 camera curves](../../figures/extra/E19_camera_curves.webp).
