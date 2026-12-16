# E23 — Parameterized OB regression across views/cameras

**Question.** Can a regression using canopy parameters correct OB across elevations and cameras?

**Setup.** E19 100-sample joint set; features: leaf scale, internode scale, leaf pitch, branch angle, topping, LAI; linear regression; 12 camera/view combinations; within-view fits and cross-view/cross-camera transfer.

**Key numbers.**

- Within-view R²: **0.43–0.90**.
- Of 44 cross-view/cross-camera transfer pairs, **7** have positive test R²; the best is **0.77** (20 m 45° → close 45°).
- Examples: close 45° → 20 m 45° R² = 0.70; close nadir → close 45° R² = −3.74.

**Interpretation.** A parameterized correction can work within a view if the canopy parameters are measured, but it does not transfer across view/camera combinations. The features are model parameters, not RGB measurements; this is a diagnostic, not a deployable RGB regressor. Image-feature calibration (V→T_count) is tested separately in E20 and also fails to transfer.

**Limitations.** n=100, linear model, restricted parameter ranges, no field detector.

**Verify.** [T30](../../results/tables/T30_regression_transfer.csv), [T42](../../results/tables/T42_regression_fit_by_view.csv). Full report: [E23](../E23-regression-transfer.md).
