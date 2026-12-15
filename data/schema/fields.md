# 字段字典 — 昌吉数据集

## CottonYield.csv（每行 = 一个 1.5 m × 2.05 m 样方）

| 列 | 含义 | 单位 | 备注 |
|---|---|---|---|
| treatment | 处理代号 | — | T1–T3, Tw, D1, M1–M6（灌溉梯度）, Z1–Z6（施肥梯度） |
| 1.5m*2.05m | 样方编号 | — | Quadrat1(1-1) 形式 |
| total_boll_count(...) | 总铃数（含开铃） | 个 | 破坏性计数 |
| number_of_open_cotton_bolls | 开铃数 | 个 | → T = 开铃/总铃 |
| number_of_unopened_bolls | 未开铃数 | 个 | |
| number_of_plants | 株数 | 株 | → 密度 = 株数/3.075 m² |
| Lint_cotton_yield (kg/Hectare) | 皮棉产量 | kg/ha | |

## Agronomic/Agronomic.csv（每行 = 一株，两次调查）

`create_time` 20240726 / 20240803；`plant_hight(cm)`（原文拼写如此）、`stem_diameter(mm)`、
`leaf_count`、`fruit_branch_count`、`flower_buds_count`、`bolls_count`、`flower_count`。

## Agronomic/Morphological.csv（每行 = 一株的一个节位）

`crop_batch` = 株号（1–3），`cotton_sections` = 主茎节位（1–16），
`internode_length(cm)`、`internode_diameter(mm)`、`fruit_branch_inclination(°)`、
`average_leaf_inclination(°)`、`average_blade_width(mm)`、`average_cotton_boll_diameter(mm)`、
`average_bolls_weight(g)`、`bell_count`（原文拼写）。

**已知问题**：
- 第 2、3 株的 `internode_length` 为 17–68 cm，明显不合理（第 1 株 3–10 cm 合理）→ 只用第 1 株；
- `average_leaf_inclination` 出现 >90° 值（若定义为“低于水平”则不可能）→ 取中位数；
- `average_bolls_weight` 18–35 g 不是单铃重（应为整节合计）；
- 铃径 75 mm 为**含絮开铃**，不是青铃。

## Weather/Weather.csv

`date`（yyyymmdd）、`rain(mm/day)`、`wind(km/d)`、`daily_mean_temperature(°C)`、
`tmax(°C)`、`tmin(°C)`、`srad(MJ/(m2*day))`；含 1981 年起历史，取 2024 年。

积温约定：base 10 °C，上限 35 °C；播期 2024-04-20，收获 2024-09-25 → 2451 °C·d。
