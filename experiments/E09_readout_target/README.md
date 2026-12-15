# E09_readout_target

**三读数统一对照 T_count（B1）**

## 目的
在完全相同的渲染上，把像素占比、oracle 计数、检测器代理三种读数都对照农艺目标
$T_{\text{count}}$ 重新评分，误差用百分点表示；同时做检测器阈值敏感性。

## 输入
- E01 的参数集（`HELIANG_ROOT`，默认 `data/heliang`）

## 输出
- `out/readout_target.csv` — 每个视图的 T、T_count、V、V_count、V_det、OB 与百分点误差
- `out/detector_thresholds.csv` — 可见比例 10/20/40% × 面积 40/80/160 px² 的阈值网格
- `out/readout_summary.csv` — 全网格与参考配置的均值/MAE

## 运行
```powershell
python experiments\E09_readout_target\run.py
```

## 论文位置
§4.3 表/图（R2 整合）
