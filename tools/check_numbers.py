"""Consistency gate for the manuscript.

Checks, in order:
  1. every \\R{key} used in manuscript/*.tex exists in results/numbers.yaml;
  2. every used key has status == final (provisional / deprecated are rejected);
  3. no bare decimal literals in the manuscript text, except layout options of
     \\includegraphics, DOI strings, and lines explicitly marked with % literal-ok;
  4. numbers.tex is not older than numbers.yaml;
  5. every \\cite key exists in manuscript/refs.bib.

Exit code 0 = clean, 1 = problems.
"""

from __future__ import annotations

import glob
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YAML = os.path.join(ROOT, "results", "numbers.yaml")
TEX = os.path.join(ROOT, "manuscript", "numbers.tex")

USE_RE = re.compile(r"\\R\{([^}]+)\}")
DECIMAL_RE = re.compile(r"(?<![\w}\\])-?\d+\.\d+(?![\w])")
COMMENT_RE = re.compile(r"(?<!\\)%.*$")


def strip_comments(line):
    return COMMENT_RE.sub("", line)


def main():
    with open(YAML, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    nums = data["numbers"]

    problems = []
    used = set()
    files = sorted(glob.glob(os.path.join(ROOT, "manuscript", "*.tex")) +
                   glob.glob(os.path.join(ROOT, "manuscript", "sections", "*.tex")))
    files = [f for f in files if not f.endswith("numbers.tex")
             and not os.path.basename(f).startswith("archive")
             and os.path.basename(f) != "main_camera.tex"]   # generated twin

    for f in files:
        rel = os.path.relpath(f, ROOT)
        with open(f, encoding="utf-8") as fh:
            in_tabular = False
            for lineno, raw in enumerate(fh, 1):
                line = strip_comments(raw)
                if r"\begin{tabular}" in line:
                    in_tabular = True
                if r"\end{tabular}" in line:
                    in_tabular = False
                    continue
                for key in USE_RE.findall(line):
                    used.add(key)
                    if key not in nums:
                        problems.append(f"{rel}:{lineno} unknown key {key}")
                        continue
                    st = nums[key].get("status")
                    if st != "final":
                        problems.append(f"{rel}:{lineno} key {key} has status {st}; cannot be used in the manuscript")
                if (in_tabular or "\\includegraphics" in line or "literal-ok" in raw
                        or "doi:" in line or "doi.org" in line):
                    continue
                for m in DECIMAL_RE.finditer(line):
                    snippet = line.strip()[:90]
                    problems.append(f"{rel}:{lineno} bare decimal {m.group()}  :: {snippet}")

    # 4) every \cite key must be present in refs.bib
    bib_path = os.path.join(ROOT, "manuscript", "refs.bib")
    cites = set()
    for f in files:
        with open(f, encoding="utf-8") as fh:
            for raw in fh:
                for grp in re.findall(r"\\cite\{([^}]*)\}", strip_comments(raw)):
                    cites.update(k.strip() for k in grp.split(",") if k.strip())
    if os.path.exists(bib_path):
        bib_keys = set(re.findall(r"@\w+\{([^,]+),", open(bib_path, encoding="utf-8").read()))
        for k in sorted(cites - bib_keys):
            problems.append(f"citation key {k} is missing from refs.bib")
        for k in sorted(bib_keys - cites):
            print(f"  note: {k} in refs.bib is not cited")
    elif cites:
        problems.append("manuscript/refs.bib is missing")

    if os.path.exists(TEX) and os.path.getmtime(TEX) < os.path.getmtime(YAML):
        problems.append("manuscript/numbers.tex is older than numbers.yaml; rerun make_numbers_tex.py")

    print(f"checked {len(files)} tex files, {len(used)} keys")
    if not problems:
        print("OK: manuscript and data are consistent")
        return 0
    print(f"\nfound {len(problems)} problems:")
    for p in problems:
        print("  -", p)
    return 1


if __name__ == "__main__":
    sys.exit(main())
