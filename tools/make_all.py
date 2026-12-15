"""One-shot rebuild: collect numbers -> emit TeX macros -> consistency check.

    python tools/make_all.py
"""

from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def step(name, script):
    print(f"\n=== {name} ===")
    r = subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=ROOT)
    return r.returncode


def main():
    rc = 0
    rc |= step("1/4 collect numbers", "collect_numbers.py")
    rc |= step("2/4 emit TeX macros", "make_numbers_tex.py")
    rc |= step("3/4 bilingual markdown", "make_bilingual.py")
    rc |= step("4/4 consistency check", "check_numbers.py")
    print("\nRESULT:", "ok" if rc == 0 else "PROBLEMS (see above)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
