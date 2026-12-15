# E16_boll_distribution

**开裂/闭合铃沿冠层高度的分布与可见性（B10）**

## 目的
给出 20%、50%、80% 开铃状态下开裂/闭合铃的垂直分布，以及正俯视和 45° 顺行下的可见计数，
用于讨论 oracle 计数接近无偏的前提。

## 输入
- E01 参数集（参考配置，完整冠层）

## 输出
- `out/bolls_long.csv`
- `out/boll_distribution.csv`

## 运行
```powershell
python experiments\E16_boll_distribution\run.py
```
