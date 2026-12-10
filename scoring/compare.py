"""Compare several runs on the five axes.

Usage:
    python scoring/compare.py weak=metrics_random.json stronger=metrics_hypothesis.json

Prints a comparison table and writes comparison.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from five_axis_scoring import score_five_axes

AXES = ["G", "A_d", "A_u", "T", "R"]


def main():
    runs = {}
    for arg in sys.argv[1:]:
        if "=" not in arg:
            continue
        label, path = arg.split("=", 1)
        if not os.path.exists(path):
            print(f"[skip] {label}: file not found ({path})")
            continue
        log = json.load(open(path)).get("log", [])
        runs[label] = score_five_axes(log)

    if not runs:
        print("no runs to compare")
        return

    header = f"{'agent':16s} " + " ".join(f"{a:>5}" for a in AXES) + f" {'verdict':>10} {'passed':>7}"
    print(header)
    print("-" * len(header))
    for label, r in runs.items():
        row = f"{label:16s} " + " ".join(f"{r[a]:5.2f}" for a in AXES)
        print(row + f" {r['classification']:>10} {r['passed']:>7}")

    out = {label: {**{a: r[a] for a in AXES},
                   "classification": r["classification"],
                   "passed": r["passed"],
                   "final_levels": r["details"]["final_levels"]}
           for label, r in runs.items()}
    json.dump(out, open("comparison.json", "w"), indent=2)
    print("\nwrote comparison.json")


if __name__ == "__main__":
    main()
