# Efficiency against human players (final results)

Adds to `summary.md`. Sonnet's row comes from `per_run.csv`: it completed 0 levels in all 3 runs, so its action efficiency and ARC score are 0 by definition. The game table below covers the main experiment.

Human baseline = actions per level of the upper-median best first-run human playthrough (ARC-AGI-3 Technical Report), from ARC's scorecards (`scoring/human_baselines.json`). Action efficiency = A_human / A_agent averaged over completed levels (0 if none). ARC score = the benchmark's own environment score: per completed level min(1.15, (h/a)^2), levels weighted by index, capped at the weighted share of levels completed.

| Agent | Runs | Levels completed (total) | Actions to finish level 1 | Action efficiency (mean) | ARC score (mean) |
|---|---|---|---|---|---|
| Random | 15 | 0 | never | 0.000 | 0.0000 |
| Claude Haiku 5.5 | 15 | 0 | never | 0.000 | 0.0000 |
| Claude Sonnet 5.5 | 3 | 0 | never | 0.000 | 0.0000 |
| HypothesisAgent | 15 | 1 | 57 on r11l (human 22) | 0.026 | 0.0005 |

| Game | Human actions, level 1 | Human actions, all levels | Move cap as a multiple of level 1 | Levels completed by any agent |
|---|---|---|---|---|
| cn04 | 29 | 789 (6 levels) | 2.8x | 0 |
| ft09 | 43 | 208 (6 levels) | 1.9x | 0 |
| ls20 | 22 | 776 (7 levels) | 3.6x | 0 |
| r11l | 22 | 233 (6 levels) | 3.6x | 1 |
| vc33 | 7 | 447 (7 levels) | 11.4x | 0 |
