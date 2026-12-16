"""Fill the bilingual Markdown template with values from results/numbers.yaml.

    python tools/make_bilingual.py

Placeholders are written as {{key}}; keys and formats come from the registry, so
the Markdown can never drift from the PDF.  Unknown keys or non-final statuses
are hard errors.
"""

from __future__ import annotations

import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(ROOT, "manuscript", "bilingual_template.md")
OUT = os.path.join(ROOT, "manuscript", "bilingual.md")
YAML = os.path.join(ROOT, "results", "numbers.yaml")

PH = re.compile(r"\{\{([a-zA-Z0-9_.]+)\}\}")


def fmt(entry):
    v = entry["value"]
    f = entry.get("fmt", "%s")
    if isinstance(v, list):
        return "--".join(f % x for x in v)
    return f % v if isinstance(v, (int, float)) else str(v)


def main():
    with open(YAML, encoding="utf-8") as fh:
        nums = yaml.safe_load(fh)["numbers"]
    text = open(TEMPLATE, encoding="utf-8").read()

    missing, blocked = [], []
    seen = set()

    def sub(m):
        key = m.group(1)
        seen.add(key)
        if key not in nums:
            missing.append(key)
            return m.group(0)
        if nums[key].get("status") != "final":
            blocked.append((key, nums[key].get("status")))
        return fmt(nums[key])

    out = PH.sub(sub, text)
    if missing:
        print("unknown keys:", ", ".join(sorted(set(missing))))
    if blocked:
        for k, s in blocked:
            print(f"non-final status: {k} ({s})")
    if missing or blocked:
        return 1

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"{len(seen)} values injected -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
