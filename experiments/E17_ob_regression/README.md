# E17_ob_regression

**Regression of OB on canopy parameters (C1)**

## Purpose
Use the 60 joint sampling samples from E11 to regress OB on leaf length, internode length, leaf inclination angle, fruiting branch inclination angle, topping, and LAI,
to test whether "parameter-dependent correction" is feasible within the model.

## Inputs
- E11's `joint_samples.csv` and `joint_ob.csv`
- E01 parameter set

## Outputs
- `out/regression_data.csv`
- `out/regression_summary.csv`
- `out/regression_coefficients_45.csv`

## Run
```powershell
python experiments\E17_ob_regression\run.py
```
