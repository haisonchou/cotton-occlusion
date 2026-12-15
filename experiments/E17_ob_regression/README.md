# E17_ob_regression

**OB 与冠层参数回归（C1）**

## 目的
用 E11 的 60 个联合抽样样本回归 OB 与叶长、节间长、叶倾角、果枝倾角、打顶与 LAI，
检验“依赖参数的校正”在模型内是否可行。

## 输入
- E11 的 `joint_samples.csv` 与 `joint_ob.csv`
- E01 参数集

## 输出
- `out/regression_data.csv`
- `out/regression_summary.csv`
- `out/regression_coefficients_45.csv`

## 运行
```powershell
python experiments\E17_ob_regression\run.py
```
