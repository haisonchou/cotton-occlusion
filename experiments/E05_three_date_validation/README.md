# E05_three_date_validation

**三期无人机图像验证**

## 目的
6/30、7/30、9/30 的白色/绿色像素占比 vs 模型预测，验证冠层组成随脱叶的演化。

## 输入
- Visible&MultiSpecPhotos（20 张可见光）
- E01 的参数集

## 输出
- `out/three_date_validation.csv`

## 运行
```powershell
python experiments\E05_three_date_validation\run.py
```

## 论文位置
§4.5 表 3

## 约定
- 只读 原始数据（`HELIANG_ROOT`）（见 data/README.md），输出写本目录 `out/`；
- 参数改 `config.yaml`，不要改代码；
- 数字入稿前先进 `results/tables/`，再由 `tools/collect_numbers.py` 收进 `numbers.yaml`。
