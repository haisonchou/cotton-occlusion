# E12_density_topping

**密度 × 打顶对 OB 的影响（复用 E03 的 864 视图，B4）**

## 目的
把已有 864 视图按 (topping, density, defoliation) 聚合，给出密度与打顶的影响，
不新增渲染。

## 输入
- `experiments/E03_bias_surface/out/bias_surface.csv`

## 输出
- `out/density_topping.csv`（4 方位 × 6 俯仰平均）
- `out/density_topping_nadir.csv`（正俯视平均）
- `out/fig_density_topping.webp`

## 运行
```powershell
python experiments\E12_density_topping\run.py
```
