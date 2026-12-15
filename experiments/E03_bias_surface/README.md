# E03_bias_surface

**偏差曲面（密度 × 脱叶 × 打顶 × 机位）**

## 目的
在田间标定的冠层上扫描脱叶进程与相机俯仰，得到 OB 曲面；分辨率必须 ≥512 px。

## 输入
- E01 的参数集

## 输出
- `out/bias_surface.csv`
- `out/fig_bias_surface.webp`

## 运行
```powershell
python experiments\E03_bias_surface\run.py
```

## 论文位置
§4.2 图 3

## 约定
- 只读 原始数据（`HELIANG_ROOT`）（见 data/README.md），输出写本目录 `out/`；
- 参数改 `config.yaml`，不要改代码；
- 数字入稿前先进 `results/tables/`，再由 `tools/collect_numbers.py` 收进 `numbers.yaml`。
