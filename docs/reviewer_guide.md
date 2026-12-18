# Reviewer guide

This page maps the current claims to experiments, paper sections, supplementary
tables and public files. Current figures are in [`figures/`](../figures/); the
R6–R10 result tables are in [`results/tables/`](../results/tables/) and the
numeric map is [`results/numbers.yaml`](../results/numbers.yaml).

**R10 reproducibility package.** The public code now covers E01–E33 (E30 is the
real-data scope statement). E27/E28/E29/E32 can be rendered without the raw
field data using `experiments/common/field_params.csv`; all E28/E31/E32/E33
statistics can be recomputed from the frozen per-view features with
`python tools/reproduce_stats.py`, followed by
`python tools/verify_key_numbers.py`. The field dictionary, row counts and
frozen split are in [`frozen_features.md`](frozen_features.md); details and
runtimes are in [`reproduce.md`](reproduce.md).

## The 60-second story

1. **Scene boundary matters.** With a central 2×2 target locked across plot
   sizes, the close camera is closest to unity at 30° (**OB 0.942**). The 20 m
   camera stays **0.109–0.214** at 15–30° over 14–80 plants per row. Same-seed
   paired 15°−30° contrasts change sign across sizes (**+0.261** at 8 plants,
   **−0.047** at 20, **−0.053** at 28), so no tested far-camera elevation gives a
   near-unity target OB. The full-frame 15° readout is **0.997 at 2×14** and
   **0.128 at 2×80**: the frame covers the row ends only in the shorter plot.
   The 20 m parameter is the target-to-camera Euclidean distance, not flight
   altitude; at 15° the camera is 5.2 m above the target.
2. **The 20/50/80% stage names are nominal.** E28/E31 use actual
   `T_count = N_open/N_boll` as the label. Across 450 `(canopy, checkpoint)`
   groups and their eight camera/view copies, `T_count/N_open/N_boll` are
   constant; actual `T_count` at topping 12/15/18 is
   0.286/0.714/1.000, 0.200/0.500/0.800 and 0.182/0.455/0.727.
3. **Bounded calibration on the 2×7 reference is not automatically
   transferable.** On 720 unseen test views, a per-camera nadir fit for
   `T_count` has **18.6 pp MAE** (6.1% raw out-of-range); clipping gives
   **17.9 pp**, geometry conditioning **11.1 pp**. Geometry minus V-only is
   **−3.14 pp** (95% CI −3.79 to −2.40); the 16-parameter target-view reference
   is only **0.06 pp** lower but needs target-view labels. All fitted models
   except the linear baseline are clipped to [0,1] before scoring; raw geometry
   has **23/720** out-of-range predictions and **11.63 pp** MAE versus
   **11.13 pp** after clipping (T82).
4. **Calibration is scene-specific (E32).** A geometry model trained on 2×7 and
   tested on 2×80 has **18.5 pp** MAE and only **+0.03 pp** (95% CI −0.56 to
   0.69) versus V-only; the advantage is no longer evident in this expansion.
   A per-canopy paired test puts the geometry−V-only difference **+3.17 pp**
   larger at 2×80 than at 2×7 (95% CI +2.69 to +3.60), and geometry P95 rises
   from **29.2 to 51.4 pp**. Retraining on 2×80 recovers **−2.60 pp**
   (CI −3.17 to −2.04) but leaves **15.5 pp MAE**. The fixed target is locked
   in 450/450 checkpoint pairs. Scene-level `T`/`T_count` includes all 160
   plants (including off-frame), while full-frame `V` counts visible pixels;
   the unchanged target `T_count` follows from the shared opening fraction and
   does not validate heterogeneous labels. R9 exploratory diagnostics (30
   held-out base canopies, 2000 bootstrap resamples, seed 7): at far 15° the
   visible share `V` falls from **0.167** at 2×7 to **0.051** at 2×80 and all
   **90** test views underestimate; the camera-configuration × elevation
   interaction is **+17.8 pp** (95% CI 14.6–20.8); five repeated 60/20/20 splits
   keep the geometry-advantage change at **+2.62 to +3.03 pp** (T87–T89).
5. **OB = projection × occlusion, and the two can cancel.** Across 300 views,
   both factors deviate by more than 5% from one in opposite directions in
   **225/300** views. At close 45° / 50% open, **OB = 0.958** with
   `P/T = 1.267` and `V/P = 0.756`; isolated bolls give `V/P = 1` but OB = 0.979
   from pixel-versus-area discretisation.
6. **A second image is not a general fix.** On 90 test scenes the best
   single-view MAE is **7.4 pp**, the best joint two-view estimate is **7.0 pp**,
   and the difference is **−0.5 pp** (95% CI −3.0 to 1.8, including zero).
7. **Real images support composition only.** There are 20 visible nadir
   orthomosaics, with 14 plot strips used for composition; no oblique imagery,
   raw overlap frames, intrinsics/poses or open-boll ground truth. MARS is cited
   but not analysed.

## Claim → evidence

| Claim | Experiment | Paper | Supplement | Data / figure |
|---|---|---|---|---|
| Locked-target scene boundary and frame coverage | E27 | §4.1, Fig. 1 | §11, Tables 28–29, Fig. 5 | [T45](../results/tables/T45_scene_convergence_summary.csv), [T48](../results/tables/T48_scene_target_lock.csv), [T75](../results/tables/T75_scene_angle_pairwise.csv), [Fig. 1](../figures/paper/scene_boundary.webp) |
| Stage-label and scene audit | E28, E31, E32 | §3.4, §4.2–§4.3 | §12, Tables 30–31 | [T68–T70](../results/tables/T68_stage_labels_by_topping.csv), [T71](../results/tables/T71_scene_config_audit.csv) |
| Geometry feature ablation | E33 | §4.2 | §13, Tables 35–38 | [T72–T74](../results/tables/T72_calibration_feature_ablation.csv), [T85](../results/tables/T85_e33_extra_models.csv), [T86](../results/tables/T86_e33_leaveout.csv) |
| Bounded calibration on 2×7 | E28 | §4.2 | §13, Tables 32–34, Fig. 6 | [T49](../results/tables/T49_calibration_overall.csv), [T53](../results/tables/T53_calibration_bootstrap.csv), [T82](../results/tables/T82_e28_unclipped.csv), [Fig. 6](../figures/supplement/e28_calibration.webp) |
| Scene-controlled calibration transfer | E32 | §4.3, Table 1 | §14, Tables 39–46 | [T76–T81](../results/tables/T76_e32_model_summary.csv), [T83](../results/tables/T83_e32_gain_change.csv), [T84](../results/tables/T84_e32_tail_summary.csv), [T87–T89](../results/tables/T87_e32_interaction.csv) |
| Projection / occlusion decomposition | E29 | §4.4, Fig. 2 | §15, Tables 47–48, Fig. 7 | [T56](../results/tables/T56_decomposition_summary.csv), [T58](../results/tables/T58_decomposition_identity.csv), [Fig. 2](../figures/paper/projection_occlusion.webp) |
| Two-image acquisition | E31 | §4.6 | §16, Table 49 | [T61](../results/tables/T61_dual_view_summary.csv), [T67](../results/tables/T67_dual_view_bootstrap.csv) |
| Real-image composition and scope | E30, E25, E26 | §4.5, Table 2 | §5–6 | [T33](../results/tables/T33_uav_composition_per_image.csv), [T34](../results/tables/T34_uav_composition_by_date.csv), [T41](../results/tables/T41_camera_20m_check.csv) |

## Other checks in the supplement

- **Label audit:** T68/T69/T70 and Table 30; the 20/50/80% names are nominal,
  actual `T_count` by topping is reported, and cross-view consistency is checked.
- **Scene and target audit:** T71 and Table 31; E27, E28, E29, E31 and E32 are
  audited for rows, target-set scope, camera aim, cropping, V/T denominator and
  count-plant set.
- **Statistical checks:** 10-seed intervals, paired angle contrasts, label-free
  rendering checks, resolution convergence, leaf-transparency control, the basis
  for the analytic oracle-count bias, the E28 clipping diagnostics (T82), E32
  direct paired tests (T83), P95 tail diagnostics (T84), and E33+ checks
  (T85/T86) are in the supplement; R9 adds T87–T89 (interaction, V change/
  underestimation, repeated splits). The per-view frozen features let E28/E32
  statistics be recomputed with `tools/reproduce_stats.py`.
- **Single-factor vs joint perturbations:** E02 single-factor nadir ranges are
  **0.10–0.99**; E11 joint Latin-hypercube 5–95% is **0.10–1.03**.
- **Foundation analyses:** E01–E26 code and one-pagers remain in
  [`experiments/`](../experiments/) and [`reports/`](../reports/). They
  established the canopy, field calibration, readout definitions and
  camera-model curves; where an earlier summary differs, the current paper and
  supplement are authoritative.

## What to read first if you have 5 minutes

1. The main paper: [paper/main.pdf](../paper/main.pdf) (6 pages).
2. The single supplementary PDF: [paper/supplementary.pdf](../paper/supplementary.pdf)
   (23 pages, 7 figures, 50 tables).
3. The two main figures: [scene boundary](../figures/paper/scene_boundary.webp)
   and [projection–occlusion plane](../figures/paper/projection_occlusion.webp).
4. This page; for any number, open [`results/numbers.yaml`](../results/numbers.yaml)
   and follow its experiment/table key. R9 keys include `e32.interaction.*`,
   `e32.vchange.*` and `e32.repeat.*`; the R6/R7/R8 keys are retained. R10
   adds code and frozen features, not new numeric keys.
5. If you need code-level provenance, start with [reproduce.md](reproduce.md) and
   the [experiment index](../experiments/README.md).

## What this paper does not claim

- No real oblique validation, no trained detector, and no universal calibration
  or cross-scene deployment rule.
- The locked 2×2 target is a diagnostic, not a deployed camera readout;
  full-frame readouts depend on frame coverage and row ends. E32's scene-level
  labels include off-frame plants, coupling scene scale with frame coverage.
- E34 (occluder-type attribution) was not executed; E29/E32 report projection /
  occlusion and scene-transfer readouts only. E32 degradation is a combined
  scene-extension effect, not an isolated occlusion attribution. The R9
  interaction and V-change results are exploratory post hoc groups of 30 base
  canopies; the repeated-split check is a robustness check, not a replacement
  for the frozen split.
- The simulation covers one site/season and two camera models; leaf and branch
  inclination are informed by three plants. See [limitations.md](limitations.md).
