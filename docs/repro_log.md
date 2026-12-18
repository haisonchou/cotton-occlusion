# Reproduction log

**Snapshot:** public tree at commit `b84328f` (the commit immediately before this log was added).  
**Date:** 2026-12-18.  
**Environment:** fresh clone of the public repository; Python 3.12.7 in a clean virtual
environment; numpy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0; the remaining
`requirements.txt` packages (matplotlib, PyYAML, Pillow, opencv-python-headless,
statsmodels) were present in the same environment.

## Commands and results

```bash
python -m pip install --no-index -r requirements.txt   # exit 0 (all requirements already present)
python tools/reproduce_stats.py                         # exit 0; runs the E28/E31/E32/E33 analyses,
                                                        # the E32-P pooled control, and verify_key_numbers.py
python tools/verify_key_numbers.py                      # exit 0; 48/48 checks passed
```

The final verification section reported:

```text
e32-p pooled geometry S MAE                               13.2050      13.2050    -0.0000  OK  [T90]
e32-p pooled geometry L MAE                               16.1088      16.1090    -0.0002  OK  [T90]
e32-p pooled geometry worst                               16.1088      16.1090    -0.0002  OK  [T90]
e32-p pooled V S MAE                                      15.3660      15.3660     0.0000  OK  [T90]
e32-p pooled V L MAE                                      18.1690      18.1690     0.0000  OK  [T90]
e32-p pooled geometry-V S                                 -2.1611      -2.1610    -0.0001  OK  [T91]
e32-p pooled geometry-V L                                 -2.0602      -2.0600    -0.0002  OK  [T91]
e32-p D_pair                                               8.9231       8.9230     0.0001  OK  [T90]
e32-p prediction SD S                                     18.1438      18.1440    -0.0002  OK  [T90]
e32-p prediction SD L                                     17.5219      17.5220    -0.0001  OK  [T90]
e32-p P95 S                                               28.7350      28.7350    -0.0000  OK  [T90]
e32-p P95 L                                               39.0599      39.0600    -0.0001  OK  [T90]
e32-p pooled-minus-large-only worst                        0.0894       0.0890     0.0004  OK  [T91]
e32-p pooled-minus-large-only mean                        -1.1259      -1.1260     0.0001  OK  [T91]
e32-p M7 lambda=0 test worst                             16.1088      16.1090    -0.0002  OK  [T93]

48/48 checks passed
```

## Scope

- This log covers **frozen-feature statistical reproduction** and the key-number
  checks in `tools/verify_key_numbers.py`. It includes the 48 checks, of which the
  earlier 33 cover E27/E28/E31/E32/E33 and the additional checks cover the
  E32-P pooled-scale control.
- It does **not** cover a from-scratch rendering run. The public render entry
  points (E27/E28/E29/E32) use `experiments/common/field_params.csv` and do not
  need raw field data, but full rendering was not run in this clean environment.
- `tools/reproduce_stats.py` writes analysis tables under each experiment's
  `out/` directory. In a different numpy/pandas version the regenerated CSVs can
  differ in their last floating-point digits; the committed `out/` CSVs remain the
  canonical copies and the checks pass within their recorded tolerances.
- The verification script compares recomputed values against expected values and
  tolerances stored in the script; it does not read expected values from
  `results/numbers.yaml`.
