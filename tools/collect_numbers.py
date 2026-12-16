"""Rebuild results/numbers.yaml from the experiment tables.

Only the aggregates listed in SPEC are recomputed; every other entry is kept as
is (so hand-written status/notes survive).  Aggregates that cannot be computed
because a table is missing are marked status: missing.

    python tools/collect_numbers.py
"""

from __future__ import annotations

import os

import pandas as pd
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YAML = os.path.join(ROOT, "results", "numbers.yaml")
TABLES = os.path.join(ROOT, "results", "tables")


def t(name):
    path = os.path.join(TABLES, name)
    return pd.read_csv(path) if os.path.exists(path) else None


def main():
    with open(YAML, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    nums = doc["numbers"]

    def put(key, value, source, fmt="%.3f", note=None):
        e = nums.get(key, {})
        e.update(dict(value=round(float(value), 4), fmt=fmt, source=source))
        if e.get("status") in (None, "missing"):
            e["status"] = "final"
        if note:
            e["note"] = note
        nums[key] = e

    # --- E05 three-date validation -----------------------------------------
    v = t("T03_three_date_validation.csv")
    if v is not None:
        for _, r in v.iterrows():
            tag = str(r["date"])[5:7] + str(r["date"])[8:10]
            put(f"valid.white.{tag}.model", r["model_white"], "E05")
            put(f"valid.white.{tag}.field", r["field_white"], "E05")
            put(f"valid.green.{tag}.model", r["model_green"], "E05")
            put(f"valid.green.{tag}.field", r["field_green"], "E05")
        put("valid.wg.0930.model",
            v[v["date"] == "2024-09-30"]["model_w_over_wg"].iloc[0], "E05", "%.3f")
        for _, r in v.iterrows():
            tag = str(r["date"])[5:7] + str(r["date"])[8:10]
            wgm = r["model_white"] / (r["model_white"] + r["model_green"])
            wgf = r["field_white"] / (r["field_white"] + r["field_green"])
            put(f"valid.wg.{tag}.model", wgm, "E05", "%.3f")
            put(f"valid.wg.{tag}.field", wgf, "E05", "%.3f")
            put(f"valid.wg.{tag}.ratio", wgm / wgf, "E05", "%.1f")
        print(f"E05: {len(v)} rows -> valid.*")
    else:
        print("E05: missing table T03_three_date_validation.csv")

    # --- E01 field/model spreads -------------------------------------------
    cal = os.path.join(ROOT, "experiments", "E01_field_calibration", "out",
                       "calibration_table.csv")
    if os.path.exists(cal):
        c = pd.read_csv(cal)
        spec = {
            "plant height (m)": [("model_sd", "calib.height.model.sd", "%.2f"),
                                 ("field_sd", "calib.height.field.sd", "%.2f")],
            "bolls per plant": [("model_sd", "calib.bolls.model.sd", "%.1f"),
                                ("field_sd", "calib.bolls.field.sd", "%.1f")],
            "fruiting branches per plant": [("model_sd", "calib.branches.model.sd", "%.1f"),
                                            ("field_sd", "calib.branches.field.sd", "%.1f")],
            "internode length (cm)": [("field_sd", "calib.internode.field.sd", "%.1f")],
            "leaf inclination (deg)": [("field_sd", "calib.leaf_angle.field.sd", "%.1f"),
                                       ("field_iqr", "calib.leaf_angle.field.iqr", "%.0f")],
            "branch inclination (deg)": [("field_sd", "calib.branch_angle.field.sd", "%.1f"),
                                         ("field_iqr", "calib.branch_angle.field.iqr", "%.0f")],
            "density (plants m-2)": [("field_sd", "calib.density.field.sd", "%.1f")],
            "open boll fraction at harvest": [("model_sd", "calib.open_model.sd", "%.2f"),
                                              ("field_sd", "calib.open_field.sd", "%.2f")],
        }
        for _, r in c.iterrows():
            for col, key, fmt in spec.get(r["quantity"], []):
                if pd.notna(r.get(col)):
                    put(key, r[col], "E01", fmt)
        print(f"E01: {len(spec)} rows -> calib.*.sd / iqr")
    else:
        print("E01: missing table calibration_table.csv")

    # --- R2: seed intervals, readout errors, joint sensitivity, camera, leaf ---
    def read_tbl(name):
        path = os.path.join(TABLES, name)
        return pd.read_csv(path) if os.path.exists(path) else None

    t10 = read_tbl("T10_seed_intervals.csv")
    if t10 is not None:
        def r10(az, el):
            return t10[(t10.az == az) & (t10.el == el)].iloc[0]

        r = r10(0.0, 90.0)
        put("ob.seed.nadir", r.OB_mean, "E10", "%.2f")
        put("ob.seed.nadir.lo", r.OB_lo, "E10", "%.2f")
        put("ob.seed.nadir.hi", r.OB_hi, "E10", "%.2f")
        put("ob.seed.nadir.bollrestricted", r.OBb_mean, "E10", "%.2f")
        put("ob.seed.nadir.bollrestricted.lo", r.OBb_lo, "E10", "%.2f")
        put("ob.seed.nadir.bollrestricted.hi", r.OBb_hi, "E10", "%.2f")
        put("ob.seed.nadir.count", r.OB_count_mean, "E10", "%.2f")
        put("ob.seed.nadir.count.lo", r.OB_count_lo, "E10", "%.2f")
        put("ob.seed.nadir.count.hi", r.OB_count_hi, "E10", "%.2f")
        put("ob.seed.nadir.det", r.OB_det_mean, "E10", "%.2f")
        put("ob.seed.nadir.det.lo", r.OB_det_lo, "E10", "%.2f")
        put("ob.seed.nadir.det.hi", r.OB_det_hi, "E10", "%.2f")
        for el in (45.0, 15.0):
            rr = r10(0.0, el)
            tag = {45.0: "el45", 15.0: "el15"}[el]
            put(f"ob.seed.{tag}", rr.OB_mean, "E10", "%.2f")
            put(f"ob.seed.{tag}.lo", rr.OB_lo, "E10", "%.2f")
            put(f"ob.seed.{tag}.hi", rr.OB_hi, "E10", "%.2f")
        for az in (0.0, 45.0, 90.0, 135.0):
            rr = r10(az, 60.0)
            tag = int(az)
            put(f"ob.seed.el60.az{tag}", rr.OB_mean, "E10", "%.2f")
        put("ob.seed.ratio.across_over_along.60",
            r10(90.0, 60.0).OB_mean / r10(0.0, 60.0).OB_mean, "E10", "%.1f")
        put("ob.seed.el60.az0.lo", r10(0.0, 60.0).OB_lo, "E10", "%.2f")
        put("ob.seed.el60.az0.hi", r10(0.0, 60.0).OB_hi, "E10", "%.2f")
        print("E10: seed intervals -> ob.seed.*")

    t19 = read_tbl("T19_seed_readout_errors.csv")
    if t19 is not None:
        for el, tag in ((90.0, "nadir"), (60.0, "el60"), (45.0, "el45")):
            r = t19[t19.el == el].iloc[0]
            for met in ("area", "count", "det"):
                put(f"readout.err.{met}.{tag}", r[f"err_{met}_pp_mean"], "E10", "%.1f")
                put(f"readout.err.{met}.{tag}.lo", r[f"err_{met}_pp_lo"], "E10", "%.1f")
                put(f"readout.err.{met}.{tag}.hi", r[f"err_{met}_pp_hi"], "E10", "%.1f")
        print("E10: readout errors (pp) -> readout.err.*")

    t11 = read_tbl("T11_joint_quantiles.csv")
    if t11 is not None:
        def r11(az, el):
            return t11[(t11.az == az) & (t11.el == el)].iloc[0]

        for az, el, tag in ((0.0, 90.0, "nadir"), (0.0, 60.0, "el60"),
                            (0.0, 45.0, "el45"), (0.0, 30.0, "el30"),
                            (90.0, 45.0, "across45")):
            r = r11(az, el)
            for q in ("p05", "p50", "p95"):
                put(f"sens.joint.{tag}.{q}", r[q], "E11", "%.2f")
        print("E11: joint quantiles -> sens.joint.*")

    t15 = read_tbl("T15_camera_height.csv")
    if t15 is not None:
        for el, tag in ((90.0, "nadir"), (45.0, "el45")):
            r = t15[t15.el == el].iloc[0]
            put(f"camera.{tag}.close", r.OB_close, "E14", "%.2f")
            put(f"camera.{tag}.far", r.OB_far, "E14", "%.2f")
        print("E14: camera height -> camera.*")

    t16 = read_tbl("T16_leaf_transparency.csv")
    if t16 is not None:
        for el, tag in ((90.0, "nadir"), (45.0, "el45")):
            r = t16[(t16.az == 0.0) & (t16.el == el)].iloc[0]
            put(f"leaf.transp.{tag}", r.OB_leaf_transparent, "E15", "%.2f")
        print("E15: leaf transparency -> leaf.transp.*")

    t13 = read_tbl("T13_thermal_stages.csv")
    if t13 is not None:
        for stage, tag in (("20pct", "20"), ("80pct", "80")):
            for el, eltag in ((90.0, "nadir"), (45.0, "el45")):
                r = t13[(t13.stage == stage) & (t13.az == 0.0) & (t13.el == el)].iloc[0]
                put(f"stage.{eltag}.{tag}", r.OB, "E13", "%.2f")
        print("E13: thermal stages -> stage.*")

    t14 = read_tbl("T14_decision_conversion.csv")
    if t14 is not None:
        for th, thtag in (("40pct", "40"), ("60pct", "60")):
            for el, eltag in ((90.0, "nadir"), (45.0, "el45")):
                r = t14[(t14.threshold == th) & (t14.az == 0.0) & (t14.el == el)].iloc[0]
                put(f"decision.{thtag}.{eltag}.err_pp", r.err_pp, "E13", "%.1f")
                put(f"decision.{thtag}.{eltag}.days", r.days_shift, "E13", "%.0f")
        print("E13: decision conversion -> decision.*")

    t18 = read_tbl("T18_detector_thresholds_summary.csv")
    if t18 is not None:
        d = t18[t18.subset == "ref_nadir"]
        put("det.thresh.nadir.min", d.err_det_vs_Tcount_mean_pp.min(), "E09", "%.1f")
        put("det.thresh.nadir.max", d.err_det_vs_Tcount_mean_pp.max(), "E09", "%.1f")
        print("E09: detector threshold range -> det.thresh.*")

    t12 = read_tbl("T12_density_topping.csv")
    if t12 is not None:
        intact = t12[t12.defoliation == 0.0]
        put("density_topping.intact.min", intact.OB_area.min(), "E12", "%.2f")
        put("density_topping.intact.max", intact.OB_area.max(), "E12", "%.2f")
        put("density_topping.all.min", t12.OB_area.min(), "E12", "%.2f")
        put("density_topping.all.max", t12.OB_area.max(), "E12", "%.2f")
        print("E12: density/topping range -> density_topping.*")

    t20 = read_tbl("T20_ob_regression_summary.csv")
    if t20 is not None:
        for _, r in t20.iterrows():
            tag = {"OB_0_90": "nadir", "OB_0_60": "el60", "OB_0_45": "el45",
                   "OB_0_30": "el30", "OB_90_45": "across45"}.get(r.target)
            if tag:
                put(f"regression.r2.{tag}", r.r2, "E17", "%.2f")
                put(f"regression.rmse.{tag}", r.rmse, "E17", "%.2f")
        print("E17: regression R2/RMSE")

    t22 = read_tbl("T22_boundary.csv")
    if t22 is not None:
        for el, tag in ((90.0, "nadir"), (30.0, "el30"), (15.0, "el15")):
            d = t22[t22.el == el]
            put(f"boundary.{tag}.min", d.OB.min(), "E18", "%.2f")
            put(f"boundary.{tag}.max", d.OB.max(), "E18", "%.2f")
        print("E18: boundary ranges")

    t23 = read_tbl("T23_camera_height_curve.csv")
    if t23 is not None:
        for cam in ("close", "far"):
            for el, tag in ((90.0, "nadir"), (45.0, "el45"),
                            (30.0, "el30"), (15.0, "el15")):
                d = t23[(t23.az == 0.0) & (t23.el == el) & (t23.camera == cam)]
                if len(d):
                    r = d.iloc[0]
                    put(f"camera.{tag}.{cam}", r["mean"], "E19", "%.2f")
                    put(f"camera.{tag}.{cam}.lo", r["lo"], "E19", "%.2f")
                    put(f"camera.{tag}.{cam}.hi", r["hi"], "E19", "%.2f")
            d = t23[(t23.az == 0.0) & (t23.camera == cam)]
            best = d.loc[(d["mean"] - 1).abs().idxmin()]
            put(f"camera.best.el.{cam}", best["el"], "E19", "%.0f")
        for cam in ("close", "far"):
            for az in (0.0, 90.0):
                d = t23[(t23.az == az) & (t23.el == 60.0) & (t23.camera == cam)]
                if len(d):
                    put(f"camera.el60.az{int(az)}.{cam}", d["mean"].iloc[0],
                        "E19", "%.2f")
            d0 = t23[(t23.az == 0.0) & (t23.el == 60.0) & (t23.camera == cam)]
            d9 = t23[(t23.az == 90.0) & (t23.el == 60.0) & (t23.camera == cam)]
            if len(d0) and len(d9):
                put(f"camera.el60.ratio.{cam}",
                    d9["mean"].iloc[0] / d0["mean"].iloc[0], "E19", "%.1f")
        print("E19: camera curves -> camera.*")

    t24 = read_tbl("T24_camera_joint_quantiles.csv")
    if t24 is not None:
        for cam in ("close", "far"):
            for az, el, tag in ((0.0, 90.0, "nadir"), (0.0, 45.0, "el45"),
                                (0.0, 30.0, "el30"), (0.0, 15.0, "el15"),
                                (90.0, 45.0, "across45")):
                d = t24[(t24.az == az) & (t24.el == el) & (t24.camera == cam)]
                if len(d):
                    r = d.iloc[0]
                    for q in ("p05", "p50", "p95"):
                        put(f"camjoint.{cam}.{tag}.{q}", r[q], "E19", "%.2f")
        print("E19: joint quantiles -> camjoint.*")

    t25 = read_tbl("T25_calibration_transfer.csv")
    if t25 is not None:
        own = t25[(t25.scope == "own") & (t25.anchor == "nadir") & (t25.az == 0.0)]
        for cam in ("close", "far"):
            for el, tag in ((90.0, "nadir"), (45.0, "el45"),
                            (30.0, "el30"), (15.0, "el15")):
                d = own[(own.data_camera == cam) & (own.el == el)]
                if len(d):
                    put(f"calib.err.{cam}.{tag}", d.err_mean_pp.iloc[0], "E20", "%.1f")
        print("E20: calibration transfer -> calib.err.*")

    t39 = read_tbl("T39_calibration_fit.csv")
    if t39 is not None:
        for _, r in t39.iterrows():
            if r["anchor"] == "nadir":
                put(f"calib.fit.{r['camera']}.nadir.r2", r["r2"], "E20", "%.2f")
        print("E20: calibration fit -> calib.fit.*")

    t26 = read_tbl("T26_decision_delays.csv")
    if t26 is not None:
        for cam in ("close", "far"):
            for el, tag in ((90.0, "nadir"), (45.0, "el45")):
                for th, thtag in ((0.40, "40"), (0.60, "60")):
                    d = t26[(t26.camera == cam) & (t26.az == 0.0) &
                            (t26.el == el) & (t26.threshold == th)]
                    if len(d):
                        put(f"decision_cal.{cam}.{tag}.{thtag}.days",
                            d.days_mean.iloc[0], "E20", "%.1f")
        print("E20: calibrated decision delays")

    t29 = read_tbl("T29_oracle_decomposition_summary.csv")
    if t29 is not None:
        for st, tag in (("20pct", "20"), ("50pct", "50"), ("80pct", "80")):
            for az, el, vtag in ((0.0, 90.0, "nadir"), (0.0, 45.0, "el45")):
                d = t29[(t29.stage == st) & (t29.az == az) & (t29.el == el)]
                if len(d):
                    put(f"oracle.bias.{tag}.{vtag}", d.bias_pp.iloc[0], "E22", "%.1f")
        print("E22: oracle decomposition -> oracle.bias.*")

    t43 = read_tbl("T43_required_recall.csv")
    if t43 is not None:
        for cam in ("close", "far"):
            d = t43[(t43.camera == cam) & (t43.az == 0.0) & (t43.el == 90.0)]
            if len(d):
                r = d.iloc[0]
                put(f"detector.nsettings.{cam}.nadir", r.n_settings, "E22", "%.0f")
                if pd.notna(r.min_recall):
                    put(f"detector.min_recall.{cam}.nadir", r.min_recall, "E22", "%.2f")
        print("E22: required recall -> detector.*")

    t27 = read_tbl("T27_leaf_angle_empirical.csv")
    if t27 is not None:
        for _, r in t27[t27.variant == "empirical"].iterrows():
            tag = {90.0: "nadir", 45.0: "el45", 30.0: "el30"}.get(float(r["el"]))
            if tag:
                for q in ("p05", "p50", "p95"):
                    put(f"sens.emp.{r['camera']}.{tag}.{q}", r[q], "E21", "%.2f")
        print("E21: empirical leaf-angle intervals -> sens.emp.*")

    t30 = read_tbl("T30_regression_transfer.csv")
    if t30 is not None:
        put("regression.transfer.max_r2", t30.r2_target.max(), "E23", "%.2f")
        put("regression.transfer.n_positive", (t30.r2_target > 0).sum(), "E23", "%.0f")
        put("regression.transfer.n_pair", len(t30), "E23", "%.0f")
        print("E23: regression transfer -> regression.transfer.*")
    t42 = read_tbl("T42_regression_fit_by_view.csv")
    if t42 is not None:
        put("regression.within.r2.min", t42.r2.min(), "E23", "%.2f")
        put("regression.within.r2.max", t42.r2.max(), "E23", "%.2f")
        print("E23: within-view R2 -> regression.within.*")

    t44 = read_tbl("T44_leaf_area_match_fit.csv")
    if t44 is not None:
        d = t44[t44.date == "2024-07-30"]
        for _, r in d.iterrows():
            cam = r["camera"]
            put(f"leafmatch.{cam}.scale", r["best_leaf_scale"], "E24", "%.2f")
            put(f"leafmatch.{cam}.wg_ratio", r["wg_ratio"], "E24", "%.2f")
            put(f"leafmatch.{cam}.ob_nadir", r["OB_nadir"], "E24", "%.2f")
        print("E24: leaf-area matching -> leafmatch.*")

    t41 = read_tbl("T41_camera_20m_check.csv")
    if t41 is not None:
        d = t41[t41.date == "2024-07-30"]
        for _, r in d.iterrows():
            tag = r["camera"]
            put(f"camera20.white_ratio.{tag}", r["white_ratio"], "E26", "%.2f")
            put(f"camera20.green_ratio.{tag}", r["green_ratio"], "E26", "%.2f")
            put(f"camera20.wg_ratio.{tag}", r["wg_ratio"], "E26", "%.2f")
        print("E26: 20 m image check -> camera20.*")

    doc["meta"]["generated"] = pd.Timestamp.today().strftime("%Y-%m-%d")
    with open(YAML, "w", encoding="utf-8") as fh:
        yaml.safe_dump(doc, fh, allow_unicode=True, sort_keys=False, width=100)
    print(f"-> {YAML} ({len(nums)} entries)")


if __name__ == "__main__":
    main()
