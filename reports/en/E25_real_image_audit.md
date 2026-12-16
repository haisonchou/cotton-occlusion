# E25/E26 — Real UAV image audit and 20 m check

**Question.** Are the field images consistent with the model's white/green composition, and does a 20 m camera model fix the discrepancy?

**Setup.** Audit of 20 visible UAV images from three dates. The primary set is 14 plot-strip images (5 on 30 June, 5 on 30 July, 4 on 30 September; `Cotton3Dt.webp` is absent). Six Z-block images are reported separately. Full-resolution, alpha-masked (`alpha > 127`), white `V ≥ 0.55, S ≤ 0.10`, green `G > 1.10R`, `G > 1.10B`, `G ≥ 0.20`.

**Key numbers.**

| date | white share | green share | W/(W+G) |
|---|---|---|---|
| 30 Jun | 0.005 | 0.880 | 0.006 |
| 30 Jul | 0.022 | 0.327 | 0.073 |
| 30 Sep | 0.218 | 0.005 | 0.976 |

At 30 July, the model/image W/(W+G) ratio is 3.36 (close) and 3.08 (20 m); the 20 m camera improves the white level (model/image 1.19 vs 1.97) but does not remove the composition mismatch. E24 shows that increasing leaf length to match green share overshoots and pushes the ratio below the image.

**Interpretation.** The real images mainly test composition and coverage; a lower modeled green fraction is not a simple camera artifact.

**Limitations.** The images are nadir only; 30 September has four strips; the simulator is not a real canopy. No raw image is redistributed.

**Verify.** [T33](../../results/tables/T33_uav_composition_per_image.csv), [T34](../../results/tables/T34_uav_composition_by_date.csv), [T35](../../results/tables/T35_uav_composition_sensitivity.csv), [T36](../../results/tables/T36_uav_inventory.csv), [T37](../../results/tables/T37_uav_resolution_sensitivity.csv), [T41](../../results/tables/T41_camera_20m_check.csv). Full reports: [E25](../E25-real-image-composition.md), [E26](../E26-20m-orthophoto-check.md). Extra figure: [E25 composition](../../figures/extra/E25_real_composition.webp).
