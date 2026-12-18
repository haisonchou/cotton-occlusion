<div align="center">

# What the Camera Cannot See

### Scene Boundaries and Viewpoint Bias in Cotton Boll-Openness Estimation

**ICME 2027 submission** · **Latest revision: 18 December 2026 (R10)**

[Paper PDF](paper/main.pdf) · [Supplementary PDF](paper/supplementary.pdf) · [Figures](figures/) · [Videos](videos/)
[Experiments](experiments/) · [Reports](reports/) · [Reviewer guide](docs/reviewer_guide.md) · [Reproduce](docs/reproduce.md) · [Data & licences](docs/data_availability.md)

</div>

<p align="center">
  <img src="docs/assets/hero_scene_boundary.webp" width="900" alt="Two-row cotton plots at 2×14 and 2×80, viewed at 20 m and 15 degrees. The 2×14 plot is seen with its row ends inside the frame; the 2×80 rows continue beyond the frame. Full-frame OB is 0.997 and 0.128 respectively.">
</p>

*The **same central 2×2 target**, viewed by the **same 20 m / 15° camera**, but with different plot lengths. At 2×14 the frame includes the row ends; at 2×80 the rows continue beyond it. The full-frame readout drops from **OB 0.997 to 0.128**. Images: one half-open seed-0 render; OB labels are 10-seed means.*

> **A cotton boll can be open yet invisible to the camera.** We build a field-informed structural cotton canopy, render it with close-range and 20 m narrow-FOV camera models, and measure how the same ground truth turns into different openness readings. The bias is not a single calibration constant: it depends on the target, the frame, the camera, and the decomposition between projection and occlusion.

## Headline results

1. **Scene boundary can masquerade as a “best elevation.”** With a locked central 2×2 target, the close camera is closest to unity at 30° (**OB 0.942**), while the 20 m camera stays **0.109–0.214** at 15–30° for 14–80 plants per row. Same-seed paired 15°−30° contrasts change sign across sizes (**+0.261** at 8 plants, **−0.047** at 20, **−0.053** at 28), so no tested far-camera elevation gives a near-unity target OB. The full-frame 20 m readout at 15° is **0.997 at 2×14** but **0.128 at 2×80**: the 20 m / 3.8° frame spans about **5.1 m** along the row, so it includes the row ends at 2×14 but lies inside the rows at 2×80. The 20 m parameter is the target-to-camera Euclidean distance, not flight altitude; at 15° the camera is 5.2 m above the target.

2. **Calibration is scene-specific, and “bounded” is not “transferable.”** On 720 held-out 2×7 views (30 base canopies), a per-camera nadir fit for $T_{\text{count}}$ has **18.6 pp MAE** (6.1% of predictions outside [0, 1]); clipping gives 17.9 pp and geometry conditioning reaches **11.1 pp**. Geometry is **−3.14 pp** better than V-only (95% CI −3.79 to −2.40); a target-view reference (16 parameters) is only 0.06 pp lower but needs target-view labels. E32 repeats the calibration on the same 150 base canopies with a 2×80 expansion: a 2×7-trained geometry model degrades to **18.5 pp**, and its advantage is no longer evident at 2×80 (**+0.03 pp**, 95% CI −0.56 to 0.69). The per-canopy paired difference in geometry−V-only is **+3.17 pp** larger at 2×80 than at 2×7 (95% CI +2.69 to +3.60); geometry P95 rises from 29.2 to **51.4 pp**. Retraining on 2×80 recovers a relative gain (**−2.60 pp**, CI −3.17 to −2.04) but still leaves **15.5 pp MAE**. The fixed 2×2 target is locked in 450/450 checkpoint pairs; scene-level $T_{\text{count}}$ includes all 160 plants (including off-frame), while full-frame $V$ counts only visible pixels. All fitted models except the linear baseline are clipped to [0, 1] before scoring; unclipped geometry has 23/720 out-of-range values and 11.63 pp MAE versus 11.13 pp after clipping (T82). Exploratory diagnostics (30 held-out base canopies, 2000 bootstrap resamples, seed 7) add: at far 15° the visible share $V$ falls from **0.167** at 2×7 to **0.051** at 2×80 and **all 90** test views underestimate; the camera-configuration × elevation interaction is **+17.8 pp** (95% CI 14.6–20.8). Five repeated 60/20/20 splits keep the geometry-advantage change at **+2.62 to +3.03 pp** (T87–T89).

3. **OB is a product—and the two factors can cancel.** Across 300 simulated views, both factors deviate by more than 5% from one in opposite directions in **225 / 300** views. At close 45° and 50% open, **OB = 0.958** while $P/T = 1.267$ and $V/P = 0.756$. Isolated bolls give $V/P = 1$ but OB = 0.979 solely from pixel-versus-nominal area discretisation. An OB near one is not a certificate of accuracy.

4. **A second image does not reliably help.** On 90 test scenes, the best single-view MAE is **7.4 pp** and the best joint two-view estimate is **7.0 pp**; the difference is **−0.5 pp** (95% CI [−3.0, 1.8], including zero). A two-image budget is not a general fix.

5. **Real images currently test composition only.** The public Changji data provide 20 visible nadir orthomosaics; 14 plot strips enter the composition check. There is no oblique imagery, raw overlap frames, intrinsic/pose set, or open-boll ground truth. MARS is cited but not analysed. The real-image evidence is a composition audit, not an oblique validation.

**How the numbers are made.** The canopy parameters are constrained by a 22-treatment / 66-quadrat field campaign, 50-plant architecture surveys, and a per-node morphology survey. Every rendered pixel carries an organ ID, so visible white area and nominal white area are measured directly—not estimated by segmentation. The simulation uses 10 seeds and a resolution-convergence check. The complete setting, tables and limitations are in the [paper](paper/main.pdf) and the [supplementary material](paper/supplementary.pdf).

> **Revision note.** R10 is the reproducibility/finalization revision: public code now covers E01–E33; E27/E28/E29/E32 render without raw data via `experiments/common/field_params.csv`, and all E28/E31/E32/E33 statistics can be recomputed from the frozen per-view features with `tools/reproduce_stats.py`, then checked with `tools/verify_key_numbers.py`. The main text states the 20 m / 15° / full-frame conditions in the abstract, adds the exploratory camera-configuration × elevation interaction (17.82 pp, 95% CI 14.62–20.83) and the far-camera 15° underestimation case (90/90 views, 30 base canopies; canopy-level ΔV–ΔMAE correlation −0.27), and the supplement adds a first-page navigation table plus the existing large→small direction. Main remains 6 pages; the abstract ≤150 words. R9 finalized the fourth-round changes (camera definition, 150-word abstract, §4.3 15° comparison, T87–T89); R6/R7/R8 remain the foundation. E34 counterfactual rendering and real multi-view validation remain deferred.

## Visual tour

**Fig. 1 — scene boundary and frame coverage.**

![Scene boundary and OB curves](figures/paper/scene_boundary.webp)

*Top: the 20 m / 15° camera view and the visible open bolls for 2×14 and 2×80 two-row plots. Bottom: locked-target, close full-frame, and 20 m full-frame OB versus plot size; line style is camera, color is elevation. The locked target is the diagnostic, the full frame is the legacy readout. Full five-elevation grid: [Supplement Fig. 5](figures/supplement/e27_full.webp).*

**Fig. 2 — the projection–occlusion plane.**

![Projection-occlusion plane](figures/paper/projection_occlusion.webp)

*Each of the 300 points is one view; color is OB. The dashed curve is OB = 1; dotted curves are OB = 0.5 and 1.5. The shaded quadrant is $P/T>1$, $V/P<1$. Diamond: isolated-boll control; star: close 45° / 50% mean ± SD. 225/300 views have opposite-signed factor deviations, both larger than 5%.*

<details>
<summary><b>Supplementary visual gallery</b> (teaser, site, defoliation, E27–E29 supplements)</summary>

| | |
|---|---|
| ![Visibility summary](figures/paper/fig01_teaser.webp)<br>*Same canopy at three camera geometries; the open bolls the camera can see are orange.* | ![Field location](figures/supplement/site_map.webp)<br>*Field site in Xinjiang. Schematic map; Natural Earth boundaries.* |
| ![Defoliation sequence](figures/supplement/defoliation_sequence.webp)<br>*Illustrative defoliation sequence for one canopy.* | ![Full E27 grid](figures/supplement/e27_full.webp)<br>*Full E27 grid: target and full-frame OB for two cameras and five elevations.* |
| ![E28 calibration](figures/supplement/e28_calibration.webp)<br>*E28 calibration on unseen canopies: geometry-model predictions and test MAE/P95.* | ![E29 profiles](figures/supplement/e29_profiles.webp)<br>*E29 factor profiles at the 50% stage for the close and 20 m cameras.* |
| ![Three readouts](figures/paper/readout_masks.webp)<br>*One frame, three readouts: visible white pixels, visible boll count, and a detector threshold model.* | |

</details>

### Video

[![Canopy growth and elevation sweep](videos/01_growth_and_view_sweep.gif)](videos/01_growth_and_view_sweep.mp4)

*15-second growth and elevation sweep: one canopy from thermal time 250 to 1150 °C·d at nadir, then elevations 90°→15° along the rows. [MP4](videos/01_growth_and_view_sweep.mp4) · [GIF preview](videos/01_growth_and_view_sweep.gif) · [Animated WebP](videos/01_growth_and_view_sweep.webp) · [Video notes](videos/README.md). Illustrative only; no result depends on it.*

## Claim → evidence

The table links the current claims to the paper, supplement, result tables and public figures. Paper/supplement section numbers refer to the current revision.

| Claim | Experiment | Paper | Supplement | Result tables / figure |
|---|---|---|---|---|
| Locked-target scene boundary; frame coverage | E27 | §4.1, Fig. 1 | §11, Tables 28–29, Fig. 5 | [T45](results/tables/T45_scene_convergence_summary.csv), [T48](results/tables/T48_scene_target_lock.csv), [T75](results/tables/T75_scene_angle_pairwise.csv), [Fig. 1](figures/paper/scene_boundary.webp) |
| Stage-label and scene audit | E28, E31, E32 | §3.4, §4.2–§4.3 | §12, Tables 30–31 | [T68–T70](results/tables/T68_stage_labels_by_topping.csv), [T71](results/tables/T71_scene_config_audit.csv) |
| Geometry feature ablation | E33 | §4.2 | §13, Tables 35–38 | [T72–T74](results/tables/T72_calibration_feature_ablation.csv), [T85](results/tables/T85_e33_extra_models.csv), [T86](results/tables/T86_e33_leaveout.csv) |
| Bounded calibration on unseen 2×7 canopies | E28 | §4.2 | §13, Tables 32–34, Fig. 6 | [T49](results/tables/T49_calibration_overall.csv), [T53](results/tables/T53_calibration_bootstrap.csv), [T54](results/tables/T54_calibration_e20_transfer.csv), [T82](results/tables/T82_e28_unclipped.csv), [Fig. 6](figures/supplement/e28_calibration.webp) |
| Scene-controlled calibration transfer (2×7→2×80) | E32 | §4.3, Table 1 | §14, Tables 39–46 | [T76–T81](results/tables/T76_e32_model_summary.csv), [T83](results/tables/T83_e32_gain_change.csv), [T84](results/tables/T84_e32_tail_summary.csv), [T87–T89](results/tables/T87_e32_interaction.csv) |
| Projection × occlusion decomposition | E29 | §4.4, Fig. 2 | §15, Tables 47–48, Fig. 7 | [T56](results/tables/T56_decomposition_summary.csv), [T58](results/tables/T58_decomposition_identity.csv), [Fig. 2](figures/paper/projection_occlusion.webp) |
| Two-image acquisition | E31 | §4.6 | §16, Table 49 | [T61](results/tables/T61_dual_view_summary.csv), [T67](results/tables/T67_dual_view_bootstrap.csv) |
| Real-image composition / scope | E30, E25, E26 | §4.5, Table 2 | §5–6 | [T33](results/tables/T33_uav_composition_per_image.csv), [T34](results/tables/T34_uav_composition_by_date.csv), [T41](results/tables/T41_camera_20m_check.csv) |

<details>
<summary><b>Foundation analyses (E01–E26) and older one-page reports</b></summary>

The public code and report archive covers the experiments that established the canopy model, the field calibration, the readout definitions and the R5 foundation analyses. They remain useful for provenance, but the current R10 claims above take precedence.

| Topic | Experiments | English one-pager |
|---|---|---|
| Field calibration and architecture | E01/E05 | [E01/E05](reports/en/E01_field_calibration.md) |
| Plot boundary / layout effect | E18 | [E18](reports/en/E18_boundary.md) |
| Camera-model curves | E19 | [E19](reports/en/E19_camera_model.md) |
| Nadir calibration transfer | E20 | [E20](reports/en/E20_calibration_transfer.md) |
| Leaf-angle uncertainty | E21 | [E21](reports/en/E21_leaf_angle.md) |
| Detector recall and oracle bias | E22 | [E22](reports/en/E22_detector_oracle.md) |
| Parameterised correction across views | E23 | [E23](reports/en/E23_regression.md) |
| Leaf-area matching | E24 | [E24](reports/en/E24_leaf_area.md) |
| Real-image audit and composition | E25/E26 | [E25/E26](reports/en/E25_real_image_audit.md) |

</details>

## Reproduce and inspect

**No raw data required for the statistics.** The paper, supplement, result tables, numbers and figures are directly readable in this repository:

- `paper/main.pdf` (6 pages) · `paper/supplementary.pdf` (23 pages, 7 figures, 50 tables)
- `results/tables/` — final result tables, including the R6–R10 tables T45–T89
- `results/numbers.yaml` — number → value map with experiment, table and status (1437 entries in the current map)
- `figures/` — main, supplementary and foundation figures
- `reports/` — full reports and English one-pagers; `experiments/` — E01–E33 code, READMEs and frozen outputs
- `experiments/common/field_params.csv` — frozen field-informed parameters
- `docs/frozen_features.md` — row counts, field dictionary, frozen split and seeds
- `tools/reproduce_stats.py`, `tools/verify_key_numbers.py` — data-free statistics and checks

**Statistics without raw data.**

```bash
python tools/reproduce_stats.py
python tools/verify_key_numbers.py
```

**Full simulation.** The public code snapshot covers E01–E33 (E30 is the real-data scope statement). E01–E26 read the raw Changji dataset via `DATA_ROOT`; E27/E28/E29/E32 render from `experiments/common/field_params.csv` when the raw data are absent. See [docs/reproduce.md](docs/reproduce.md) for commands, runtimes and tolerances.

## Scope, data and limitations

- **Synthetic canopies, not an oblique field campaign.** The data are 22 treatments × 3 quadrats (66 destructive quadrat samples), 50-plant architecture surveys, and one per-node survey. Raw field data and UAV images are not redistributed.
- **Two camera models only:** 1.6 m / 45° and 20 m / ~3.8°; the R6 locked-target grid spans 2×8 to 2×80 plants (and 2, 4, 6 rows), with the 2×7 plot retained as the field reference.
- **Real images:** 20 nadir orthomosaics, 14 plot strips for composition. No oblique images, raw overlapping frames, intrinsics/poses, or open-boll ground truth. MARS is cited but not analysed; MMCBE was not used.
- **No universal calibration or detector.** Calibration target is $T_{\text{count}}$; on the 2×7 reference geometry conditioning still has 11.1 pp MAE, and E32 shows that this advantage is no longer evident at 2×80 without retraining (retrained error remains 15.5 pp). The per-canopy paired difference in geometry−V-only is +3.17 pp (CI 2.69–3.60) at 2×80 relative to 2×7; E34 did not separate outer occlusion from frame/plant-set change, so the degradation is a combined scene-extension effect. The detector proxy is hypothetical. A second image gives no reliable general gain (E31). Fitted models other than the linear baseline are clipped to [0, 1] before scoring; raw-vs-clipped diagnostics are in T82.
- **Model limits:** no wind, leaf motion, natural senescence, or pest damage; leaf/branch angle distributions come from three plants. The full list is in [Limitations](docs/limitations.md).
- **Data:** He et al., *Scientific Data* (2026), doi:[10.1038/s41597-026-08656-4](https://doi.org/10.1038/s41597-026-08656-4); dataset files are `All rights reserved`. No raw data are redistributed. Code: [LICENSE](LICENSE).

## Repository map

| Path | Contents |
|---|---|
| `paper/` | Current anonymous main paper (6 pages) and single supplementary PDF (23 pages). |
| `figures/paper/` | Current main figures (scene boundary; projection/occlusion) and retained paper figures. |
| `figures/supplement/` | E27–E29 supplement figures, site map and defoliation sequence. |
| `figures/extra/` | Foundation analysis figures from E19–E25. |
| `figures/archive/` | Superseded R5 composite figure, retained for transparency. |
| `docs/` | Reviewer guide, reproduction, data/licences, limitations. |
| `experiments/` | E01–E33: runnable code, README, small outputs and frozen features. |
| `experiments/common/` | Frozen field-informed parameters (`field_params.csv`) and notes. |
| `reports/` | E01–E26 full reports + English one-pagers; E27–E33 READMEs. |
| `results/` | Final tables (T03–T89), R6–R10 result CSVs, and `numbers.yaml`. |
| `tools/` | Data-free statistics reproduction and key-number verification. |
| `videos/` | Illustrative growth/elevation-sweep video and previews. |
| `src/` | Structural cotton model, renderer and readout metrics. |

## Citation and anonymity

This is an **anonymized ICME 2027 submission**. The repository uses a neutral Git identity and contains no author names, affiliations, emails or internal links. Please cite the paper; the final author list, citation and DOI will be added after acceptance.

---

*No raw field or UAV data are redistributed in this repository. All renders, figures and videos are generated from the model unless stated otherwise.*
