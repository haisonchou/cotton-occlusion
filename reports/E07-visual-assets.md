# E07 — Visual assets

## Purpose
Generate the paper's 3D visual assets (teaser, site locator, pitch mosaic, defoliation sequence, organ ID map, orbit).

## Setup
Reference configuration and three geometry types; fixed seed; E01 parameters.

## Results
Artifacts: `results/figures/fig01_teaser.webp`, `fig02_site_locator.webp`, `fig02_sweep3.webp`; `results/assets/defoliation_sequence.webp`, `organ_id_map.webp`, `orbit_nadir.gif`.

## Conclusion
The visual assets support Fig. 1; R1 removed the site locator and pitch mosaic from the main text, but the files are retained.

## Limitations
No paper numbers are produced; the images are illustrative and are not used as statistical evidence.

## Reproduction and artifacts
Run `python experiments\E07_visual_assets\run.py` and `make_fig_sweep3.py`, `make_site_locator.py`.
