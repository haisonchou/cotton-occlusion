"""Consolidate R5 experiment outputs into results/tables.

Run after E25 and E05:
    python experiments/E25_uav_composition/run.py
    python experiments/E05_three_date_validation/run.py
    python tools/make_r5_tables.py
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "tables")
E = lambda *p: os.path.join(ROOT, "experiments", *p)


def copy(src, dst):
    if not os.path.exists(src):
        raise SystemExit(f"missing {src}")
    shutil.copyfile(src, os.path.join(OUT, dst))
    print("->", dst)


def main():
    copy(E("E05_three_date_validation", "out", "partA_validation.csv"),
         "T03_three_date_validation.csv")
    copy(E("E25_uav_composition", "out", "uav_composition_per_image.csv"),
         "T33_uav_composition_per_image.csv")
    copy(E("E25_uav_composition", "out", "uav_composition_by_date.csv"),
         "T34_uav_composition_by_date.csv")
    copy(E("E25_uav_composition", "out", "uav_composition_sensitivity.csv"),
         "T35_uav_composition_sensitivity.csv")
    copy(E("E25_uav_composition", "out", "uav_inventory.csv"),
         "T36_uav_inventory.csv")
    copy(E("E25_uav_composition", "out", "uav_resolution_sensitivity.csv"),
         "T37_uav_resolution_sensitivity.csv")
    copy(E("E19_camera_model", "out", "camera_curves_summary.csv"),
         "T23_camera_height_curve.csv")
    copy(E("E19_camera_model", "out", "camera_joint_quantiles.csv"),
         "T24_camera_joint_quantiles.csv")
    copy(E("E19_camera_model", "out", "camera_stage_summary.csv"),
         "T38_camera_stage_summary.csv")
    copy(E("E20_calibration_transfer", "out", "calibration_fit.csv"),
         "T39_calibration_fit.csv")
    copy(E("E20_calibration_transfer", "out", "calibration_transfer_view.csv"),
         "T25_calibration_transfer.csv")
    copy(E("E20_calibration_transfer", "out", "calibration_transfer_joint.csv"),
         "T40_calibration_joint.csv")
    copy(E("E20_calibration_transfer", "out", "decision_delays_summary.csv"),
         "T26_decision_delays.csv")
    copy(E("E26_camera_20m_check", "out", "camera_20m_check.csv"),
         "T41_camera_20m_check.csv")
    copy(E("E22_recall_oracle", "out", "detector_recall_summary.csv"),
         "T28_detector_recall_summary.csv")
    copy(E("E22_recall_oracle", "out", "oracle_decomposition_summary.csv"),
         "T29_oracle_decomposition_summary.csv")
    copy(E("E22_recall_oracle", "out", "required_recall.csv"),
         "T43_required_recall.csv")
    copy(E("E23_regression_transfer", "out", "regression_transfer.csv"),
         "T30_regression_transfer.csv")
    copy(E("E23_regression_transfer", "out", "regression_fit_by_view.csv"),
         "T42_regression_fit_by_view.csv")
    copy(E("E24_leaf_area_match", "out", "leaf_area_match.csv"),
         "T31_leaf_area_match.csv")
    copy(E("E24_leaf_area_match", "out", "leaf_area_match_fit.csv"),
         "T44_leaf_area_match_fit.csv")
    copy(E("E21_leaf_angle_empirical", "out", "empirical_joint_summary.csv"),
         "T27_leaf_angle_empirical.csv")
    copy(E("E18_boundary", "out", "boundary_seeds_summary.csv"),
         "T32_boundary_seeds.csv")


if __name__ == "__main__":
    main()
