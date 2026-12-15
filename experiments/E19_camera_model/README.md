# E19_camera_model

**近距 1.6 m/45° 与远距 20 m/3.8° 相机模型对比（R5-E1）**

## 目的
补齐审稿 W1/Q1：两个相机模型在 90/75/60/45/30/15° 仰角、0/45/90/135° 朝向下的 OB 与 10 种子区间；另给 100 样本联合扰动和 20/50/60/80% 开铃阶段。

## 输入
- E01 田间参数；`HELIANG_ROOT` 可改数据根目录。

## 设计
- close：距离 1.6 m，FOV 45°；far：20 m，FOV 由相同地面覆盖反算（约 3.8°）。
- 参考冠层（topping 15、defoliation 0、treaty 1150 °C·d），384²，seeds 0–9。
- joint：100 个拉丁超立方样本（叶长/节间 ±20%，叶倾角/枝倾角 ±15°，topping 12/15/18），TT=1150。
- stages：20/50/60/80% 对应 TT 1000/1150/1200/1300，看 nadir、45° 沿行/横穿。

## 输出
- `out/camera_curves_raw.csv`、`out/camera_curves_summary.csv`
- `out/camera_joint_raw.csv`、`out/camera_joint_quantiles.csv`
- `out/camera_stage_raw.csv`、`out/camera_stage_summary.csv`
- `out/camera_model_meta.csv`

## 运行
```powershell
python experiments\E19_camera_model\run.py
```
