# E18 — Plot-boundary / layout effect

**Question.** Does the small 2-row plot create a boundary artifact?

**Setup.** Four layouts: 2×7, 4×7, 2×14, 4×14; 10 seeds; close and 20 m cameras; azimuth 0; elevations 90–15°; no periodic boundary implemented.

**Key numbers.**

- 10-seed mean nadir OB: close **0.326–0.332** across layouts; 20 m **0.050–0.067**.
- Elevation ordering is unchanged across layouts.
- The earlier single-seed ~20% nadir spread was not robust to seeds.

**Interpretation.** Layout/boundary effects are small relative to camera-model and elevation effects in this design. The larger uncertainty for future work is the absence of periodic boundary conditions and real field validation.

**Limitations.** Only azimuth 0; no periodic boundary; 4×14 is not a full field.

**Verify.** [T32](../../results/tables/T32_boundary_seeds.csv). Full report: [E18](../E18-boundary-effect.md).
