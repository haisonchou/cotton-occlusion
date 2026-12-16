# E24 — Leaf-area matching

**Question.** Does matching the model's green fraction to the image resolve the July composition mismatch?

**Setup.** Leaf length scaled 1–4×; dates 30 June and 30 July; close and 20 m cameras; nadir and 45° along rows; boll number/size fixed. Target image green shares from E25.

**Key numbers.**

- 30 July: matching image green share requires leaf-scale **1.75×** (close) or **2.50×** (20 m).
- At those scales, model/image W/(W+G) ratios fall to **0.147** (close) and **0.009** (20 m); the model white share becomes much lower than the image.
- 30 June: even 4× leaf length gives model green 0.694 vs image 0.880.

**Interpretation.** Increasing leaf area alone over-hides bolls and cannot explain the original ~3.4× composition difference. Boll-number overestimation, white-class definition, and coverage need to be considered separately.

**Limitations.** Only leaf length is varied; boll number/size/position, leaf number, and segmentation rules are fixed; single seed; no raw images released.

**Verify.** [T31](../../results/tables/T31_leaf_area_match.csv), [T44](../../results/tables/T44_leaf_area_match_fit.csv). Full report: [E24](../E24-leaf-area-matching.md). Extra figure: [E24 leaf area](../../figures/extra/E24_leaf_area.webp).
