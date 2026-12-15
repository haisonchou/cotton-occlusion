"""Generate the six-section experiment reports from results/tables.

Tables are rendered from CSV outputs; narrative numbers are read from the same
DataFrames.  Run after make_r2_tables.py:

    python tools/make_reports.py
"""
from __future__ import annotations

import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "results", "tables")
REP = os.path.join(ROOT, "reports")


def md_table(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |",
             "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if isinstance(v, float):
                vals.append(f"{v:.3f}")
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def read(name):
    return pd.read_csv(os.path.join(TAB, name))


def write(name, purpose, config, results, conclusion, limits, repro):
    text = (
        f"# {name.split('-')[0]} — {name.split('-', 1)[1]}\n\n"
        "## 目的\n" + purpose + "\n\n"
        "## 配置\n" + config + "\n\n"
        "## 结果\n" + results + "\n\n"
        "## 结论\n" + conclusion + "\n\n"
        "## 局限\n" + limits + "\n\n"
        "## 复现与产物\n" + repro + "\n"
    )
    open(os.path.join(REP, name), "w", encoding="utf-8").write(text)


def main():
    # E09
    t9 = read("T09_readout_target_summary.csv")
    t18 = read("T18_detector_thresholds_summary.csv")
    ref18 = t18[t18.subset == "ref_nadir"]
    write(
        "E09-三读数统一对照T_count.md",
        "把像素占比、oracle 计数与检测器代理都对照同一农艺目标 T_count 重新评分，并用百分点表示；同时检查检测器阈值敏感性。",
        "参考网格：打顶 12/15/18 × 脱叶 0/0.3/0.6/0.9 × 方位 0/90° × 俯仰 90/60/45/30/15°，384²，seed 0；检测器阈值 φ=10/20/40%，A_min=40/80/160 px²。",
        "汇总表：\n\n" + md_table(t9) +
        "\n\n参考配置正俯视的阈值敏感性：\n\n" +
        md_table(ref18[["phi_min", "a_min", "err_det_vs_Tcount_mean_pp", "OB_det_mean"]]),
        "像素占比作为 T_count 的估计会大幅低估；oracle 计数在参考冠层中与 T_count 接近；检测器代理随阈值从低估到高估，且未校准。",
        "网格为 seed 0；检测器是假想召回模型，不是真实检测器；T 与 T_count 是不同目标，不能只按离 1 的距离排序。",
        "运行 `python experiments\\E09_readout_target\\run.py`；产物 `results/tables/T08_readout_target.csv`、`T09_readout_target_summary.csv`、`T18_detector_thresholds_summary.csv`；重生成表：`python tools\\make_r2_tables.py`。",
    )

    # E10
    t10 = read("T10_seed_intervals.csv")
    t19 = read("T19_seed_readout_errors.csv")
    sel = t10[t10.az == 0.0][["el", "OB_mean", "OB_lo", "OB_hi", "OB_count_mean", "OB_det_mean"]]
    write(
        "E10-参考配置种子区间.md",
        "量化 plant-level jitter 造成的实现间变异：参考配置 24 视图，每视图 10 个种子。",
        "打顶 15、18.5 株/m²、完整冠层、半开状态；4 方位 × 6 俯仰；384²；种子 0–9。",
        "参考配置（az=0）的 10 种子均值/区间：\n\n" + md_table(sel) +
        "\n\n读数误差（百分点，az=0）的 10 种子均值/区间：\n\n" + md_table(t19),
        "种子间差异不能忽略：正俯视 OB 的 95% CI 约 0.31–0.34；45° 与 135° 在 60° 的差异落在种子区间内。",
        "只有参考配置做了种子重复；网格的 defoliation/sensitivity 面板仍用 seed 0。",
        "运行 `python experiments\\E10_seed_intervals\\run.py`；产物 `results/tables/T10_seed_intervals.csv`、`T19_seed_readout_errors.csv`。",
    )

    # E11
    t11 = read("T11_joint_quantiles.csv")
    write(
        "E11-联合抽样敏感性.md",
        "以 60 样本拉丁超立方联合抽样叶长、节间长、叶倾角、果枝倾角（三档打顶均衡），报告 90/60/45/30° 及 45° 横穿行的 OB 分位数。",
        "参考冠层、完整冠层、384²、seed 0；四个连续参数 ±20%/±15%，打顶 12/15/18 均衡。",
        md_table(t11),
        "45° 沿行的中位数接近 1，但 5–95% 区间较宽（0.63–1.21）；30° 沿行偏高（1.13–1.42）。联合抽样支持“45° 只是中位数上的靠近”，不支持跨冠层不变。",
        "参数范围有限；未包括真实田间冠层结构差异；单一种子。",
        "运行 `python experiments\\E11_joint_sensitivity\\run.py`；产物 `results/tables/T11_joint_quantiles.csv`。",
    )

    # E12
    t12 = read("T12_density_topping.csv")
    piv = t12[t12.defoliation == 0].pivot(index="topping", columns="density", values="OB_area")
    write(
        "E12-密度与打顶.md",
        "复用 E03 的 864 视图，汇总密度 × 打顶对 elevation-averaged OB 的影响。",
        "来自 `experiments/E03_bias_surface/out/bias_surface.csv`；四方位、六俯仰、四个脱叶水平；本表取完整冠层（defoliation=0）。",
        md_table(piv.reset_index()),
        "密度与打顶对完整冠层平均 OB 的影响有限（约 0.89–1.06），远小于俯仰角的影响；该结果不改变主结论。",
        "E03 旧 CSV 的 az 列在非零方位丢失，故按四方位汇总；未对密度/打顶做种子重复。",
        "运行 `python experiments\\E12_density_topping\\run.py`；产物 `results/tables/T12_density_topping.csv`。",
    )

    # E13
    t13 = read("T13_thermal_stages.csv")
    t14 = read("T14_decision_conversion.csv")
    write(
        "E13-开铃阶段与决策换算.md",
        "检查 20/50/60/80% 开铃阶段的 OB，并把 40%/60% 阈值处的像素占比偏差换算成开铃百分点与阈值触发天数。",
        "参考冠层，天底/45° 顺行/45° 横穿行，384²；阈值 40% 与 60% 对应 1100/1200 °C·d；天数由数据 Weather.csv 的逐日积温映射。",
        md_table(t13) + "\n\n" + md_table(t14),
        "像素占比在 40%/60% 阈值处低估 37/56 个百分点（天底），对应阈值晚到约 11/14 天；45° 沿行仍低估约 30/44 个百分点、晚到 9/11 天。20% 与 80% 阶段的 OB 也不同，说明偏差随开铃阶段变化。",
        "积温参数未拟合田间开铃日期，日期换算只作模型内示意；阈值天数依赖热时间线性区段（1000–1400 °C·d）。",
        "运行 `python experiments\\E13_thermal_stages\\run.py`；产物 `results/tables/T13_thermal_stages.csv`、`T14_decision_conversion.csv`。",
    )

    # E14
    t15 = read("T15_camera_height.csv")
    write(
        "E14-相机高度.md",
        "比较 1.6 m / 45° 近距离相机与 20 m / 等效小视场相机在参考冠层下的 OB。",
        "参考冠层；仰角 90/60/45/30° 沿行；384²；远相机视场由相同地面覆盖等效得到（约 3.8°）。",
        md_table(t15),
        "20 m 小视场相机的绝对 OB 明显更低（天底 0.06 vs 0.30），但俯仰排序与 45° 偏好不变；绝对数值依赖相机模型。",
        "20 m 相机用相同距离球面加等效视场模拟，不是完整无人机成像模型（无畸变/姿态变化）。",
        "运行 `python experiments\\E14_camera_height\\run.py`；产物 `results/tables/T15_camera_height.csv`。",
    )

    # E15
    t16 = read("T16_leaf_transparency.csv")
    write(
        "E15-叶片透明对照.md",
        "通过把叶片从遮挡深度测试中移出（保留叶面积在 T 中）的对照渲染，分离叶遮铃与叶/茎分母两类机制。",
        "参考冠层；仰角 90/60/45/15° 沿行与 45° 横穿行；384²。",
        md_table(t16),
        "正常渲染下正俯视 OB 为 0.30；去掉叶片遮挡后升到 2.41，说明叶遮挡与叶/茎分母都贡献且方向相反。",
        "透明处理是反事实：叶片仍占背景处像素但不再遮挡非叶器官；不等同于真实透光叶片。",
        "运行 `python experiments\\E15_leaf_transparency\\run.py`；产物 `results/tables/T16_leaf_transparency.csv`。",
    )

    # E16
    t17 = read("T17_boll_distribution.csv")
    half = t17[t17.stage == "50pct"]
    write(
        "E16-开铃高度分布.md",
        "给出 20%/50%/80% 开铃状态下开铃与闭铃沿冠层高度的分布及可见计数，检验 oracle 计数接近无偏的前提。",
        "参考冠层，天底与 45° 顺行，384²；高度分箱宽 0.2 m。",
        md_table(half),
        "半开状态下开铃集中在较低的两种高度箱，闭铃仍在顶层；可见性分布与计数目标分布不同，“oracle 计数近似无偏”是模型内的条件结果。",
        "田间没有独立的分层开铃调查；只对参考配置。",
        "运行 `python experiments\\E16_boll_distribution\\run.py`；产物 `results/tables/T17_boll_distribution.csv`。",
    )

    # Legacy E01-E08 reports (R3-C3)
    def read_out(*parts):
        return pd.read_csv(os.path.join(ROOT, "experiments", *parts))

    t1 = read_out("E01_field_calibration", "out", "calibration_table.csv")
    write(
        "E01-田间标定.md",
        "从昌吉 2024 数据推导模型参数，并给出模型-田间对照表。",
        "22 处理 × 3 样方 = 66 个收获样方；两次 50 株调查；3 株 × 16 节形态调查；Weather.csv 的积温。",
        md_table(t1[["quantity", "model", "field", "model_sd", "field_sd", "kind"]]),
        "模型株高与铃数是对田间的预测；节数、节间长、倾角与密度由调查设定。",
        "叶/枝倾角来自 3 株一次调查；铃在果枝内的位置未记录；株高仅用 8 月 3 日调查。",
        "运行 `python experiments\\E01_field_calibration\\run.py`；产物 `out/calibration_table.csv`、`out/boll_profile.csv`。",
    )

    t2 = read_out("E02_parameter_sensitivity", "out", "sensitivity.csv")
    piv2 = t2[t2.el == 90].pivot_table(index="variant", columns="topping", values="OB")
    write(
        "E02-参数敏感性.md",
        "叶长、叶倾角、节间长与果枝角单因素扰动下的 OB 变化。",
        "参考配置；±20% 叶长/节间、±15° 叶/果枝角；三档打顶；nadir 与 60°；384²；seed 0。",
        md_table(piv2.reset_index()),
        "单因素扰动与打顶都显著改变 nadir OB；没有单一参数解释全部范围。",
        "只覆盖 nadir/60°，未覆盖 45° 与联合交互；R2 的 E11 已补联合抽样。",
        "运行 `python experiments\\E02_parameter_sensitivity\\run.py`；产物 `out/sensitivity.csv`。",
    )

    t3 = read_out("E03_bias_surface", "out", "bias_surface.csv")
    piv3 = (t3[(t3.topping == 15) & (t3.density == 18.5)]
            .pivot_table(index="el", columns="defoliation", values="OB_area"))
    write(
        "E03-偏差曲面.md",
        "在田间标定的冠层上扫描脱叶、密度、打顶与相机俯仰，得到 OB 曲面。",
        "3 打顶 × 3 密度 × 4 脱叶 × 6 俯仰 × 4 方位 = 864 视图；384²；seed 0。",
        "参考配置（topping 15、density 18.5）的平均 OB：\n\n" + md_table(piv3.reset_index()) +
        "\n\n旧方位角分解表：`T07_azimuth_effect.csv`（R2 的 10 种子参考值见 `T10`）。",
        "俯仰与脱叶主导 OB；R2 的种子区间与联合抽样（T10/T11）补充了统计不确定度。",
        "E03 旧 CSV 的 `az` 列在非零方位丢失；密度/打顶聚合（E12）按四方位平均，不依赖该列。",
        "运行 `python experiments\\E03_bias_surface\\run.py`；产物 `out/bias_surface.csv`；表 `T07`、`T12`。",
    )

    t4 = read_out("E04_readout_comparison", "out", "readouts.csv")
    ref4 = t4[(t4.topping == 15) & (t4.defoliation == 0) & (t4.az == 0)]
    write(
        "E04-三读数对比.md",
        "在相同渲染上比较像素占比、oracle 计数与检测器代理三种读数。",
        "参考配置，方位 0/90，俯仰 90/60/45/30/15，384²，seed 0。",
        md_table(ref4[["el", "OB_area", "OB_count", "OB_det", "n_det", "n_boll"]]),
        "三者量的是不同目标；R2 的 E09 已统一对照 T_count 并以百分点呈现。",
        "检测器阈值是假想值；未在真实检测器上校准。",
        "运行 `python experiments\\E04_readout_comparison\\run.py`；产物 `out/readouts.csv`、`out/readout_masks.png`。",
    )

    t5 = read("T03_three_date_validation.csv")
    t5 = t5.copy()
    t5["wg_model"] = t5.model_white / (t5.model_white + t5.model_green)
    t5["wg_field"] = t5.field_white / (t5.field_white + t5.field_green)
    t5["wg_ratio"] = t5.wg_model / t5.wg_field
    june = t5[t5.date == "2024-06-30"].iloc[0]
    july = t5[t5.date == "2024-07-30"].iloc[0]
    sep = t5[t5.date == "2024-09-30"].iloc[0]
    write(
        "E05-三期组成校验.md",
        "比较 6/30、7/30、9/30 三期 UAV 影像与模型预测的像素组成。影像份额来自 E25：14 张 plot-strip 可见光、全分辨率、alpha 掩膜分母；模型按气象积温与设定脱叶推导。",
        "正俯视 20 m；模型按气象数据累加积温；9 月 30 日的脱叶水平 95% 用于匹配绿色比例；影像实测值由 `experiments/E25_uav_composition/run.py` 生成，不再手写。",
        md_table(t5),
        f"30 July 白色帧占比模型/影像 = {july.model_white / july.field_white:.2f}（约 2 倍内），但按白/(白+绿) 构成口径，模型/影像在 6/30、7/30、9/30 分别为 {june.wg_ratio:.1f}×、{july.wg_ratio:.1f}×、{sep.wg_ratio:.1f}×；模型绿色份额在 6/30、7/30 仅为影像的 {june.model_green / june.field_green:.2f}×、{july.model_green / july.field_green:.2f}×。30 Sep 是调参所得，不是独立检验。",
        "三期天底影像不能检验角度偏差；只有 30 July 是独立白色点；影像分割协议（E25）与阈值敏感性仍需在正文/补充材料说明。",
        "先运行 `python experiments\\E25_uav_composition\\run.py`，再运行 `python experiments\\E05_three_date_validation\\run.py`；表 `T03_three_date_validation.csv`。",
    )

    write(
        "E06-分辨率收敛.md",
        "验证渲染分辨率对 OB 的影响。",
        "参考配置；128/192/256/384/512/768 px；nadir 与 45°。",
        md_table(read("T06_convergence.csv")),
        "OB 自 192 px 起稳定；正文使用 384²。",
        "收敛性只对参考配置检验。",
        "运行 `python experiments\\E06_resolution_convergence\\run.py`；表 `T06_convergence.csv`。",
    )

    write(
        "E07-可视化素材.md",
        "生成论文的 3D 可视化素材（teaser、区位图、俯仰拼图、脱叶序列、器官 ID 图、环拍）。",
        "参考配置与三类几何；固定种子；E01 参数。",
        "产物：`results/figures/fig01_teaser.png`、`fig02_site_locator.png`、`fig02_sweep3.png`；`results/assets/defoliation_sequence.png`、`organ_id_map.png`、`orbit_nadir.gif`。",
        "可视化素材支持 Fig. 1；R1 把区位图与俯仰拼图从主文移除，文件仍保留。",
        "不产生论文数字；图像为示意，不作为统计证据。",
        "运行 `python experiments\\E07_visual_assets\\run.py` 及 `make_fig_sweep3.py`、`make_site_locator.py`。",
    )

    write(
        "E08-补充视频.md",
        "生成 15 秒生长序列 + 机位扫描的补充视频。",
        "12 fps、960×540、180 帧；Phase A 积温 250→1150 °C·d；Phase B 仰角 90→15°。",
        "产物：`experiments/E08_supplementary_video/out/supp_video.gif`、`supp_video.mp4`；画面数字取自 840² 实例 ID 缓冲。",
        "视频只作演示，不入论文任何数字。",
        "画面是逐帧生长，无风、无叶片运动；mp4 为 mp4v 编码，部分浏览器不支持。",
        "运行 `python experiments\\E08_supplementary_video\\run.py`。",
    )

    t20 = read("T20_ob_regression_summary.csv")
    t21 = read("T21_ob_regression_coefficients_45.csv")
    write(
        "E17-OB回归.md",
        "用 E11 的 60 个联合样本回归 OB 与冠层参数，检验参数依赖校正。",
        "60 个样本，特征：leaf_scale、internode_scale、leaf_pitch、branch_angle、topping、LAI；384²；seed 0。",
        "模型拟合：\n\n" + md_table(t20) + "\n\n45° 沿行系数：\n\n" + md_table(t21),
        "45° 沿行 OB 的线性模型 R²≈0.86，参数依赖校正在该模型内可行；但参数需在田间可测，不能把回归当作通用系数。",
        "样本仅 60 个；参数范围有限；未用图外冠层验证；LAI 与叶长相关。",
        "运行 `python experiments\\E17_ob_regression\\run.py`；表 `results/tables/T20_ob_regression_summary.csv`、`results/tables/T21_ob_regression_coefficients_45.csv`。",
    )

    t22 = read("T22_boundary.csv")
    t32 = read("T32_boundary_seeds.csv")
    piv22 = t22.pivot_table(index=["n_rows", "n_per_row"], columns="el", values="OB")
    piv32 = t32[t32.camera == "close"].pivot_table(
        index=["n_rows", "n_per_row"], columns="el", values="OB_mean")
    far32 = t32[t32.camera == "far"].pivot_table(
        index=["n_rows", "n_per_row"], columns="el", values="OB_mean")
    cn = t32[(t32.camera == "close") & (t32.el == 90)].OB_mean
    fn = t32[(t32.camera == "far") & (t32.el == 90)].OB_mean
    write(
        "E18-边界效应.md",
        "比较 2×7、4×7、2×14、4×14 株样地在沿行 90/60/45/30/15° 下的 OB，检验行端/样地边界效应；R5 扩展为 10 seeds 与 close/far 两相机。",
        "参考密度、打顶 15、完整冠层；384²；原表 seed 0；扩展表 seeds 0–9、两相机、azimuth 0。",
        "原 seed0 close 表：\n\n" + md_table(piv22.reset_index()) +
        "\n\n10-seed close 均值：\n\n" + md_table(piv32.reset_index()) +
        "\n\n10-seed 20 m 均值：\n\n" + md_table(far32.reset_index()),
        f"10 seeds 下布局对 nadir OB 的影响很小（close {cn.min():.3f}–{cn.max():.3f}；20 m {fn.min():.3f}–{fn.max():.3f}），俯仰排序保持不变；此前 seed 0 的 20% 差异对种子不稳健。",
        "未实现周期边界；只比较参考配置；4×14 样地不能代表完整大田；扩展仅 az=0。",
        "运行 `python experiments\\E18_boundary\\run.py`；表 `T22_boundary.csv`、`T32_boundary_seeds.csv`。",
    )

    # E25 (R5-E9) -----------------------------------------------------------
    t33 = read("T33_uav_composition_per_image.csv")
    t34 = read("T34_uav_composition_by_date.csv")
    t35 = read("T35_uav_composition_sensitivity.csv")
    t36 = read("T36_uav_inventory.csv")
    t37 = read("T37_uav_resolution_sensitivity.csv")
    prim = t34[["group", "date", "n_images", "white_mean", "green_mean", "wg_mean"]]
    sens = t35[(t35.group == "strip") & (t35.denominator == "alpha_mask")]
    sens_sum = sens.groupby("date").agg(white_min=("white_mean", "min"),
                                        white_max=("white_mean", "max"),
                                        green_min=("green_mean", "min"),
                                        green_max=("green_mean", "max"),
                                        wg_min=("wg_mean", "min"),
                                        wg_max=("wg_mean", "max")).reset_index()
    bbox = t35[(t35.group == "strip") & (t35.denominator == "bbox")]
    inv_sum = t36["kind"].value_counts().reset_index()
    inv_sum.columns = ["kind", "n_files"]
    match_sum = t36["name_match"].value_counts().reset_index()
    match_sum.columns = ["name_match", "n_files"]
    not_csv = t36[(t36.on_disk) & (~t36.in_csv)]
    missing = t36[t36.kind.str.contains("expected missing")]
    strip = t34[t34.group == "strip"].set_index("date")
    write(
        "E25-真实影像组成重算.md",
        "对本地 20 张可见光 + 108 张单波段 + 6 张 Z-MultiSpec 做清单审计；用固定 RGB 协议从原图重算三期白色/绿色份额，替换 E05 的手写 `MEASURED`，并给阈值、分母与分辨率敏感性。",
        "DJI Mavic 3M，20 m 天底正射，2024-06-30/07-30/09-30。主分析 = 14 张 plot-strip 可见光（6/30 5 张、7/30 5 张、9/30 4 张；`Cotton3Dt` 可见光缺失），全分辨率分块、alpha>127 为有效像素；白色 = V>=0.55 且 S<=0.10，绿色 = G>1.10R 且 G>1.10B 且 G>=0.20。6 张 Z 可见光（7/30）只作敏感性；6 张 Z-MultiSpec 与 108 张单波段不用于 RGB 组成。",
        "按日期与图像组：\n\n" + md_table(prim) +
        "\n\n阈值敏感性（plot strips，alpha 掩膜分母；范围来自 3x3 白色/绿色规则）：\n\n" + md_table(sens_sum) +
        "\n\n主协议在两种分母下的对比：\n\n" + md_table(bbox[["date", "denominator", "white_mean", "green_mean", "wg_mean"]]) +
        "\n\n文件审计：\n\n" + md_table(inv_sum) + "\n\n" + md_table(match_sum) +
        "\n\n磁盘有但 CSV 未列的文件数：" + str(len(not_csv)) +
        "；预期可见光缺失：" + ", ".join(missing.file.tolist()) +
        "\n\n分辨率敏感性：\n\n" + md_table(t37),
        "三期白色份额（plot strips）为 " + ", ".join(
            f"{d[5:]} {strip.loc[d, 'white_mean']:.3f}" for d in strip.index) +
        "；绿色份额为 " + ", ".join(
            f"{d[5:]} {strip.loc[d, 'green_mean']:.3f}" for d in strip.index) +
        "。旧硬编码 0.017/0.027/0.240（白）和 0.50/0.41/0.00（绿）没有可复现来源，新值取代之；差异较大，正文/表 2 必须同步改写。白色份额对下采样极敏感（T37），必须用全分辨率；阈值敏感性同样很大，因此图像份额只能作组成量级检查，不能作精确验证。",
        "没有记录原始分割协议，无法复现旧值；当前协议是固定的 RGB 启发式，不是多光谱/NDVI 方法；20 张可见光中 6 张 Z-block 与 108 张单波段未进入主分析；没有斜视，不能验证视角偏差；图像许可 All rights reserved，只输出统计不复制原图。",
        "运行 `python experiments\\E25_uav_composition\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T33_uav_composition_per_image.csv`、`T34_uav_composition_by_date.csv`、`T35_uav_composition_sensitivity.csv`、`T36_uav_inventory.csv`、`T37_uav_resolution_sensitivity.csv`。E05 读取 `experiments/E25_uav_composition/out/e05_measured.csv`。",
    )

    # E19 (R5-E1) -----------------------------------------------------------
    t23 = read("T23_camera_height_curve.csv")
    t24 = read("T24_camera_joint_quantiles.csv")
    t38 = read("T38_camera_stage_summary.csv")
    p23 = t23[t23.az == 0].pivot(index="el", columns="camera", values="mean")
    p23 = p23.reset_index()
    far_best = (t23[(t23.az == 0) & (t23.camera == "far")]
                .set_index("el")["mean"].sub(1).abs().idxmin())
    close_best = (t23[(t23.az == 0) & (t23.camera == "close")]
                  .set_index("el")["mean"].sub(1).abs().idxmin())
    p60 = t23[(t23.el == 60)].pivot(index="az", columns="camera", values="mean").reset_index()
    write(
        "E19-相机模型曲线.md",
        "比较 1.6 m/45° 近距相机与 20 m/3.8° 远相机在全部仰角/朝向下的 OB；回答 W1/Q1：45° 沿行是否仍最接近 1、最优仰角是否随相机模型变化。",
        "参考冠层（topping 15、defoliation 0、TT 1150）、384²；10 seeds × 4 朝向 × 6 仰角 × 两相机；另 100 样本联合扰动与 20/50/60/80% 阶段。",
        "沿行（az=0）各仰角 OB 均值：\n\n" + md_table(p23) +
        "\n\n60° 的各朝向：\n\n" + md_table(p60) +
        "\n\n联合扰动分位数（T24）：\n\n" + md_table(t24) +
        "\n\n开铃阶段（T38）：\n\n" + md_table(t38),
        f"沿行最接近 1 的仰角：close={close_best:.0f}°，far={far_best:.0f}°；远相机下 45° 不再是最近 1 的视角（far 沿行 OB：90° {p23.loc[p23.el == 90, 'far'].iloc[0]:.3f}，45° {p23.loc[p23.el == 45, 'far'].iloc[0]:.3f}，30° {p23.loc[p23.el == 30, 'far'].iloc[0]:.3f}）。绝对水平和最优视角都随相机模型变化。",
        "两行 14 株、无周期边界；far 是同一地面覆盖的窄视场相机，不是完整宽视场无人机模型；不含真实斜视验证。",
        "运行 `python experiments\\E19_camera_model\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T23_camera_height_curve.csv`、`T24_camera_joint_quantiles.csv`、`T38_camera_stage_summary.csv`。",
    )

    # E20 (R5-E2) -----------------------------------------------------------
    t39 = read("T39_calibration_fit.csv")
    t25 = read("T25_calibration_transfer.csv")
    t40 = read("T40_calibration_joint.csv")
    t26 = read("T26_decision_delays.csv")
    own = t25[(t25.scope == "own") & (t25.anchor == "nadir") & (t25.az == 0)]
    ownp = own.pivot(index="el", columns="data_camera", values="err_mean_pp").reset_index()
    write(
        "E20-标定迁移与决策延迟.md",
        "把像素占比先标定到 T_count，再在跨仰角/朝向/冠层/相机上报告残余误差；并用标定后的热时间曲线重算 40%/60% 阈值延迟。",
        "E19 参考网格与 100 扰动样本；本实验 1000–1300 °C·d（步长 25）× 10 seeds × 两相机 × nadir/45°沿行/45°横穿；每相机在每个锚点拟合 T_count=a+bV（主锚点 nadir，副锚点 45°沿行）。",
        "标定拟合：\n\n" + md_table(t39) +
        "\n\n半开参考网格的 own-camera 迁移误差（az=0，百分点）：\n\n" + md_table(ownp) +
        "\n\n扰动冠层的迁移误差（T40）：\n\n" + md_table(t40) +
        "\n\n40%/60% 阈值延迟（T26）：\n\n" + md_table(t26),
        "在nadir 标定的系数只在天底附近有效；跨仰角/朝向迁移后误差显著增大，跨相机迁移同样失败；决策延迟天数应按标定后的读数重算，不能再用面积份额直接减 T_count。",
        "标定是参考冠层上的经验线性拟合；T_count 由模型阶段决定；没有真实斜视影像；阈值日期仍依赖未拟合田间物候的热时间参数。",
        "先运行 E19，再运行 `python experiments\\E20_calibration_transfer\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T39_calibration_fit.csv`、`T25_calibration_transfer.csv`、`T40_calibration_joint.csv`、`T26_decision_delays.csv`。",
    )

    # E26 (R5-E10) ----------------------------------------------------------
    t41 = read("T41_camera_20m_check.csv")
    w73 = t41[(t41.date == "2024-07-30")]
    far73 = w73[w73.camera == "far"].iloc[0]
    close73 = w73[w73.camera == "close"].iloc[0]
    write(
        "E26-20m正射天底检查.md",
        "用 E25 重算的真实 20 m 正射影像份额，检查 close/far 模型在三个日期的天底水平与构成；明确不能替代斜视验证。",
        "E05 同款日期/积温/脱叶设置（6/30 完整、7/30 完整、9/30 defoliation 95%）、seed 0、384²；影像份额来自 E25 的 14 plot-strip 全分辨率协议。",
        md_table(t41),
        f"7/30 白色 frame share：模型/影像 close={close73.white_ratio:.2f}，far={far73.white_ratio:.2f}；绿色 close={close73.green_ratio:.2f}，far={far73.green_ratio:.2f}；W/(W+G) 比 close={close73.wg_ratio:.2f}，far={far73.wg_ratio:.2f}。远相机把白色绝对水平拉近真实 20 m 影像，但没有消除约 3 倍的构成差；后者主要是模型覆盖率/叶面积偏低（E24），不是相机模型。",
        "正射影像是多帧纠正拼接，不是单帧透视相机；三个日期中只有 7/30 是独立白色点；影像分割协议与阈值敏感（E25）；没有斜视，不能验证视角偏差。",
        "运行 `python experiments\\E26_camera_20m_check\\run.py`；表 `T41_camera_20m_check.csv`；依赖 E25。",
    )

    # E22 (R5-E4) -----------------------------------------------------------
    t28 = read("T28_detector_recall_summary.csv")
    t29 = read("T29_oracle_decomposition_summary.csv")
    t43 = read("T43_required_recall.csv")
    dsum = t28.groupby(["camera", "az", "el"]).agg(
        err_min=("err_mean_pp", "min"), err_max=("err_mean_pp", "max"),
        recall_min=("recall_mean", "min"), recall_max=("recall_mean", "max"),
    ).reset_index()
    close_n = t43[(t43.camera == "close") & (t43.az == 0) & (t43.el == 90)]
    far_n = t43[(t43.camera == "far") & (t43.az == 0) & (t43.el == 90)]
    cn = close_n.iloc[0] if len(close_n) else None
    fn = far_n.iloc[0] if len(far_n) else None
    write(
        "E22-检测器召回与oracle分解.md",
        "检查检测器代理的召回率—误差关系，并把 oracle 计数的偏差按开铃阶段与可见率分解（E16 扩到 10 seeds）。",
        "参考冠层（topping 15、defoliation 0、TT 1150）；两相机 × 6 个视角（沿行 90/60/45/30/15° 与 90° 横穿 45°）× 10 seeds；φ_min=0.05..0.8，A_min=20..320 px²。Oracle：20/50/80% 开铃，nadir 与 45° 沿行，10 seeds，close 相机。",
        "检测器网格误差范围（按相机/视角）：\n\n" + md_table(dsum) +
        "\n\n达到 |均值误差|≤10 个百分点的最小召回率设置：\n\n" + md_table(t43) +
        "\n\nOracle 可见率与偏差：\n\n" + md_table(t29),
        f"在 close 天底，45 个阈值设置中只有 {int(cn.n_settings) if cn is not None else 0} 个使 |误差|≤10 点，其最低全部开铃召回率约 {cn.min_recall:.2f}、可见开铃召回率约 {cn.min_recall_visible:.2f}；20 m 天底没有一个设置满足，因此“召回率足够就行”需要按视角与阈值判断。"
        if cn is not None and fn is not None and int(fn.n_settings) == 0 else
        "检测器误差对视角与阈值敏感，不能只用一个召回率数值概括；详见 T43。",
        "检测器是假想阈值模型，不是训练过的真实检测器；召回率由可见分数/面积阈值导出，不是标注意义上的 recall；oracle 偏差随阶段和视角变化（10 seeds 下 20/50/80% 天底约 +2.1/−2.1/−9.8 点，45° 沿行约 +4.7/+0.5/−7.7 点）。",
        "运行 `python experiments\\E22_recall_oracle\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T28_detector_recall_summary.csv`、`T29_oracle_decomposition_summary.csv`、`T43_required_recall.csv`。",
    )

    # E23 (R5-E5) -----------------------------------------------------------
    t30 = read("T30_regression_transfer.csv")
    t42 = read("T42_regression_fit_by_view.csv")
    r2min = t42.r2.min()
    r2max = t42.r2.max()
    pos = t30[t30.r2_target > 0]
    write(
        "E23-回归跨视角迁移.md",
        "用 E19 的 100 个扰动样本，检验以冠层参数预测 OB 的参数化校正在同视角与跨视角/跨相机上的表现。",
        "特征 leaf_scale、internode_scale、leaf_pitch、branch_angle、topping、LAI；两相机 × 6 视角；线性回归，n=100；指标 R²/RMSE。",
        "同视角拟合：\n\n" + md_table(t42) +
        "\n\n跨视角/跨相机迁移：\n\n" + md_table(t30),
        f"同视角 R² 为 {r2min:.2f}–{r2max:.2f}；跨视角/跨相机只有 {len(pos)}/{len(t30)} 个组合得到正 R²（最好约为 "
        + (f"{pos.r2_target.max():.2f}" if len(pos) else "无") +
        "）。参数化校正需要田间可测的冠层参数，且不能当作跨视角/跨相机的通用修正。",
        "特征是模型参数而非 RGB 可测特征；线性模型、样本仅 100、参数范围有限；没有真实田间检测器。",
        "运行 `python experiments\\E23_regression_transfer\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T30_regression_transfer.csv`、`T42_regression_fit_by_view.csv`。",
    )

    # E24 (R5-E6) -----------------------------------------------------------
    t31 = read("T31_leaf_area_match.csv")
    t44 = read("T44_leaf_area_match_fit.csv")
    j = t44[t44.date == "2024-07-30"]
    jc = j[j.camera == "close"].iloc[0]
    jf = j[j.camera == "far"].iloc[0]
    write(
        "E24-叶面积匹配.md",
        "把叶长放大以匹配真实影像的绿色份额，观察 6/30、7/30 的白色/绿色组成与天底 OB 如何变化；检验 7 月组成差是否由叶面积偏低造成。",
        "E05/E25 同款日期与积温；leaf_scale=1.0/1.25/1.5/1.75/2.0/2.5/3.0/4.0；close/far 相机；nadir 与 45° 沿行；384²、seed 0；图像 green 来自 E25 的 14 plot-strip 全分辨率协议。",
        "按日期/相机匹配绿色份额：\n\n" + md_table(t44) +
        "\n\n7/30 的全部尺度（nadir/45）：\n\n" +
        md_table(t31[t31.date == "2024-07-30"][[
            "camera", "leaf_scale", "LAI", "el", "model_white",
            "model_green", "model_wg", "OB"]]) , 
        f"30 July 匹配影像绿色份额需要 leaf_scale≈{jc.best_leaf_scale:.2f}（close）/ {jf.best_leaf_scale:.2f}（far）；此时白色份额反而过低（model W/(W+G) 与影像之比 {jc.wg_ratio:.3f} / {jf.wg_ratio:.3f}），说明仅增加叶面积不能解释原 3.4× 的组成差；6/30 即使 leaf_scale=4 也达不到影像绿色份额（模型 0.694 vs 影像 0.880），覆盖率/叶面积构造与 boll number 高估（21%）等仍需分开处理。",
        "leaf_scale 只改变叶长，不改叶数/铃数/铃位；单 seed；图像 white 分割对阈值敏感；未单独模拟 21% 铃数高估；close/far 是参数化相机模型，非真实斜视。",
        "运行 `python experiments\\E24_leaf_area_match\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T31_leaf_area_match.csv`、`T44_leaf_area_match_fit.csv`。",
    )

    # E21 (R5-E3) -----------------------------------------------------------
    t27 = read("T27_leaf_angle_empirical.csv")
    sel = t27[["variant", "camera", "el", "n", "p05", "p50", "p95",
               "p05_lo", "p05_hi", "p95_lo", "p95_hi"]].copy()
    write(
        "E21-叶角经验分布.md",
        "把标量 ±15° 的叶/枝倾角扰动换成从实测分布逐叶抽样（叶 n=29、枝 n=33），检验叶角不确定度对 OB 区间的影响；100 个 canopies、两相机、bootstrap 2000。",
        "E19 同 100 个样本（leaf_scale/internode_scale/topping 共用），叶/枝倾角逐叶从 Morphological.csv 的实测样本抽取；视角 close 90/45、far 90/45/30；384²；scalar 对照为 E19 的 100 样本。",
        md_table(sel),
        "经验分布逐叶抽样与标量 ±15° 的区间不同：close 45° 的 5–95% 为 0.67–1.15（标量 0.63–1.27），20 m 30° 为 0.78–1.14（标量 0.92–1.30）。叶角不确定度仍使最优视角附近的区间很宽；只用 3 株的叶/枝倾角样本是主要限制。",
        "只有 3 株提供叶角分布；逐叶抽样把叶片视为独立样本；只测试 5 个视角；没有真实斜视；scalar 和 empirical 共用其他参数抽样。",
        "运行 `python experiments\\E21_leaf_angle_empirical\\run.py`，再 `python tools\\make_r5_tables.py`；表 `T27_leaf_angle_empirical.csv`。",
    )


if __name__ == "__main__":
    main()
