"""CLI: python scoring/run_scoring.py <metrics.json>
Prints the five-axis Stronger-AI score for a run's metrics log."""
import json
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from five_axis_scoring import score_five_axes


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "hypothesis_metrics.json"
    if not os.path.exists(path):
        print(f"metrics file not found: {path}")
        return
    log = json.load(open(path)).get("log", [])
    result = score_five_axes(log)
    print(json.dumps({k: result[k] for k in
          ("G", "A_d", "A_u", "T", "R", "classification", "passed")}, indent=2))
    print("details:", json.dumps(result["details"]))


if __name__ == "__main__":
    main()
