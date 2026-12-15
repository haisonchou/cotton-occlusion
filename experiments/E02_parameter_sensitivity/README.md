# E02_parameter_sensitivity

**参数敏感性（±20%）**

## 目的
叶长、叶倾角、节间长、果枝角各扰动 ±20%，检查打顶排序与偏差量级是否稳健。

## 输入
- E01 的参数集

## 输出
- `out/sensitivity.csv`

## 运行
```powershell
python experiments\E02_parameter_sensitivity\run.py
```

## 论文位置
§4.4 稳健性

## 约定
- 只读 原始数据（`HELIANG_ROOT`）（见 data/README.md），输出写本目录 `out/`；
- 参数改 `config.yaml`，不要改代码；
- 数字入稿前先进 `results/tables/`，再由 `tools/collect_numbers.py` 收进 `numbers.yaml`。
