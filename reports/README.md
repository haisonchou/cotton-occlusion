# Experiment reports

The repository contains one six-part report per experiment. The reviewer-facing **English one-pagers** are in [reports/en/](en/); the full reports (mostly Chinese) are in this directory and contain the complete settings, numbers, limitations, and reproduction commands.

## English one-pagers (start here)

| Experiment | Question | File |
|---|---|---|
| E19 | camera-model curves / optimal elevation | [E19_camera_model.md](en/E19_camera_model.md) |
| E20 | calibration transfer and threshold delays | [E20_calibration_transfer.md](en/E20_calibration_transfer.md) |
| E22 | detector recall and oracle bias | [E22_detector_oracle.md](en/E22_detector_oracle.md) |
| E25/E26 | real-image audit and 20 m check | [E25_real_image_audit.md](en/E25_real_image_audit.md) |
| E21 | empirical leaf-angle uncertainty | [E21_leaf_angle.md](en/E21_leaf_angle.md) |
| E23 | regression transfer across views/cameras | [E23_regression.md](en/E23_regression.md) |
| E24 | leaf-area matching | [E24_leaf_area.md](en/E24_leaf_area.md) |
| E18 | plot-boundary / layout effect | [E18_boundary.md](en/E18_boundary.md) |
| E01/E05 | field calibration and three-date validation | [E01_field_calibration.md](en/E01_field_calibration.md) |

## Full reports

| ID | Topic | Report |
|---|---|---|
| E01 | Field calibration | [E01-田间标定.md](E01-田间标定.md) |
| E02 | Parameter sensitivity | [E02-参数敏感性.md](E02-参数敏感性.md) |
| E03 | Bias surface | [E03-偏差曲面.md](E03-偏差曲面.md) |
| E04 | Three readouts | [E04-三读数对比.md](E04-三读数对比.md) |
| E05 | Three-date validation | [E05-三期组成校验.md](E05-三期组成校验.md) |
| E06 | Resolution convergence | [E06-分辨率收敛.md](E06-分辨率收敛.md) |
| E07 | Visual assets | [E07-可视化素材.md](E07-可视化素材.md) |
| E08 | Supplementary video | [E08-补充视频.md](E08-补充视频.md) |
| E09 | Unified target T_count | [E09-三读数统一对照T_count.md](E09-三读数统一对照T_count.md) |
| E10 | Seed intervals | [E10-参考配置种子区间.md](E10-参考配置种子区间.md) |
| E11 | Joint sensitivity | [E11-联合抽样敏感性.md](E11-联合抽样敏感性.md) |
| E12 | Density and topping | [E12-密度与打顶.md](E12-密度与打顶.md) |
| E13 | Opening stages / decisions | [E13-开铃阶段与决策换算.md](E13-开铃阶段与决策换算.md) |
| E14 | Camera height | [E14-相机高度.md](E14-相机高度.md) |
| E15 | Leaf-transparent control | [E15-叶片透明对照.md](E15-叶片透明对照.md) |
| E16 | Boll height distribution | [E16-开铃高度分布.md](E16-开铃高度分布.md) |
| E17 | OB regression | [E17-OB回归.md](E17-OB回归.md) |
| E18 | Boundary effect | [E18-边界效应.md](E18-边界效应.md) |
| E19 | Camera-model curves | [E19-相机模型曲线.md](E19-相机模型曲线.md) |
| E20 | Calibration transfer / delays | [E20-标定迁移与决策延迟.md](E20-标定迁移与决策延迟.md) |
| E21 | Leaf-angle distribution | [E21-叶角经验分布.md](E21-叶角经验分布.md) |
| E22 | Detector recall / oracle | [E22-检测器召回与oracle分解.md](E22-检测器召回与oracle分解.md) |
| E23 | Regression transfer | [E23-回归跨视角迁移.md](E23-回归跨视角迁移.md) |
| E24 | Leaf-area matching | [E24-叶面积匹配.md](E24-叶面积匹配.md) |
| E25 | Real image composition | [E25-真实影像组成重算.md](E25-真实影像组成重算.md) |
| E26 | 20 m orthophoto check | [E26-20m正射天底检查.md](E26-20m正射天底检查.md) |

Reports are generated from the released tables by `tools/make_reports.py`; `tools/check_reports.py` checks that every table is covered and reports are not older than tables. See the [reviewer guide](../docs/reviewer_guide.md) for the claim → evidence map.
