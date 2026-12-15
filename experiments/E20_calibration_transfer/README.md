# E20_calibration_transfer

**像素占比到 T_count 的标定、跨几何/跨相机迁移与决策延迟（R5-E2）**

## 目的
审稿 W2/3.9-2/3.10-2/Q2/Q3：把面积份额直接与计数份额相减的百分点误差，换成“在参考几何标定后迁移”的残余误差；同时重算 40%/60% 阈值延迟天数。

## 输入
- E19 的 `camera_curves_raw.csv`（half-open 网格）与 `camera_joint_raw.csv`（100 扰动样本）。
- 本实验自己渲染 1000–1300 °C·d（步长 25）、10 seeds、两相机、nadir/45°沿行/45°横穿的致密阶段曲线。

## 方法
- 每个相机在每个锚点（主：nadir；副：45° 沿行）拟合 $T_{count} = a + bV$。
- 迁移：同一相机的其他仰角/朝向、100 个扰动冠层、跨相机。
- 决策延迟：用标定后的 $\\hat T_{count}(t)$ 在致密热时间曲线上找 0.40/0.60 首次越界，再用 Weather.csv 映射日期。

## 输出
- `out/calibration_stage_raw.csv`
- `out/calibration_fit.csv`
- `out/calibration_transfer_view.csv`
- `out/calibration_transfer_joint.csv`
- `out/decision_delays_raw.csv`、`out/decision_delays_summary.csv`

## 运行
```powershell
python experiments\E19_camera_model\run.py
python experiments\E20_calibration_transfer\run.py
```
