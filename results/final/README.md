# Final results

Main experiment (GitHub run 10: Random, Claude Haiku 5.5 and HypothesisAgent on
ls20, ft09, vc33, cn04 and r11l, 3 runs each) combined with the Claude Sonnet 5.5
check run from the Colab notebook (ls20, cn04 and ft09, 1 run each). 80 moves per
run throughout.

- `summary.md`: all tables
- `efficiency.md`, `table_efficiency.tex`: efficiency against human players (action
  efficiency and ARC's official score, using ARC's human baselines)
- `table_agents.tex`, `table_controls.tex`: IEEE-ready tables
- `figures/`: charts and game grids
- `llm_hypotheses.md`: what each LLM concluded about the games
- `per_run.csv`: one row per agent per run

Raw move logs for the main experiment are in `../run-10/raw/`. The Sonnet check's
raw logs were not included in the notebook download at the time; its per-run
scores are in `per_run.csv`.
