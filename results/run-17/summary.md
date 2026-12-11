# Results: Stronger AI test on ARC-AGI-3

_Generated 2026-12-11 20:47 UTC_

## Setup

- Games: ls20 (requested: ls20)
- Runs per game per agent: 1 (seeds 2)
- Move cap per run: 80
- LLM provider: anthropic; models that answered: claude-sonnet-5-5 (81 calls)
- ARC-AGI-3 agents framework commit: 4743e7d
- Workflow run: https://github.com/mcui1997/arc-agi3-stronger-ai/actions/runs/48870807797
- Pass threshold per axis: 0.5. Generalization is a gate: zero levels completed means Weak regardless of the other axes.
- Action types per game (seen across all agents): ls20: ACTION1, ACTION2, ACTION3, ACTION4
- Autonomy applies in every game.

## Headline

- **Claude Sonnet 5.5**: Stronger in 1 of 1; levels completed per run 1.00 ± 0.00; runs completing at least one level: 1 of 1.

## Table 1: five-axis scores (mean ± SD over runs)

| Agent | Runs | Generalization | Adaptation | Autonomy | Transfer | Robustness | Levels | Verdicts |
|---|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 1 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.81 ± 0.00 | 0.00 ± 0.00 | 0.97 ± 0.00 | 1.00 ± 0.00 | Stronger 1 |

## Table 2: by game

| Game | Agent | Runs | Levels (mean) | Total levels | Robustness (mean) | Verdicts |
|---|---|---|---|---|---|---|
| ls20 | Claude Sonnet 5.5 | 1 | 1.00 | 7 | 0.97 | Stronger 1 |

## Table 3: efficiency against human players

Human baseline = actions per level of the upper-median best first-run human playthrough (ARC-AGI-3 Technical Report), from ARC's scorecards (`scoring/human_baselines.json`). Action efficiency = A_human / A_agent averaged over completed levels (0 if none). ARC score = the benchmark's own environment score: per completed level min(1.15, (h/a)^2), levels weighted by index, capped at the weighted share of levels completed.

| Agent | Runs | Levels completed (total) | Actions to finish level 1 | Action efficiency (mean) | ARC score (mean) |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 1 | 1 | 24 on ls20 (human 22) | 0.917 | 0.0300 |

| Game | Human actions, level 1 | Human actions, all levels | Move cap as a multiple of level 1 | Levels completed by any agent |
|---|---|---|---|---|
| ls20 | 22 | 776 (7 levels) | 3.6x | 1 |

## Table 4: hypotheses, information and time (mean per run)

LLM agents keep up to 3 competing hypotheses per move, each predicting whether the move will change the grid and where. The code checks every prediction against what actually happened and tells the LLM. A refuted hypothesis that is gone the next move counts as eliminated; one still held counts as kept (an incorrect hypothesis pursued). Specific predictions = share of predictions naming a changed area of at most a quarter of the grid. Hypothesis efficiency = eliminated / actions. Information gained per action = new distinct grid states reached per action (applies to every agent).

| Agent | Runs | Hypotheses generated | Predictions checked | Prediction accuracy | Specific predictions | Refuted | Eliminated | Kept after refutation | Hypothesis efficiency | New states per action | Seconds per move | Tokens per move |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 1 | 2.0 | 159.0 | 0.96 | 0.61 | 6.0 | 0.0 | 6.0 | 0.000 | 0.99 | 6.9 | 4,031 |

n/a: the agent does not state hypotheses, or the run predates per-move logging.

## Table 5: LLM run integrity

A run counts as an LLM-alone result only if at least 80% of its moves were chosen by the LLM (the rest are fallback moves when the API did not answer).

| Model | Game | Seed | Moves from LLM | Invalid replies | Counted |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | ls20 | 2 | 100% | 0 | yes |

## Table 6: LLM usage and cost

Token counts as reported by the API. Cost uses list prices (claude-haiku-5-5: $0.10 in / $0.50 out per million tokens, claude-sonnet-5-5: $2.00 in / $10.00 out per million tokens).

| Model | Game | Seed | LLM calls | Input tokens | Output tokens | Cost (USD) |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | ls20 | 2 | 81 | 262,927 | 63,563 | 1.1615 |
| **Total** | | | 81 | 262,927 | 63,563 | 1.16 |

- Claude Sonnet 5.5: 1 runs, $1.16 total, $1.161 per run.

## Table 7: scoring sanity check (synthetic logs)

Hand-built play logs with known behavior, scored by the same code. They show the scoring separates behaviors: only steady, varied, efficient progress is rated Stronger. These are synthetic, not ARC runs.

| Synthetic behavior | Description | Generalization | Adaptation | Autonomy | Transfer | Robustness | Verdict |
|---|---|---|---|---|---|---|---|
| Stalling | repeats one action, nothing changes, dies | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | Weak |
| Wandering | varied actions that change the grid, but no level completed | 0.00 | 0.00 | 1.00 | 0.00 | 0.65 | Weak |
| Narrow progress | completes levels with a single repeated action | 0.75 | 1.00 | 0.00 | 0.20 | 0.00 | Weak |
| Progressing | completes all 4 levels, recovers from a death, faster on later levels | 1.00 | 1.00 | 0.94 | 0.36 | 0.96 | Stronger |

## Figures

- `figures/fig_five_axis.png`: Table 1 as a chart
- `figures/fig_move_effect.png`: Robustness by game
- `figures/fig_controls.png`: Table 7 as a chart
- `figures/fig_games.png`: starting grid of each game; single grids in `figures/games/`

## Table 8: how each metric maps to the five dimensions

| Metric | What it shows | Dimension |
|---|---|---|
| Levels completed (solve rate) | solving games never seen before | Generalization |
| Action efficiency, ARC score | solving them as efficiently as people do | Generalization |
| Recovery after game over (A_d) | changing course after a setback | Adaptation |
| Hypotheses eliminated / kept after refutation | revising beliefs when evidence contradicts them | Adaptation |
| Hypotheses generated, action variety (A_u), share of moves chosen by the agent | choosing its own hypotheses and experiments | Autonomy |
| New states per action (information gain) | how much each experiment reveals | Autonomy |
| Actions per level, earlier vs later levels (T) | using what earlier levels taught | Transfer |
| Moves that changed the grid (R), prediction accuracy | acting usefully and predicting correctly in unfamiliar states | Robustness |
| Tokens and seconds per move | computational cost of the above | Cost (reported, not scored) |

Transfer needs at least two completed levels to observe; no run reached that here.

## Notes for the paper

- Because G is a pass/fail gate, completing 1 of a game's 6 or 7 levels already gives G = 1. Table 2 reports levels completed against each game's total so this is visible.
- Generalization works as a gate: G = 1 if the agent completed at least one level, else 0. Its mean across runs is therefore the share of runs that completed a level.
- Autonomy measures how varied the action choices were (normalized entropy over action types). A random agent scores high on it by construction, which is why Generalization gates the verdict. In games with one action type it is not applicable.
