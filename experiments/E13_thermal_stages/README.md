# E13_thermal_stages

**开铃阶段 20/50/60/80% 与决策层换算（B5/B6）**

## 目的
在参考冠层上给出 20%、50%、60%、80% 开铃状态下的 OB（天底 / 45° 顺行 / 45° 横穿行），
并把 40%、60% 阈值处的像素占比偏差换算成开铃百分点与阈值触发天数。

## 输入
- E01 参数集、原始天气（用于积温—日期）
- 参考配置：打顶 15、18.5 株/m²、完整冠层

## 输出
- `out/thermal_stages.csv`
- `out/decision_conversion.csv`

## 运行
```powershell
python experiments\E13_thermal_stages\run.py
```
