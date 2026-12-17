# Reviewer guide

This page maps the current claims to experiments, paper sections, supplementary tables and public files. All current figures are in [`figures/`](../figures/); the R6 result tables are in [`results/tables/`](../results/tables/) and the numeric map is [`results/numbers.yaml`](../results/numbers.yaml).

## The 60-second story

1. **Scene boundary matters.** With a central 2×2 target locked across plot sizes, the close camera is closest to unity at 30° (**OB 0.942**). The 20 m camera stays **0.109–0.215** at 15–30° over 14–80 plants per row; its 15°/30° seed intervals overlap, so no far-camera elevation is usable. The earlier near-unity far value was a **frame-coverage effect**: the full-frame 15° readout is **0.997 at 2×14** and **0.128 at 2×80**.
2. **Bounded calibration is not transferable by itself.** On 720 unseen test views, a per-camera nadir fit for $T_{\text{count}}$ has **18.6 pp MAE**; clipping gives **17.9 pp**, geometry conditioning **11.1 pp**. An earlier nadir calibration applied to the same test views has **170.8 pp** unbounded and **34.8 pp** after truncation.
3. **OB = projection × occlusion, and the two can cancel.** Across 300 views, both factors deviate by more than 5% from one in opposite directions in **225/300** views. At close 45° / 50% open, **OB = 0.958** with $P/T = 1.267$ and $V/P = 0.756$; isolated bolls give $V/P = 1$ but OB = 0.979 from pixel-versus-area discretisation.
4. **A second image is not a general fix.** On 90 test scenes the best single-view MAE is **7.4 pp**, the best joint two-view estimate is **7.0 pp**, and the difference is **−0.5 pp** (95% CI [−3.0, 1.8], including zero).
5. **Real images support composition only.** There are 20 visible nadir orthomosaics, with 14 plot strips used for composition; no oblique imagery, raw overlap frames, intrinsics/poses or open-boll ground truth. MARS is cited but not analysed.

## Claim → evidence

| Claim | Experiment | Paper | Supplement | Data / figure |
|---|---|---|---|---|
| Locked-target scene boundary and frame coverage | E27 | §4.1, Fig. 1 | §11, Table 27, Fig. 5 | [T45](../results/tables/T45_scene_convergence_summary.csv), [T48](../results/tables/T48_scene_target_lock.csv), [Fig. 1](../figures/paper/scene_boundary.webp), [full grid](../figures/supplement/e27_full.webp) |
| Bounded cross-view calibration | E28 | §4.2, Table 1 | §12, Tables 28–29, Fig. 6 | [T49](../results/tables/T49_calibration_overall.csv), [T53](../results/tables/T53_calibration_bootstrap.csv), [T54](../results/tables/T54_calibration_e20_transfer.csv), [Fig. 6](../figures/supplement/e28_calibration.webp) |
| Projection / occlusion decomposition | E29 | §4.3, Fig. 2 | §13, Tables 30–31, Fig. 7 | [T56](../results/tables/T56_decomposition_summary.csv), [T58](../results/tables/T58_decomposition_identity.csv), [Fig. 2](../figures/paper/projection_occlusion.webp), [profiles](../figures/supplement/e29_profiles.webp) |
| Two-image acquisition | E31 | §4.5 | §14, Table 32 | [T61](../results/tables/T61_dual_view_summary.csv), [T67](../results/tables/T67_dual_view_bootstrap.csv) |
| Real-image composition and scope | E30, E25, E26 | §4.4, Table 2 | §5–6 | [T33](../results/tables/T33_uav_composition_per_image.csv), [T34](../results/tables/T34_uav_composition_by_date.csv), [T41](../results/tables/T41_camera_20m_check.csv) |

## Other checks in the supplement

- **Single-factor vs joint perturbations:** E02 single-factor nadir ranges are **0.10–0.99**; E11 joint Latin-hypercube 5–95% is **0.10–1.03**. These are different designs, not interchangeable.
- **Statistical and structural checks:** 10-seed intervals, label-free rendering checks, resolution convergence, leaf-transparency control, and the basis for the analytic oracle-count bias are in the 15-page supplement.
- **Foundation analyses:** E01–E26 code and one-pagers remain in [`experiments/`](../experiments/) and [`reports/`](../reports/). They established the canopy, field calibration, readout definitions and camera-model curves; where an earlier summary differs from R6, the current paper and supplement are authoritative.

## What to read first if you have 5 minutes

1. The main paper: [paper/main.pdf](../paper/main.pdf) (6 pages).
2. The single supplementary PDF: [paper/supplementary.pdf](../paper/supplementary.pdf) (15 pages, 7 figures).
3. The two main figures: [scene boundary](../figures/paper/scene_boundary.webp) and [projection–occlusion plane](../figures/paper/projection_occlusion.webp).
4. This page; for any number, open [`results/numbers.yaml`](../results/numbers.yaml) and follow its experiment/table key. New R6 keys (`e27.*`, `e28.*`, `e29.*`, `e30.*`, `e31.*`) are included.
5. If you need code-level provenance, start with [reproduce.md](reproduce.md) and the [experiment index](../experiments/README.md).

## What this paper does not claim

- No real oblique validation, no trained detector, and no universal calibration.
- The locked 2×2 target is a diagnostic, not a deployed camera readout; full-frame readouts depend on frame coverage and row ends.
- The simulation covers one site/season and two camera models; leaf and branch inclination are informed by three plants. See [limitations.md](limitations.md).
