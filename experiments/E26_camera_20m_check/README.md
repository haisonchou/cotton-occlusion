# E26_camera_20m_check

**用 20 m 正射影像的实测组成检查 close/far 相机模型（R5-E10）**

## 目的
用 E25 重算的三期真实影像份额，比较 1.6 m/45° 与 20 m/3.8° 模型在三个日期的 nadir white/green/W/(W+G)；只做天底一致性与构成检查，不能替代斜视验证。

## 输入
- E25 `out/e05_measured.csv`（14 plot-strip 可见光、全分辨率）
- E05 同款日期/积温/脱叶设置（6/30 完整、7/30 完整、9/30 defoliation 95%）
- seed 0，384²

## 输出
- `out/camera_20m_check.csv`

## 运行
```powershell
python experiments\E26_camera_20m_check\run.py
```
