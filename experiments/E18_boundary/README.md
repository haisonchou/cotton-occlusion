# E18_boundary

**多行/加长样地边界检查（C2）**

## 目的
比较参考 2×7 株样地与 4×7、2×14、4×14 株在沿行 90/60/45/30/15° 下的 OB，检验掠射角的边界效应。

## 输入
- E01 参数集（参考密度、打顶 15、完整冠层）

## 输出
- `out/boundary.csv`

## 运行
```powershell
python experiments\E18_boundary\run.py
```
