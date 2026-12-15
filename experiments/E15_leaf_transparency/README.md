# E15_leaf_transparency

**叶片透明对照（B8）**

## 目的
把“叶片遮挡棉铃”与“叶/茎进入分母”两种机制分开：正常渲染 vs 非叶器官
不受叶片遮挡的对照渲染。T 不变（仍按全部器官面积），叶片只在非叶器官之后可见时进入图像。

## 输入
- E01 参数集（参考配置：打顶 15、18.5 株/m²、完整冠层）

## 输出
- `out/leaf_transparency.csv`

## 运行
```powershell
python experiments\E15_leaf_transparency\run.py
```
