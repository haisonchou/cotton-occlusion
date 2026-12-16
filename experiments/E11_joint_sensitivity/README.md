# E11_joint_sensitivity

**Joint parameter sampling sensitivity (B3)**

## Purpose
Extend the sensitivity analysis from single-factor bias to 45° and 30°, and use Latin hypercube joint sampling with 60 samples
(leaf length, internode length, leaf inclination angle, fruit branch inclination angle, three topping levels balanced), reporting quantiles.

## Inputs
- Parameter set from E01

## Outputs
- `out/joint_ob.csv` — OB for each sample/pose
- `out/joint_samples.csv` — sample parameters
- `out/joint_quantiles.csv` — 5/25/50/75/95 quantiles for each pose

## Run
```powershell
python experiments\E11_joint_sensitivity\run.py
```
