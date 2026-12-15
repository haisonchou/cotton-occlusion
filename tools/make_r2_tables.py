"""Consolidate R2 experiment outputs into results/tables (T08-T18).

Run the experiment scripts first, then this script.  It only copies/aggregates
existing CSV outputs; it never invents numbers.
"""
import os
import shutil

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "tables")
E = lambda *p: os.path.join(ROOT, "experiments", *p)


def copy(src, dst):
    shutil.copyfile(src, os.path.join(OUT, dst))
    print("->", dst)


def main():
    copy(E("E09_readout_target", "out", "readout_target.csv"),
         "T08_readout_target.csv")
    copy(E("E09_readout_target", "out", "readout_summary.csv"),
         "T09_readout_target_summary.csv")
    copy(E("E10_seed_intervals", "out", "seed_intervals.csv"),
         "T10_seed_intervals.csv")
    copy(E("E11_joint_sensitivity", "out", "joint_quantiles.csv"),
         "T11_joint_quantiles.csv")
    copy(E("E12_density_topping", "out", "density_topping.csv"),
         "T12_density_topping.csv")
    copy(E("E13_thermal_stages", "out", "thermal_stages.csv"),
         "T13_thermal_stages.csv")
    copy(E("E13_thermal_stages", "out", "decision_conversion.csv"),
         "T14_decision_conversion.csv")
    copy(E("E14_camera_height", "out", "camera_height.csv"),
         "T15_camera_height.csv")
    copy(E("E15_leaf_transparency", "out", "leaf_transparency.csv"),
         "T16_leaf_transparency.csv")
    copy(E("E16_boll_distribution", "out", "boll_distribution.csv"),
         "T17_boll_distribution.csv")

    # Detector-threshold sensitivity summary.
    t = pd.read_csv(E("E09_readout_target", "out", "detector_thresholds.csv"))
    ref = t[(t.topping == 15) & (t.defoliation == 0.0) & (t.az == 0.0)]
    rows = []
    for keys, d, label in [(["phi_min", "a_min"], t, "all_grid"),
                           (["phi_min", "a_min"], ref[ref.el == 90], "ref_nadir"),
                           (["phi_min", "a_min"], ref, "ref_all_el")]:
        g = d.groupby(keys)
        s = g.agg(err_det_vs_Tcount_mean_pp=("err_det_vs_Tcount_pp", "mean"),
                  err_det_vs_Tcount_mae_pp=("err_det_vs_Tcount_pp", lambda x: x.abs().mean()),
                  OB_det_mean=("OB_det", "mean"), n=("OB_det", "size")).reset_index()
        s["subset"] = label
        rows.append(s)
    pd.concat(rows).to_csv(os.path.join(OUT, "T18_detector_thresholds_summary.csv"),
                           index=False)
    print("-> T18_detector_thresholds_summary.csv")

    # Seed-level reference readout errors (percentage points), mean and 95% CI.
    r = pd.read_csv(E("E10_seed_intervals", "out", "seed_raw.csv"))
    rr = r[(r.az == 0.0)].copy()
    rr["err_area_pp"] = (rr["V"] - rr["T_count"]) * 100
    rr["err_count_pp"] = (rr["V_count"] - rr["T_count"]) * 100
    rr["err_det_pp"] = (rr["V_det"] - rr["T_count"]) * 100
    out = []
    for (el,), d in rr.groupby(["el"]):
        row = {"el": el, "n": len(d)}
        for m in ["err_area_pp", "err_count_pp", "err_det_pp"]:
            m_ = d[m].mean()
            ci = 1.96 * d[m].std(ddof=1) / np.sqrt(len(d))
            row[m + "_mean"] = m_
            row[m + "_lo"] = m_ - ci
            row[m + "_hi"] = m_ + ci
        out.append(row)
    pd.DataFrame(out).to_csv(os.path.join(OUT, "T19_seed_readout_errors.csv"), index=False)
    print("-> T19_seed_readout_errors.csv")


if __name__ == "__main__":
    main()
