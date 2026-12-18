"""Cross-check: do views whose reference OB is near 1 fail on new canopies?

Merges the E29 50% reference factor summary with E28 test-canopy OB and the
E28 calibration errors at the same camera/elevation.
"""
from __future__ import annotations

import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out")
E28 = os.path.join(ROOT, "experiments", "E28_bounded_calibration", "out")
TAB = os.path.join(ROOT, "results", "tables")


def main():
    e29 = pd.read_csv(os.path.join(OUT, "decomposition_summary.csv"))
    e29 = e29[(e29.stage == "50pct") &
              (e29.el.isin([90.0, 45.0, 30.0, 15.0]))].copy()
    e28 = pd.read_csv(os.path.join(E28, "calibration_data.csv"))
    test = e28[e28.split == "test"]
    ob = (test[test.stage == "50pct"].groupby(["camera", "el"])["OB"]
          .agg(["mean", "std"]).reset_index()
          .rename(columns={"mean": "OB_test_mean", "std": "OB_test_sd"}))
    m = pd.read_csv(os.path.join(E28, "calibration_metrics.csv"))
    g = m[m.model.isin(["geometry", "trunc_nadir", "linear_nadir"])]
    piv = g.pivot_table(index=["camera", "el"], columns="model",
                        values="mae_pp").reset_index()
    out = (e29[["camera", "el", "OB_mean", "proj_mean", "occ_mean",
                "near_one_rate", "opposite_rate", "n"]]
           .merge(ob, on=["camera", "el"], how="left")
           .merge(piv, on=["camera", "el"], how="left"))
    out = out.rename(columns={"OB_mean": "OB_ref_50",
                              "geometry": "mae_geometry_pp",
                              "trunc_nadir": "mae_trunc_pp",
                              "linear_nadir": "mae_linear_pp"})
    out.to_csv(os.path.join(OUT, "view_risk.csv"), index=False)
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
