"""Verify the key paper numbers from the frozen features.

The script recomputes the headline quantities directly from the per-view frozen
CSVs (E27 and E32/E28) using the same model fits as the manuscript, then compares
them with the expected values recorded below.  It never reads the expected
values from results/numbers.yaml.

    python tools/verify_key_numbers.py

Exit status is non-zero when any quantity is outside its tolerance.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
B = 2000
SEED = 7
TOL_POINT = 0.02          # percentage points (pp)
TOL_RATIO = 0.001         # OB / V / underestimate shares
TOL_CI = 0.05             # pp, bootstrap interval endpoints


def boot(x: pd.Series, seed: int = SEED, n_boot: int = B):
    vals = x.to_numpy(float)
    rng = np.random.default_rng(seed)
    out = np.empty(n_boot)
    for i in range(n_boot):
        out[i] = vals[rng.integers(0, len(vals), len(vals))].mean()
    return float(vals.mean()), float(np.quantile(out, 0.025)), float(np.quantile(out, 0.975))


def per_canopy_mae(test: pd.DataFrame, pred: np.ndarray) -> pd.Series:
    err = np.abs(np.asarray(pred, float) - test["T_count"].to_numpy(float)) * 100.0
    return pd.Series(err, index=test["sample"].to_numpy()).groupby(level=0).mean()


def mean_mae(test: pd.DataFrame, pred: np.ndarray) -> float:
    err = np.abs(np.asarray(pred, float) - test["T_count"].to_numpy(float)) * 100.0
    return float(err.mean())


def paired(test: pd.DataFrame, pa: np.ndarray, pb: np.ndarray) -> pd.Series:
    return per_canopy_mae(test, pa) - per_canopy_mae(test, pb)


def load_fit_predict():
    path = ROOT / "experiments" / "E32_scene_calibration" / "analyze.py"
    spec = importlib.util.spec_from_file_location("e32_analyze", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.fit_predict


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, actual, expected, tol, source):
        self.items.append((name, float(actual), float(expected), float(tol), source))

    def report(self):
        bad = 0
        print(f"{'quantity':52s} {'actual':>12s} {'expected':>12s} {'diff':>10s}  status")
        for name, actual, expected, tol, source in self.items:
            diff = actual - expected
            ok = abs(diff) <= tol
            bad += 0 if ok else 1
            print(f"{name:52s} {actual:12.4f} {expected:12.4f} {diff:10.4f}  "
                  f"{'OK' if ok else 'FAIL'}  [{source}]")
        print(f"\n{len(self.items) - bad}/{len(self.items)} checks passed")
        return 0 if bad == 0 else 1


def main():
    checks = Checks()

    # --- E27: scene-boundary convergence, full-frame and locked-target OB ---
    e27 = pd.read_csv(ROOT / "experiments" / "E27_scene_convergence" / "out" / "convergence_raw.csv")
    for col, expected in (("full_OB", (0.9974, 0.1283)),
                          ("target_OB", (0.2145, 0.1103))):
        for n, exp in zip((14, 80), expected):
            m = ((e27["n_rows"] == 2) & (e27["n_per_row"] == n)
                 & (e27["camera"] == "far") & (e27["el"] == 15.0))
            checks.add(f"e27 {col} far 15deg n={n}", e27.loc[m, col].mean(), exp,
                       TOL_RATIO, "T45 numbers.yaml")

    # --- E32/E28 models: fit the same four models, no rendering ---
    fit_predict = load_fit_predict()
    d = pd.read_csv(ROOT / "experiments" / "E32_scene_calibration" / "out" / "calibration_data.csv")
    tr_s = d[(d.scene == "small") & (d.split == "train")].reset_index(drop=True)
    tr_l = d[(d.scene == "large") & (d.split == "train")].reset_index(drop=True)
    te_s = d[(d.scene == "small") & (d.split == "test")].reset_index(drop=True)
    te_l = d[(d.scene == "large") & (d.split == "test")].reset_index(drop=True)

    ps_s = fit_predict(tr_s, te_s)   # small-trained on 2x7
    ps_l = fit_predict(tr_s, te_l)   # small-trained on 2x80
    pl_l = fit_predict(tr_l, te_l)   # large-trained on 2x80
    pl_s = fit_predict(tr_l, te_s)   # large-trained on 2x7 (directionality)

    checks.add("e28 small->small geometry MAE", mean_mae(te_s, ps_s["geometry"]),
               11.125, TOL_POINT, "T49")
    gv_small = paired(te_s, ps_s["geometry"], ps_s["multiview"])
    checks.add("e28 small->small geometry-V", gv_small.mean(), -3.136,
               TOL_POINT, "T77 small,small")
    _, lo, hi = boot(gv_small)
    checks.add("e28 small->small geometry-V CI low", lo, -3.791, TOL_CI, "T77")
    checks.add("e28 small->small geometry-V CI high", hi, -2.398, TOL_CI, "T77")

    checks.add("e32 small->large geometry MAE", mean_mae(te_l, ps_l["geometry"]),
               18.451, TOL_POINT, "T76")
    checks.add("e32 large->large geometry MAE", mean_mae(te_l, pl_l["geometry"]),
               15.546, TOL_POINT, "T76")
    checks.add("e32 large->small geometry MAE", mean_mae(te_s, pl_s["geometry"]),
               16.019, TOL_POINT, "T76")

    gv_small_train_large = paired(te_l, ps_l["geometry"], ps_l["multiview"])
    gv_ll = paired(te_l, pl_l["geometry"], pl_l["multiview"])
    checks.add("e32 large->large geometry-V", gv_ll.mean(), -2.605,
               TOL_POINT, "T77 large,large")
    gv_ls = paired(te_s, pl_s["geometry"], pl_s["multiview"])
    checks.add("e32 large->small geometry-V", gv_ls.mean(), -0.254,
               TOL_POINT, "T77 large,small")

    # R8 direct tests: (G-V) on 2x80 minus (G-V) on 2x7 (small-trained model)
    adv = (gv_small_train_large - gv_small)
    m, lo, hi = boot(adv)
    checks.add("e32 geometry advantage change", m, 3.171, TOL_POINT, "T83")
    checks.add("e32 geometry advantage change CI low", lo, 2.686, TOL_CI, "T83")
    checks.add("e32 geometry advantage change CI high", hi, 3.600, TOL_CI, "T83")
    deg = per_canopy_mae(te_l, ps_l["geometry"]) - per_canopy_mae(te_s, ps_s["geometry"])
    m, lo, hi = boot(deg)
    checks.add("e32 cross-scale degradation", m, 7.326, TOL_POINT, "T83")
    rec = per_canopy_mae(te_l, pl_l["geometry"]) - per_canopy_mae(te_l, ps_l["geometry"])
    m, lo, hi = boot(rec)
    checks.add("e32 retrain recovery", m, -2.905, TOL_POINT, "T83")
    checks.add("e32 retrain recovery CI low", lo, -3.675, TOL_CI, "T83")
    checks.add("e32 retrain recovery CI high", hi, -2.088, TOL_CI, "T83")

    # R9: camera x elevation interaction (small-trained geometry on 2x80)
    cells = {}
    for cam in ("close", "far"):
        for el in (15.0, 90.0):
            m = (te_l.camera == cam) & (te_l.el == el)
            cells[(cam, el)] = per_canopy_mae(te_l[m].reset_index(drop=True),
                                              ps_l["geometry"][m])
    inter = ((cells[("far", 15.0)] - cells[("far", 90.0)])
             - (cells[("close", 15.0)] - cells[("close", 90.0)]))
    m, lo, hi = boot(inter)
    checks.add("e32 interaction", m, 17.822, TOL_POINT, "T87")
    checks.add("e32 interaction CI low", lo, 14.618, TOL_CI, "T87")
    checks.add("e32 interaction CI high", hi, 20.830, TOL_CI, "T87")

    # R9: far 15 deg V change, underestimation and correlation
    ms = (te_s.camera == "far") & (te_s.el == 15.0)
    ml = (te_l.camera == "far") & (te_l.el == 15.0)
    s = te_s[ms].reset_index(drop=True)
    l = te_l[ml].reset_index(drop=True)
    checks.add("far15 V small", s["V"].mean(), 0.1670, TOL_RATIO, "T88")
    checks.add("far15 V large", l["V"].mean(), 0.0506, TOL_RATIO, "T88")
    err_s = (ps_s["geometry"][ms] - s["T_count"].to_numpy(float)) * 100.0
    err_l = (ps_l["geometry"][ml] - l["T_count"].to_numpy(float)) * 100.0
    checks.add("far15 MAE small", np.abs(err_s).mean(), 9.033, TOL_POINT, "T88")
    checks.add("far15 MAE large", np.abs(err_l).mean(), 30.622, TOL_POINT, "T88")
    checks.add("far15 underestimate small", (err_s < 0).mean(), 0.3889, TOL_RATIO, "T88")
    checks.add("far15 underestimate large", (err_l < 0).mean(), 1.0000, TOL_RATIO, "T88")
    cs = pd.DataFrame({"sample": s["sample"], "V": s["V"], "err": err_s})
    cl = pd.DataFrame({"sample": l["sample"], "V": l["V"], "err": err_l})
    gs = cs.groupby("sample").agg(V=("V", "mean"), mae=("err", lambda z: np.abs(z).mean()))
    gl = cl.groupby("sample").agg(V=("V", "mean"), mae=("err", lambda z: np.abs(z).mean()))
    j = gs.join(gl, lsuffix="_s", rsuffix="_l")
    checks.add("far15 corr(dV,dMAE)", np.corrcoef(j["V_l"] - j["V_s"],
                                                  j["mae_l"] - j["mae_s"])[0, 1],
               -0.272, 0.01, "T88")

    # R9: repeated-split robustness (outputs regenerated by repeated_splits.py)
    rep_path = ROOT / "experiments" / "E32_scene_calibration" / "out" / "e32_repeated_splits.csv"
    if rep_path.exists():
        rep = pd.read_csv(rep_path)
        for col, exp in (("advantage_change", 2.797),
                         ("cross_scale_degradation", 6.495),
                         ("retrain_recovery", -2.374)):
            checks.add(f"e32 repeated splits {col} mean", rep[col].mean(), exp,
                       TOL_POINT, "T89")
    else:
        print("WARN: e32_repeated_splits.csv not found; run tools/reproduce_stats.py first")

    return checks.report()


if __name__ == "__main__":
    sys.exit(main())
