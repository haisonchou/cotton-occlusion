# E11_joint_sensitivity

**联合参数抽样敏感性（B3）**

## 目的
把敏感性分析从单因素偏置扩展到 45° 与 30°，并用 60 个样本的拉丁超立方联合抽样
（叶长、节间长、叶倾角、果枝倾角，三档打顶均衡），报告分位数。

## 输入
- E01 的参数集

## 输出
- `out/joint_ob.csv` — 每个样本/位姿的 OB
- `out/joint_samples.csv` — 样本参数
- `out/joint_quantiles.csv` — 各位姿的 5/25/50/75/95 分位数

## 运行
```powershell
python experiments\E11_joint_sensitivity\run.py
```
