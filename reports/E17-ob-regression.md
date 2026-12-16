# E17 — OB regression

## Purpose
Use the 60 joint samples from E11 to regress OB against canopy parameters and test parameter-dependent correction.

## Setup
60 samples, features: leaf_scale, internode_scale, leaf_pitch, branch_angle, topping, LAI; 384²; seed 0.

## Results
Model fits:

| target | n | r2 | r2_adj | rmse |
|---|---|---|---|---|
| OB_0_90 | 60 | 0.757 | 0.730 | 0.156 |
| OB_0_45 | 60 | 0.856 | 0.839 | 0.076 |
| OB_0_30 | 60 | 0.787 | 0.763 | 0.050 |
| OB_90_45 | 60 | 0.884 | 0.871 | 0.075 |

45° along-row coefficients:

| term | coef | p |
|---|---|---|
| Intercept | 2.529 | 0.000 |
| leaf_scale | -0.591 | 0.183 |
| internode_scale | 0.311 | 0.001 |
| leaf_pitch | -0.005 | 0.000 |
| branch_angle | -0.014 | 0.000 |
| topping | -0.002 | 0.892 |
| LAI | -0.091 | 0.379 |

## Conclusion
The linear model for 45° along-row OB has R²≈0.86, and parameter-dependent correction is feasible within this model; however, the parameters must be measurable in the field, and the regression cannot be treated as universal coefficients.

## Limitations
Only 60 samples; limited parameter range; no out-of-plot canopy validation; LAI is correlated with leaf length.

## Reproduction and artifacts
Run `python experiments\E17_ob_regression\run.py`; tables `results/tables/T20_ob_regression_summary.csv`, `results/tables/T21_ob_regression_coefficients_45.csv`.
