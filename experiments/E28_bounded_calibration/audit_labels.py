"""Audit E28/E31 stage labels against the actual organ counts.

The E28 run stores, for every rendered view, the actual T_count of the
canopy at each of the three thermal-time checkpoints.  This script exports
the per-canopy label table, the actual distribution by topping, and a small
consistency check across camera/elevation copies.

    python experiments/E28_bounded_calibration/audit_labels.py
"""
from __future__ import annotations

import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
DATA = os.path.join(OUT, "calibration_data.csv")

STAGE_ORDER = {"20pct": 20, "50pct": 50, "80pct": 80}


def main():
    d = pd.read_csv(DATA)
    d["nominal_pct"] = d["stage"].map(STAGE_ORDER).astype(int)
    d["stage_order"] = d["stage"].map({"20pct": 0, "50pct": 1, "80pct": 2})

    # Per base canopy x stage: one target and one organ count per view by design.
    per = (
        d.groupby(["sample", "split", "topping", "stage", "stage_order", "tt"],
                  sort=False)
        .agg(
            n_views=("T_count", "size"),
            n_cameras=("camera", "nunique"),
            n_elevations=("el", "nunique"),
            T_count=("T_count", "first"),
            n_open=("n_open", "first"),
            n_boll=("n_boll", "first"),
            n_unique_T_count=("T_count", "nunique"),
            n_unique_n_open=("n_open", "nunique"),
            n_unique_n_boll=("n_boll", "nunique"),
        )
        .reset_index()
    )
    per["nominal_pct"] = per["stage"].map(STAGE_ORDER).astype(int)
    per["T_count_minus_nominal_pp"] = (
        per["T_count"] - per["nominal_pct"] / 100.0
    ) * 100.0
    per = per.sort_values(["sample", "stage_order"])

    audit_cols = [
        "sample", "split", "topping", "stage", "tt", "nominal_pct",
        "T_count", "T_count_minus_nominal_pp", "n_open", "n_boll",
        "n_views", "n_cameras", "n_elevations",
        "n_unique_T_count", "n_unique_n_open", "n_unique_n_boll",
    ]
    per[audit_cols].to_csv(
        os.path.join(OUT, "stage_label_audit.csv"), index=False)

    summary = (
        per.groupby(["topping", "stage", "nominal_pct", "tt"], sort=False)
        .agg(
            n_canopies=("sample", "nunique"),
            n_views=("n_views", "sum"),
            T_count_min=("T_count", "min"),
            T_count_max=("T_count", "max"),
            T_count_mean=("T_count", "mean"),
            n_open_mean=("n_open", "mean"),
            n_boll_mean=("n_boll", "mean"),
            n_unique_T_count=("T_count", "nunique"),
            n_unique_n_open=("n_open", "nunique"),
            n_unique_n_boll=("n_boll", "nunique"),
        )
        .reset_index()
    )
    summary["nominal_pct"] = summary["nominal_pct"].astype(int)
    summary["stage_order"] = summary["stage"].map(STAGE_ORDER) // 10
    summary["T_count_minus_nominal_pp"] = (
        summary["T_count_mean"] - summary["nominal_pct"] / 100.0
    ) * 100.0
    summary = summary.sort_values(["topping", "stage_order"])
    summary.drop(columns=["stage_order"]).to_csv(
        os.path.join(OUT, "stage_labels_by_topping.csv"), index=False)

    # One-row consistency audit; E28 has 8 views per canopy x stage.
    consistency = pd.DataFrame([{
        "n_base_canopies": int(per["sample"].nunique()),
        "n_canopy_stage_groups": int(len(per)),
        "n_views_per_group": int(per["n_views"].min()),
        "n_cameras_per_group": int(per["n_cameras"].min()),
        "n_elevations_per_group": int(per["n_elevations"].min()),
        "max_unique_T_count": int(per["n_unique_T_count"].max()),
        "max_unique_n_open": int(per["n_unique_n_open"].max()),
        "max_unique_n_boll": int(per["n_unique_n_boll"].max()),
        "groups_with_inconsistent_label": int(
            ((per["n_unique_T_count"] > 1) |
             (per["n_unique_n_open"] > 1) |
             (per["n_unique_n_boll"] > 1)).sum()),
        "n_topping_levels": int(per["topping"].nunique()),
        "n_stages": int(per["stage"].nunique()),
    }])
    consistency.to_csv(
        os.path.join(OUT, "stage_label_consistency.csv"), index=False)

    print("stage groups:", len(per))
    print(summary[["topping", "stage", "T_count_mean"]]
          .round(3).to_string(index=False))
    print(consistency.to_string(index=False))


if __name__ == "__main__":
    main()
