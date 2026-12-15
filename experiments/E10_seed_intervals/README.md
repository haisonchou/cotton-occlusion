# E10_seed_intervals

**参考配置 24 视图 × 10 种子（B2）**

## 目的
量化 plant-level jitter 造成的实现间变异：参考配置（打顶 15、18.5 株/m²、完整冠层、
半开状态）下 6 个俯仰 × 4 个方位，每视图重复 10 个种子，给出均值与 95% 区间。

## 输入
- E01 的参数集（`HELIANG_ROOT`）

## 输出
- `out/seed_raw.csv` — 每个种子/视图的 OB、T、V、T_count
- `out/seed_intervals.csv` — 每个视图的均值、SD、95% CI、n

## 运行
```powershell
python experiments\E10_seed_intervals\run.py
```
