# E01/E05 — Field calibration and three-date validation

**Question.** Where do the canopy parameters and three-date image checks come from?

**Setup.** Field data: 22 treatments / 66 quadrats; agronomic measurements on 50 plants; morphological measurements on 3 plants; weather for thermal time. The reference canopy is calibrated to these measurements. E05 compares the model's white/green composition to the real image dates (audit/recompute in E25).

**Key numbers.**

- Field data: 22 treatments, 66 quadrats, 50 agronomic plants, 3 morphological plants.
- Model bolls/plant ≈ 10.0 vs harvest-quadrat mean 8.3 (about 21% high); this is a prediction, not a forced match.
- E05 three-date composition check uses the 14 plot-strip images; the new E25 protocol replaces the earlier hard-coded image shares.

**Interpretation.** The field data set the structural canopy scale; the model is not tuned to reproduce the image white share, which is why the composition audit is informative.

**Limitations.** The boll count is about 21% high; the leaf-angle sample is three plants; the model has fixed boll number/size/axil position. Raw field data are not redistributed.

**Verify.** [T03](../../results/tables/T03_three_date_validation.csv), [data notes](../../docs/data_availability.md). Full reports: [E01](../E01-field-calibration.md), [E05](../E05-three-date-validation.md). Field image audit: [E25](../E25-real-image-composition.md).
