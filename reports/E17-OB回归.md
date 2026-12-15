# E17 — OB回归.md

## 目的
用 E11 的 60 个联合样本回归 OB 与冠层参数，检验参数依赖校正。

## 配置
60 个样本，特征：leaf_scale、internode_scale、leaf_pitch、branch_angle、topping、LAI；384²；seed 0。

## 结果
模型拟合：

| target | n | r2 | r2_adj | rmse |
|---|---|---|---|---|
| OB_0_90 | 60 | 0.757 | 0.730 | 0.156 |
| OB_0_45 | 60 | 0.856 | 0.839 | 0.076 |
| OB_0_30 | 60 | 0.787 | 0.763 | 0.050 |
| OB_90_45 | 60 | 0.884 | 0.871 | 0.075 |

45° 沿行系数：

| term | coef | p |
|---|---|---|
| Intercept | 2.529 | 0.000 |
| leaf_scale | -0.591 | 0.183 |
| internode_scale | 0.311 | 0.001 |
| leaf_pitch | -0.005 | 0.000 |
| branch_angle | -0.014 | 0.000 |
| topping | -0.002 | 0.892 |
| LAI | -0.091 | 0.379 |

## 结论
45° 沿行 OB 的线性模型 R²≈0.86，参数依赖校正在该模型内可行；但参数需在田间可测，不能把回归当作通用系数。

## 局限
样本仅 60 个；参数范围有限；未用图外冠层验证；LAI 与叶长相关。

## 复现与产物
运行 `python experiments\E17_ob_regression\run.py`；表 `results/tables/T20_ob_regression_summary.csv`、`results/tables/T21_ob_regression_coefficients_45.csv`。
