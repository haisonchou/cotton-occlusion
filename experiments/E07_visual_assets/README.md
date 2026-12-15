# E07_visual_assets

**三维可视化素材（面向 ICME 的多媒体属性）**

## 目的
每次渲染都同时保存图像，而不只是 CSV。论文的论点本身就是视觉性的：
相机看得到什么、看不到什么。

## 输出
| 文件 | 内容 |
|---|---|
| `results/figures/fig01_teaser.webp` | 三机位 × 两行（上：渲染；下：可见开铃掩码 + OB） |
| `results/figures/fig02_site_locator.webp` | 新疆区位示意图（Fig. 2，Natural Earth 边界） |
| `results/figures/fig02_sweep3.webp` | 参考冠层 90°/60°/15° 三俯仰紧凑版（Fig. 3） |
| `results/assets/defoliation_sequence.webp` | 脱叶 0/0.3/0.6/0.9 的正俯视序列 |
| `results/assets/organ_id_map.webp` | 器官实例 ID 图（可见性标签的来源） |
| `results/assets/orbit_nadir.gif` | 绕冠层 24 帧环拍（补充材料/演示用） |
| `results/assets/teaser_*_rgb.webp` / `_vis.webp` | 单张高分辨率面板 |

## 运行
```powershell
python experiments\E07_visual_assets\run.py
python experiments\E07_visual_assets\make_fig_sweep3.py
python experiments\E07_visual_assets\make_site_locator.py
```

## 说明
- 渲染用 512²，深度缓冲做 Lambert 伪光照（`depth_shading`），比纯色块更像三维；
- 相机几何与 E03 完全一致（距离 1.6 m、45° 视场），所以图上的 OB 与表格里的数一致；
- 参数取实测拓扑（E01 的 `topology="field"`）。
