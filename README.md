<div align="center">

# What the Camera Cannot See

### A Simulation Study of Camera- and Canopy-Dependent Bias in Cotton Boll-Openness Estimation

**ICME 2027 submission** · **Latest revision: 17 December 2026**

[Paper PDF](paper/main.pdf) · [Supplementary PDF](paper/supplementary.pdf) · [Figures](figures/) · [Videos](videos/)
[Experiments](experiments/) · [Reports](reports/) · [Reviewer guide](docs/reviewer_guide.md) · [Reproduce](docs/reproduce.md) · [Data & licences](docs/data_availability.md)

</div>

<p align="center">
  <img src="docs/assets/hero_scene_boundary.webp" width="900" alt="Two-row cotton plots at 2×14 and 2×80, viewed at 20 m and 15 degrees. The 2×14 plot is seen with its row ends inside the frame; the 2×80 rows continue beyond the frame. Full-frame OB is 0.997 and 0.128 respectively.">
</p>

*The **same central 2×2 target**, viewed by the **same 20 m / 15° camera**, but with different plot lengths. At 2×14 the frame includes the row ends; at 2×80 the rows continue beyond it. The full-frame readout drops from **OB 0.997 to 0.128**. Images: one half-open seed-0 render; OB labels are 10-seed means.*

> **A boll counts as open only if the camera can see it.** We build a structural cotton canopy calibrated to field measurements, render it with close-range and 20 m narrow-FOV camera models, and measure how the same ground truth turns into different openness readings. The bias is not a single calibration constant: it depends on the target, the frame, the camera, and the decomposition between projection and occlusion.

## Headline results

1. **Scene boundary can masquerade as a “best elevation.”** With a locked central 2×2 target, the close camera is closest to unity at 30° (**OB 0.942**), while the 20 m camera stays **0.109–0.215** at 15–30° for 14–80 plants per row; its 15°/30° seed intervals overlap, so no far-camera elevation is usable. The full-frame 20 m readout at 15° is **0.997 at 2×14** but **0.128 at 2×80**: the 20 m / 3.8° frame spans about **5.1 m** along the row, so it includes the row ends at 2×14 but lies inside the rows at 2×80.

2. **Bounded calibration is not a transferable calibration.** On 720 held-out views (30 base canopies), a per-camera nadir fit for $T_{\text{count}}$ has **18.6 pp MAE** (6.1% of predictions outside [0, 1]). Clipping improves this to **17.9 pp**; geometry conditioning reaches **11.1 pp**. An earlier nadir calibration applied to the same test views gives **170.8 pp** unbounded and **34.8 pp** after truncation. Bounds are necessary, not sufficient.

3. **OB is a product—and the two factors can cancel.** Across 300 simulated views, both factors deviate by more than 5% from one in opposite directions in **225 / 300** views. At close 45° and 50% open, **OB = 0.958** while $P/T = 1.267$ and $V/P = 0.756$. Isolated bolls give $V/P = 1$ but OB = 0.979 solely from pixel-versus-nominal area discretisation. An OB near one is not a certificate of accuracy.

4. **A second image does not reliably help.** On 90 test scenes, the best single-view MAE is **7.4 pp** and the best joint two-view estimate is **7.0 pp**; the difference is **−0.5 pp** (95% CI [−3.0, 1.8], including zero). A two-image budget is not a general fix.

5. **Real images currently test composition only.** The public Changji data provide 20 visible nadir orthomosaics; 14 plot strips enter the composition check. There is no oblique imagery, raw overlap frames, intrinsic/pose set, or open-boll ground truth. MARS is cited but not analysed. The real-image evidence is a composition audit, not an oblique validation.

**How the numbers are made.** The canopy parameters are constrained by a 22-treatment / 66-quadrat field campaign, 50-plant architecture surveys, and a per-node morphology survey. Every rendered pixel carries an organ ID, so visible white area and nominal white area are measured directly—not estimated by segmentation. The simulation uses 10 seeds and a resolution-convergence check. The complete setting, tables and limitations are in the [paper](paper/main.pdf) and the [supplementary material](paper/supplementary.pdf).

> **Revision note.** The current revision adds the locked-target scene-boundary study (E27), the bounded calibration study (E28), the projection/occlusion decomposition (E29), a real-data scope audit (E30), and the two-image test (E31). The `E01–E26` reports remain in [reports/](reports/) as the foundation archive; where an earlier summary differs (for example, the old “best elevation” statement or the old single-view calibration residuals), the current paper and supplement are authoritative.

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
| Locked-target scene boundary; frame coverage | E27 | §4.1, Fig. 1 | §11, Table 27, Fig. 5 | [T45](results/tables/T45_scene_convergence_summary.csv), [T48](results/tables/T48_scene_target_lock.csv), [Fig. 1](figures/paper/scene_boundary.webp) |
| Bounded calibration on unseen canopies | E28 | §4.2, Table 1 | §12, Tables 28–29, Fig. 6 | [T49](results/tables/T49_calibration_overall.csv), [T53](results/tables/T53_calibration_bootstrap.csv), [T54](results/tables/T54_calibration_e20_transfer.csv), [Fig. 6](figures/supplement/e28_calibration.webp) |
| Projection × occlusion decomposition | E29 | §4.3, Fig. 2 | §13, Tables 30–31, Fig. 7 | [T56](results/tables/T56_decomposition_summary.csv), [T58](results/tables/T58_decomposition_identity.csv), [Fig. 2](figures/paper/projection_occlusion.webp) |
| Two-image acquisition | E31 | §4.5 | §14, Table 32 | [T61](results/tables/T61_dual_view_summary.csv), [T67](results/tables/T67_dual_view_bootstrap.csv) |
| Real-image composition / scope | E30, E25, E26 | §4.4, Table 2 | §5–6 | [T33](results/tables/T33_uav_composition_per_image.csv), [T34](results/tables/T34_uav_composition_by_date.csv), [T41](results/tables/T41_camera_20m_check.csv) |

<details>
<summary><b>Foundation analyses (E01–E26) and older one-page reports</b></summary>

The public code and report archive covers the experiments that established the canopy model, the field calibration, the readout definitions and the R5 foundation analyses. They remain useful for provenance, but the current R6 claims above take precedence.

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

**No raw data required.** The paper, supplement, result tables, numbers and figures are directly readable in this repository:

- `paper/main.pdf` (6 pages) · `paper/supplementary.pdf` (15 pages, 7 figures)
- `results/tables/` — final result tables, including the R6 tables T45–T67
- `results/numbers.yaml` — number → value map with experiment, table and status (719 entries in the current map)
- `figures/` — main, supplementary and foundation figures
- `reports/` — full reports and English one-pagers; `experiments/` — E01–E26 code and small outputs

**Full simulation.** The public code snapshot covers E01–E26 and requires a local copy of the Changji dataset (`DATA_ROOT`); see [docs/reproduce.md](docs/reproduce.md) for commands and runtimes. The additional R6 experiments E27–E31 are reported in the paper and supplement, and their result tables and numeric entries are included here.

## Scope, data and limitations

- **Synthetic canopies, not an oblique field campaign.** The data are 22 treatments × 3 quadrats (66 destructive quadrat samples), 50-plant architecture surveys, and one per-node survey. Raw field data and UAV images are not redistributed.
- **Two camera models only:** 1.6 m / 45° and 20 m / ~3.8°; the R6 locked-target grid spans 2×8 to 2×80 plants (and 2, 4, 6 rows), with the 2×7 plot retained as the field reference.
- **Real images:** 20 nadir orthomosaics, 14 plot strips for composition. No oblique images, raw overlapping frames, intrinsics/poses, or open-boll ground truth. MARS is cited but not analysed; MMCBE was not used.
- **No universal calibration or detector.** Calibration target is $T_{\text{count}}$; geometry-conditioned calibration still has 11.1 pp MAE, and the detector proxy is hypothetical. A second image gives no reliable general gain (E31).
- **Model limits:** no wind, leaf motion, natural senescence, or pest damage; leaf/branch angle distributions come from three plants. The full list is in [Limitations](docs/limitations.md).
- **Data:** He et al., *Scientific Data* (2026), doi:[10.1038/s41597-026-08656-4](https://doi.org/10.1038/s41597-026-08656-4); dataset files are `All rights reserved`. No raw data are redistributed. Code: [LICENSE](LICENSE).

## Repository map

| Path | Contents |
|---|---|
| `paper/` | Current anonymous main paper (6 pages) and single supplementary PDF (15 pages). |
| `figures/paper/` | Current main figures (scene boundary; projection/occlusion) and retained paper figures. |
| `figures/supplement/` | E27–E29 supplement figures, site map and defoliation sequence. |
| `figures/extra/` | Foundation analysis figures from E19–E25. |
| `figures/archive/` | Superseded R5 composite figure, retained for transparency. |
| `docs/` | Reviewer guide, reproduction, data/licences, limitations. |
| `experiments/` | E01–E26: runnable code, README and small outputs. |
| `reports/` | E01–E26 full reports + English one-pagers. |
| `results/` | Final tables (T03–T67), R6 result CSVs, and `numbers.yaml`. |
| `videos/` | Illustrative growth/elevation-sweep video and previews. |
| `src/` | Structural cotton model, renderer and readout metrics. |

## Citation and anonymity

This is an **anonymized ICME 2027 submission**. The repository uses a neutral Git identity and contains no author names, affiliations, emails or internal links. Please cite the paper; the final author list, citation and DOI will be added after acceptance.

---

*No raw field or UAV data are redistributed in this repository. All renders, figures and videos are generated from the model unless stated otherwise.*
