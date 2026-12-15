# E04_readout_comparison

**三种读数口径**

## 目的
面积 / 计数 / 检测器三种读法在同一批渲染上的偏差对比。

## 输入
- E01 的参数集

## 输出
- `out/readouts.csv`
- `out/fig_readouts.webp`

## 运行
```powershell
python experiments\E04_readout_comparison\run.py
```

## 论文位置
§4.3 图 4

## 约定
- 只读 原始数据（`HELIANG_ROOT`）（见 data/README.md），输出写本目录 `out/`；
- 参数改 `config.yaml`，不要改代码；
- 数字入稿前先进 `results/tables/`，再由 `tools/collect_numbers.py` 收进 `numbers.yaml`。
