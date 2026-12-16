# E12_density_topping

**Effect of density × topping on OB (reusing E03's 864 views, B4)**

## Purpose
Aggregate the existing 864 views by (topping, density, defoliation) to give the effects of density and topping,
without adding new renders.

## Inputs
- `experiments/E03_bias_surface/out/bias_surface.csv`

## Outputs
- `out/density_topping.csv` (4 azimuths × 6 elevations average)
- `out/density_topping_nadir.csv` (nadir average)
- `out/fig_density_topping.webp`

## Run
```powershell
python experiments\E12_density_topping\run.py
```
