import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src"))
DATA = os.environ.get("HELIANG_ROOT", r"data/heliang")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

"""Field calibration with the measured fruiting topology (D9).

Reports every quantity twice: those that were *set* from a measurement
(calibrated) and those the model *predicts* (validated).  Also compares the
vertical distribution of bolls against the per-node morphological survey, which
is the only structural check available.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from scripts.fieldcal import read_field, field_params, thermal_time, HARVEST
from cotton.model import build_canopy, leaf_area_index

TT = 1150.0


def model_summary(p, tt=TT):
    """tt = evaluation thermal time; harvest numbers are computed separately."""
    org = build_canopy(p, tt)
    n_plant = p.n_rows * p.n_per_row
    bolls = [o for o in org if o.kind == "boll"]
    branches = [o for o in org if o.kind == "branch"]
    # mean height over plants, so that it can be compared with the field mean
    hp = {}
    for o in org:
        hp[o.plant] = max(hp.get(o.plant, 0.0), float(o.verts[:, 2].max()))
    per_plant_bolls = {i: 0 for i in range(n_plant)}
    per_plant_branches = {i: 0 for i in range(n_plant)}
    per_plant_open = {i: 0 for i in range(n_plant)}
    for o in bolls:
        per_plant_bolls[o.plant] = per_plant_bolls.get(o.plant, 0) + 1
        per_plant_open[o.plant] = per_plant_open.get(o.plant, 0) + (o.stage == 3)
    for o in branches:
        per_plant_branches[o.plant] = per_plant_branches.get(o.plant, 0) + 1

    def sd(vals):
        return float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0

    bolls_vals = list(per_plant_bolls.values())
    branch_vals = list(per_plant_branches.values())
    open_vals = [per_plant_open[i] / b if b else 0.0
                 for i, b in per_plant_bolls.items()]
    return dict(
        height=np.mean(list(hp.values())),
        height_sd=sd(list(hp.values())),
        bolls=len(bolls) / n_plant,
        bolls_sd=sd(bolls_vals),
        branches=len(branches) / n_plant,
        branches_sd=sd(branch_vals),
        open_frac=sum(o.stage == 3 for o in bolls) / max(len(bolls), 1),
        open_frac_sd=sd(open_vals),
        lai=leaf_area_index(p, tt),
    ), org


def main():
    f = read_field(DATA)
    p = field_params(f)                      # topology="field"
    ms, org = model_summary(p)
    harv, _ = model_summary(p, thermal_time(DATA, HARVEST))

    rows = [
        # quantity, model, field, kind, model_sd, field_sd, field_iqr
        ("plant height (m)", ms["height"], f["height_cm"] / 100, "predicted",
         ms["height_sd"], f["height_cm_sd"] / 100, np.nan),
        ("bolls per plant", ms["bolls"], f["bolls_plant"], "predicted",
         ms["bolls_sd"], f["bolls_plant_sd"], np.nan),
        ("fruiting branches per plant", ms["branches"], f["branches"], "predicted",
         ms["branches_sd"], f["branches_sd"], np.nan),
        ("nodes on main stem", p.n_nodes, f["nodes"], "calibrated",
         np.nan, np.nan, np.nan),
        ("internode length (cm)", p.internode_len * 100, f["internode_cm"],
         "calibrated", np.nan, f["internode_cm_sd"], np.nan),
        ("leaf inclination (deg)", p.leaf_pitch, f["leaf_angle"], "calibrated",
         np.nan, f["leaf_angle_sd"], f["leaf_angle_iqr"]),
        ("branch inclination (deg)", p.branch_angle_u, f["branch_angle"],
         "calibrated", np.nan, f["branch_angle_sd"], f["branch_angle_iqr"]),
        ("density (plants m-2)", p.density, f["density"], "calibrated",
         np.nan, f["density_sd"], np.nan),
        ("open boll fraction at harvest", harv["open_frac"], f["T"], "predicted",
         harv["open_frac_sd"], f["T_sd"], np.nan),
        ("canopy height LAI", ms["lai"], np.nan, "diagnostic",
         np.nan, np.nan, np.nan),
    ]
    df = pd.DataFrame(rows, columns=["quantity", "model", "field", "kind",
                                     "model_sd", "field_sd", "field_iqr"])
    df["delta"] = df.model - df.field
    df.to_csv(os.path.join(OUT, "calibration_table.csv"), index=False)

    print("=== calibration (field topology) ===")
    for _, r in df.iterrows():
        fv = "   --" if np.isnan(r.field) else f"{r.field:6.2f}"
        print(f"  {r.quantity:32s} model {r.model:6.2f}  field {fv}  [{r.kind}]")

    # --- per-node boll distribution versus the morphological survey ---------
    morph = pd.read_csv(os.path.join(ROOT, "..", "..", "data", "heliang",
                                     "Agronomic", "Morphological.csv")) \
        if False else None
    # read directly from the raw data root
    m_path = os.path.join(DATA, "Agronomic", "Morphological.csv")
    m = pd.read_csv(m_path)
    m.columns = [c.strip() for c in m.columns]
    meas = m.groupby("cotton_sections")["bell_count"].mean()

    prof = {}
    for o in org:
        if o.kind != "boll":
            continue
        node = int(round(o.tt_birth / p.phyllochron))
        prof[node] = prof.get(node, 0) + 1
    n_plant = p.n_rows * p.n_per_row
    model_prof = {k: v / n_plant for k, v in prof.items()}

    nodes = np.arange(1, int(max(max(meas.index), max(model_prof)) ) + 1)
    out = pd.DataFrame(dict(node=nodes,
                            measured=[meas.get(n, 0.0) for n in nodes],
                            model=[model_prof.get(n, 0.0) for n in nodes]))
    out.to_csv(os.path.join(OUT, "boll_profile.csv"), index=False)

    fig, ax = plt.subplots(figsize=(4.0, 2.5))
    ax.bar(out.node - 0.2, out.measured, 0.4, label="measured (3 plants)")
    ax.bar(out.node + 0.2, out.model, 0.4, label="model")
    ax.set_xlabel("main-stem node")
    ax.set_ylabel("bolls per node per plant")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.25, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "boll_profile.png"), dpi=240)
    print("-> calibration_table.csv, boll_profile.csv/.png")


if __name__ == "__main__":
    main()
