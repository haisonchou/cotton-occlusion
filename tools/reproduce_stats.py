"""Re-run the E28/E31/E32/E33 statistics and the E32-P pooled control.

No rendering and no raw field data are needed: every script reads the per-view
CSV files shipped under experiments/*/out.  The script writes the analysis
tables in place (they should match the committed copies), then calls
tools/verify_key_numbers.py.

    python tools/reproduce_stats.py
    python tools/reproduce_stats.py --skip-verify
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCRIPTS = [
    "experiments/E28_bounded_calibration/analyze.py",
    "experiments/E33_geometry_ablation/run.py",
    "experiments/E33_geometry_ablation/run_extra.py",
    "experiments/E31_dual_view/run.py",
    "experiments/E32_scene_calibration/analyze.py",
    "experiments/E32_scene_calibration/direct_tests.py",
    "experiments/E32_scene_calibration/interaction_diagnostics.py",
    "experiments/E32_scene_calibration/repeated_splits.py",
    "experiments/E32_scene_calibration/pooled_control.py",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--skip-verify", action="store_true",
                    help="run the analysis scripts but skip the key-number checks")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    for rel in SCRIPTS:
        print(f"\n=== {rel} ===", flush=True)
        cmd = [sys.executable, str(ROOT / rel)]
        kwargs = {"cwd": ROOT, "check": True}
        if not args.verbose:
            kwargs["stdout"] = subprocess.DEVNULL
            kwargs["stderr"] = subprocess.DEVNULL
        subprocess.run(cmd, **kwargs)

    print("\n=== tools/verify_key_numbers.py ===", flush=True)
    if args.skip_verify:
        print("skipped")
        return 0
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "verify_key_numbers.py")],
                       cwd=ROOT)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
