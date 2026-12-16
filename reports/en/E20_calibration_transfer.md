# E20 — Calibration transfer and threshold delays

**Question.** Does a nadir calibration `T_count = a + bV` transfer to other elevations and to the other camera?

**Setup.** Thermal-time grid 800–1300 °C·d (25 °C·d steps), 10 seeds, both cameras; fits at nadir and 45° along rows; transfer evaluated on E19 half-open grids and the joint sample. Threshold delays are computed for 40%/60% open-boll decisions.

**Key numbers.**

- Nadir fit R²: close 0.932, 20 m 0.726.
- Own-nadir transfer residual (pp) at nadir / 45° / 15°: close 2.3 / 94.0 / 179.3; 20 m −16.0 / 187.5 / 294.0.
- Calibrated 40%/60% threshold delays (days): close nadir +1.9 / +2.0, 20 m nadir +5.4 / +2.7; at 45° the thresholds trigger early (close −6.6 / −10.1, 20 m −8.0 / −13.1).

**Interpretation.** A nadir calibration is tied to the camera model and view; it produces large residuals at oblique elevations and changes the decision date. Reporting a single coefficient without camera geometry is not justified.

**Limitations.** The calibration is fitted on simulated thermal-time states and assumed camera models, not field scores. The underlying threshold-date calculation is a diagnostic.

**Verify.** [T25](../../results/tables/T25_calibration_transfer.csv), [T26](../../results/tables/T26_decision_delays.csv), [T39](../../results/tables/T39_calibration_fit.csv), [T40](../../results/tables/T40_calibration_joint.csv). Full report: [E20](../E20-calibration-transfer-delay.md). Extra figure: [E20 transfer](../../figures/extra/E20_calibration_transfer.webp).
