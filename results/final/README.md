# Final results

Built by `scoring/build_final.py` from workflow runs run-14, run-15, run-16, run-17, run-18. Every table and figure
is computed from the move logs in `raw/`.

- All four agents (Random, Claude Haiku 5.5, Claude Sonnet 5.5, HypothesisAgent):
  ls20, ft09, vc33, cn04, r11l, 3 runs each (seeds 1-3), 60 runs in all
- 80 moves per run for every agent

Files: `summary.md` (all tables), `table_*.tex` (IEEE-ready tables), `figures/`,
`llm_hypotheses.md` (what each LLM concluded), `per_run.csv` (one row per run).
