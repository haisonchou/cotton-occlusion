# E21 — Empirical leaf/branch-angle uncertainty

**Question.** How much does using the measured leaf-angle distribution, rather than a scalar ±15° perturbation, change the OB interval?

**Setup.** 100 canopies; leaf pitch and branch inclination resampled per leaf from the measured distributions (leaf n=29, branch n=33, three plants); other canopy parameters follow the E19 joint sample. Bootstrap 95% confidence intervals of the 5/50/95% quantiles (2000 resamples). Scalar ±15° is the E19 comparison.

**Key numbers (OB, 5–95%).**

| view | empirical | scalar ±15° |
|---|---|---|
| close 45° | 0.67–1.15 | 0.63–1.27 |
| close 90° | 0.09–0.96 | 0.09–1.06 |
| 20 m 30° | 0.78–1.14 | 0.92–1.30 |
| 20 m 45° | 0.65–1.14 | 0.61–1.24 |

**Interpretation.** Leaf-angle uncertainty is large near the "best" view. The empirical and scalar intervals differ; using a scalar ±15° perturbation is not equivalent to the measurement distribution.

**Limitations.** The angle data come from three plants; leaves are treated as independent draws; only five views were run; there is no real oblique validation.

**Verify.** [T27](../../results/tables/T27_leaf_angle_empirical.csv). Full report: [E21](../E21-leaf-angle-distribution.md). Extra figure: [E21 intervals](../../figures/extra/E21_leaf_angle.webp).
