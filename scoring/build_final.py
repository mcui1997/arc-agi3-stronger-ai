"""Assemble results/final from the experiment's workflow runs.

Usage:
    python scoring/build_final.py --main results/run-14 --sonnet results/run-15 results/run-16 results/run-17

Copies the raw move logs into results/final/raw/main (Random, Claude Haiku 5.5,
HypothesisAgent) and results/final/raw/sonnet (Claude Sonnet 5.5), then rebuilds
every table and figure from those logs with scoring/aggregate.py.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def copy_raw(run_dirs, dest, only=None):
    n = 0
    for run in run_dirs:
        for f in glob.glob(os.path.join(run, "raw", "**", "metrics_*.json"), recursive=True):
            if only and os.path.basename(f) not in only:
                continue
            rel = os.path.relpath(f, os.path.join(run, "raw"))
            out = os.path.join(dest, rel)
            if os.path.exists(out):
                sys.exit(f"duplicate run log {rel} (from {run}); check the seeds")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copy(f, out)
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", nargs="+", required=True, help="run folders with Random, Haiku, HypothesisAgent")
    ap.add_argument("--sonnet", nargs="+", required=True, help="run folders with the Sonnet runs")
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "final"))
    ap.add_argument("--max-actions", default="80")
    args = ap.parse_args()

    shutil.rmtree(args.out, ignore_errors=True)
    raw = os.path.join(args.out, "raw")
    n_main = copy_raw(args.main, os.path.join(raw, "main"))
    n_son = copy_raw(args.sonnet, os.path.join(raw, "sonnet"), only={"metrics_llm.json"})
    print(f"copied {n_main} main logs and {n_son} Sonnet logs")

    runs = ", ".join(os.path.basename(r) for r in args.main + args.sonnet)
    subprocess.run([sys.executable, os.path.join(HERE, "aggregate.py"), raw, args.out,
                    "provider=anthropic", f"max_actions={args.max_actions}", "arc_commit=4743e7d",
                    f"run_url=GitHub Actions workflow runs {runs}",
                    "game_selection=ls20, ft09, vc33 plus cn04 and r11l chosen at random (seed 2026)"],
                   check=True)

    with open(os.path.join(args.out, "README.md"), "w") as fh:
        fh.write(f"""# Final results

Built by `scoring/build_final.py` from workflow runs {runs}. Every table and figure
is computed from the move logs in `raw/`.

- All four agents (Random, Claude Haiku 5.5, Claude Sonnet 5.5, HypothesisAgent):
  ls20, ft09, vc33, cn04, r11l, 3 runs each (seeds 1-3), 60 runs in all
- {args.max_actions} moves per run for every agent

Files: `summary.md` (all tables), `table_*.tex` (IEEE-ready tables), `figures/`,
`llm_hypotheses.md` (what each LLM concluded), `per_run.csv` (one row per run).
""")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
