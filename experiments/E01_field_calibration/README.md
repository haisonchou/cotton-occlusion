# E01_field_calibration

**模型参数标定（昌吉 2024）**

## 目的
从实测数据推导模型参数，并给出模型-田间对照表（株高、铃数、节数、节间、叶/果枝角、密度、开铃比例）。

## 输入
- CottonYield.csv
- Agronomic/Agronomic.csv
- Agronomic/Morphological.csv
- Weather/Weather.csv

## 输出
- `out/calibration_table.csv`
- `out/field_params.json`

## 运行
```powershell
python experiments\E01_field_calibration\run.py
```

## 论文位置
Table 1、§4.1

## 约定
- 只读 原始数据（`HELIANG_ROOT`）（见 data/README.md），输出写本目录 `out/`；
- 参数改 `config.yaml`，不要改代码；
- 数字入稿前先进 `results/tables/`，再由 `tools/collect_numbers.py` 收进 `numbers.yaml`。
