import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Regress OB on canopy parameters from the E11 joint sample (C1)."""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from scripts.fieldcal import read_field, field_params
from cotton.model import build_canopy, leaf_area_index, in_row_spacing
from cotton.model import Params


def lai_for(f, topping, lf, inter, pitch, branch):
    p = field_params(f, topping=int(topping))
    p.defoliation = 0.0
    p.seed = 0
    base = field_params(f, topping=15)
    p.leaf_len = base.leaf_len * lf
    p.internode_len = base.internode_len * inter
    p.leaf_pitch = base.leaf_pitch + pitch
    p.branch_angle_u = base.branch_angle_u + branch
    org = build_canopy(p, 1150.0)
    leaf = sum(o.area for o in org if o.kind == "leaf")
    ground = p.n_rows * p.n_per_row * p.row_spacing * in_row_spacing(p)
    return leaf / ground


def main():
    f = read_field(DATA)
    s = pd.read_csv(os.path.join(ROOT, "experiments", "E11_joint_sensitivity",
                                 "out", "joint_samples.csv"))
    ob = pd.read_csv(os.path.join(ROOT, "experiments", "E11_joint_sensitivity",
                                  "out", "joint_ob.csv"))
    s["LAI"] = [lai_for(f, r.topping, r.leaf_scale, r.internode_scale,
                        r.leaf_pitch - 65.9, r.branch_angle - 56.7)
                for r in s.itertuples()]
    w = ob.pivot_table(index="sample", columns=["az", "el"], values="OB").reset_index()
    w.columns = ["sample"] + [f"OB_{int(a)}_{int(e)}" for a, e in w.columns[1:]]
    d = s.merge(w, on="sample")
    # Use absolute values: the sample file stores pitch and branch as absolute
    # values, while the LHS used deviations; keep the absolute columns.
    d.to_csv(os.path.join(OUT, "regression_data.csv"), index=False)

    rows = []
    for target in ["OB_0_90", "OB_0_45", "OB_0_30", "OB_90_45"]:
        m = smf.ols(f"{target} ~ leaf_scale + internode_scale + leaf_pitch + branch_angle + topping + LAI", data=d).fit()
        rows.append(dict(target=target, n=len(d), r2=m.rsquared,
                         r2_adj=m.rsquared_adj, rmse=float(np.sqrt(m.mse_resid))))
        print(target, "R2", round(m.rsquared, 3), "adj", round(m.rsquared_adj, 3))
        # save coefficients for the 45-degree along model
        if target == "OB_0_45":
            coef = pd.DataFrame({
                "term": m.params.index,
                "coef": m.params.values,
                "p": m.pvalues.values,
            })
            coef.to_csv(os.path.join(OUT, "regression_coefficients_45.csv"), index=False)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "regression_summary.csv"), index=False)
    print("LAI range", round(d.LAI.min(), 2), "-", round(d.LAI.max(), 2))
    print("-> regression_data.csv, regression_summary.csv, regression_coefficients_45.csv")


if __name__ == "__main__":
    main()
