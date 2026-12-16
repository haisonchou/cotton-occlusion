# Field Dictionary — Changji Dataset

## CottonYield.csv (each row = one 1.5 m × 2.05 m quadrat)

| Column | Meaning | Unit | Notes |
|---|---|---|---|
| treatment | Treatment code | — | T1–T3, Tw, D1, M1–M6 (irrigation gradient), Z1–Z6 (fertilization gradient) |
| 1.5m*2.05m | Quadrat ID | — | Quadrat1(1-1) format |
| total_boll_count(...) | Total boll count (including open bolls) | count | Destructive count |
| number_of_open_cotton_bolls | Open boll count | count | → T = open bolls/total bolls |
| number_of_unopened_bolls | Unopened boll count | count | |
| number_of_plants | Plant count | plants | → density = plant count/3.075 m² |
| Lint_cotton_yield (kg/Hectare) | Lint yield | kg/ha | |

## Agronomic/Agronomic.csv (each row = one plant, two surveys)

`create_time` 20240726 / 20240803; `plant_hight(cm)` (original spelling), `stem_diameter(mm)`,
`leaf_count`, `fruit_branch_count`, `flower_buds_count`, `bolls_count`, `flower_count`.

## Agronomic/Morphological.csv (each row = one node position of one plant)

`crop_batch` = plant number (1–3), `cotton_sections` = main-stem node position (1–16),
`internode_length(cm)`, `internode_diameter(mm)`, `fruit_branch_inclination(°)`,
`average_leaf_inclination(°)`, `average_blade_width(mm)`, `average_cotton_boll_diameter(mm)`,
`average_bolls_weight(g)`, `bell_count` (original spelling).

**Known issues**:
- `internode_length` for plants 2 and 3 is 17–68 cm, clearly unreasonable (plant 1 is 3–10 cm, reasonable) → use plant 1 only;
- `average_leaf_inclination` has values >90° (impossible if defined as "below horizontal") → take the median;
- `average_bolls_weight` 18–35 g is not single-boll weight (should be the total for the whole node);
- Boll diameter 75 mm is for **open bolls with lint**, not green bolls.

## Weather/Weather.csv

`date` (yyyymmdd), `rain(mm/day)`, `wind(km/d)`, `daily_mean_temperature(°C)`,
`tmax(°C)`, `tmin(°C)`, `srad(MJ/(m2*day))`; includes history from 1981 onward, use 2024.

Growing degree day convention: base 10 °C, upper limit 35 °C; sowing date 2024-04-20, harvest 2024-09-25 → 2451 °C·d.
