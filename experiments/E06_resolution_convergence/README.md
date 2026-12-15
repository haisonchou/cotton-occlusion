# E06_resolution_convergence

**渲染分辨率收敛性**

## 目的
同一配置在 256/384/512/768 px 下的 OB，确认 512 已收敛（避免量化伪影）。

## 输入
- E01 的参数集

## 输出
- `out/convergence.csv`
- `out/fig_convergence.webp`

## 运行
```powershell
python experiments\E06_resolution_convergence\run.py
```

## 论文位置
§3.3 方法说明

## 约定
- 只读 原始数据（`HELIANG_ROOT`）（见 data/README.md），输出写本目录 `out/`；
- 参数改 `config.yaml`，不要改代码；
- 数字入稿前先进 `results/tables/`，再由 `tools/collect_numbers.py` 收进 `numbers.yaml`。
