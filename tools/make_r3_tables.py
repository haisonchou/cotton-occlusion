"""Consolidate R3 experiment outputs (E17, E18) into results/tables."""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "tables")
E = lambda *p: os.path.join(ROOT, "experiments", *p)


def copy(src, dst):
    shutil.copyfile(src, os.path.join(OUT, dst))
    print("->", dst)


def main():
    copy(E("E17_ob_regression", "out", "regression_summary.csv"),
         "T20_ob_regression_summary.csv")
    copy(E("E17_ob_regression", "out", "regression_coefficients_45.csv"),
         "T21_ob_regression_coefficients_45.csv")
    copy(E("E18_boundary", "out", "boundary.csv"),
         "T22_boundary.csv")


if __name__ == "__main__":
    main()
