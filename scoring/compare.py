"""Compare several runs on the five axes.

Usage:
    python scoring/compare.py random=metrics_random.json llm=metrics_llm.json \
                              hypothesis=metrics_hypothesis.json

Prints a comparison table and writes comparison.json. For the LLM run it also
prints how many moves the LLM actually made versus fallback moves, so a run
where the API was unavailable is never mistaken for a real LLM result.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from five_axis_scoring import score_five_axes

AXES = ["G", "A_d", "A_u", "T", "R"]


def main():
    runs, llm_stats = {}, {}
    for arg in sys.argv[1:]:
        if "=" not in arg:
            continue
        label, path = arg.split("=", 1)
        if not os.path.exists(path):
            print(f"[skip] {label}: file not found ({path}); that agent likely crashed, see its step log")
            continue
        data = json.load(open(path))
        runs[label] = score_five_axes(data.get("log", []))
        if "llm" in data:
            llm_stats[label] = data["llm"]

    if not runs:
        print("no runs to compare")
        return

    header = f"{'agent':16s} " + " ".join(f"{a:>5}" for a in AXES) + \
        f" {'levels':>7} {'verdict':>10} {'passed':>7}"
    print(header)
    print("-" * len(header))
    for label, r in runs.items():
        row = f"{label:16s} " + " ".join("  n/a" if r[a] is None else f"{r[a]:5.2f}" for a in AXES)
        print(row + f" {r['details']['final_levels']:>7} {r['classification']:>10} {r['passed']:>7}")

    for label, s in llm_stats.items():
        llm_moves, fb = s.get("llm_moves", 0), s.get("fallback_moves", 0)
        total = llm_moves + fb
        share = f"{100 * llm_moves / total:.0f}%" if total else "n/a"
        print(f"\n[{label}] LLM chose {llm_moves} of {total} moves ({share}); "
              f"fallback moves: {fb}; invalid replies: {s.get('invalid_replies', 0)}")
        print(f"[{label}] models used: {s.get('models_used', {})}  errors: {s.get('errors', {})}")
        if s.get("last_error"):
            print(f"[{label}] last API error: {s['last_error']}")
        if total and llm_moves / total < 0.8:
            print(f"[{label}] WARNING: under 80% of moves came from the LLM; "
                  f"treat this run as not a valid LLM baseline.")

    out = {label: {**{a: r[a] for a in AXES},
                   "classification": r["classification"],
                   "passed": r["passed"],
                   "final_levels": r["details"]["final_levels"],
                   **({"llm": llm_stats[label]} if label in llm_stats else {})}
           for label, r in runs.items()}
    json.dump(out, open("comparison.json", "w"), indent=2)
    print("\nwrote comparison.json")


if __name__ == "__main__":
    main()
