# E14_camera_height

**近距离透视 vs 20 m 小视场相机（B7）**

## 目的
参考冠层下比较 1.6 m / 45° 视场相机与 20 m 距离、等效视场的相机在 90/60/45/30° 仰角下的 OB。

## 输入
- E01 参数集

## 输出
- `out/camera_height.csv`
- `out/camera_height_meta.txt`（远相机视场角）

## 运行
```powershell
python experiments\E14_camera_height\run.py
```
