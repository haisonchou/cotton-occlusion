# E25_uav_composition

**本地真实 UAV 影像清单审计与三期组成重算（R5-E9）**

## 目的
- 审计 `Visible&MultiSpecPhotos` 的 134 个 PNG（20 可见光 + 108 单波段 + 6 Z-MultiSpec）与数据集 CSV 的差异；
- 用固定、可复现的 RGB 协议从原图重算 6/30、7/30、9/30 的白色/绿色份额，替换 E05 的手写 `MEASURED`；
- 给阈值、分母与分辨率敏感性。

## 输入
- `data/heliang\29250797\CSAMD-Database-v1.6\CSAMD-Database-v1.6\Visible&MultiSpecPhotos`
- 可用环境变量 `HELIANG_ROOT` 改根目录。

## 方法（固定协议）
- 主分析：14 张 plot-strip 可见光（6/30 5 张、7/30 5 张、9/30 4 张；`Cotton3Dt` 可见光缺失）。
- 6 张 `CottonZ*Visible.webp`（作者确认 7/30）只作敏感性；6 张 `CottonZ*MultiSpec.webp`（推断 9/30）与单波段不用于 RGB 组成。
- 有效像素：alpha > 127；全分辨率、2048² 分块。
- 白色主规则：V=max(R,G,B) >= 0.55 且 S <= 0.10。
- 绿色主规则：G > 1.10R、G > 1.10B、G >= 0.20。
- 阈值敏感性：白/绿各 3 档；分母另试 alpha 掩膜 vs 轴对齐 bbox；分辨率 800/1600/3200/full。

## 输出
- `out/uav_composition_per_image.csv`
- `out/uav_composition_by_date.csv`
- `out/uav_composition_sensitivity.csv`
- `out/uav_inventory.csv`
- `out/uav_resolution_sensitivity.csv`
- `out/e05_measured.csv`（E05 读取）

## 运行
```powershell
python experiments\E25_uav_composition\run.py
python experiments\E05_three_date_validation\run.py
python tools\make_r5_tables.py
python tools\make_reports.py
```

## 注意
- 原 0.017/0.027/0.240 的手工值没有记录协议，无法复现；新值见报告。
- 图像许可为 All rights reserved：只输出统计，不把原图复制进稿件/补充材料。
- 白色份额对下采样极敏感（见 `uav_resolution_sensitivity.csv`），必须用全分辨率。
