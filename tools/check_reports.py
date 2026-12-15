"""Check the experiment report system (R3-C3).

Rules checked:
  1. every results/tables/T*.csv is referenced by at least one reports/*.md;
  2. that report is not older than the table;
  3. every experiments/E* directory has a report starting with its E-id;
  4. every report contains the six required section headings.

Exit code 0 = clean.
"""
from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = os.path.join(ROOT, "results", "tables")
REPORTS = os.path.join(ROOT, "reports")
EXPS = os.path.join(ROOT, "experiments")
SECTIONS = ["## 目的", "## 配置", "## 结果", "## 结论", "## 局限", "## 复现与产物"]


def main():
    reports = sorted(glob.glob(os.path.join(REPORTS, "*.md")))
    if not reports:
        print("no reports found")
        return 1
    rep_text = {p: open(p, encoding="utf-8").read() for p in reports}
    problems = []

    for p in reports:
        if os.path.basename(p).startswith("README"):
            continue
        for s in SECTIONS:
            if s not in rep_text[p]:
                problems.append(f"{os.path.basename(p)} 缺少段落 {s}")

    for t in sorted(glob.glob(os.path.join(TABLES, "T*.csv"))):
        name = os.path.basename(t)
        refs = [p for p, txt in rep_text.items() if name in txt]
        if not refs:
            problems.append(f"{name} 没有被任何 report 引用")
            continue
        newest = max(os.path.getmtime(p) for p in refs)
        if newest < os.path.getmtime(t):
            problems.append(f"{name} 比引用它的 report 新（请重跑 make_reports.py）")

    for e in sorted(glob.glob(os.path.join(EXPS, "E*"))):
        if not os.path.isdir(e):
            continue
        eid = os.path.basename(e).split("_")[0]
        if not any(os.path.basename(p).startswith(eid) for p in reports):
            problems.append(f"{eid} 没有 report")

    print(f"检查 {len(reports)} 份报告、{len(glob.glob(os.path.join(TABLES, 'T*.csv')))} 张结果表")
    if problems:
        print("发现", len(problems), "个问题：")
        for p in problems:
            print("  -", p)
        return 1
    print("OK：报告体系完整")
    return 0


if __name__ == "__main__":
    sys.exit(main())
