# Results: Stronger AI test on ARC-AGI-3

_Generated 2026-12-11 20:56 UTC_

## Setup

- Games: cn04, ft09, r11l, vc33 (requested: ft09,vc33,cn04,r11l)
- Runs per game per agent: 2 (seeds 1, 2)
- Move cap per run: 80
- LLM provider: anthropic; models that answered: claude-sonnet-5-5 (639 calls)
- ARC-AGI-3 agents framework commit: 4743e7d
- Workflow run: https://github.com/mcui1997/arc-agi3-stronger-ai/actions/runs/48870782548
- Pass threshold per axis: 0.5. Generalization is a gate: zero levels completed means Weak regardless of the other axes.
- Action types per game (seen across all agents): cn04: ACTION1, ACTION2, ACTION3, ACTION4, ACTION5; ft09: ACTION6; r11l: ACTION6; vc33: ACTION6
- Autonomy is not applicable in ft09, r11l, vc33 (one action type: every move is the same kind of action), so it is averaged over cn04 only and left out of those runs' pass counts.

## Headline

- **Claude Sonnet 5.5**: Weak in 6 of 8, Stronger in 2 of 8; levels completed per run 0.62 ± 0.52; runs completing at least one level: 5 of 8.

## Table 1: five-axis scores (mean ± SD over runs)

| Agent | Runs | Generalization | Adaptation | Autonomy | Transfer | Robustness | Levels | Verdicts |
|---|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 8 | 0.62 ± 0.52 | 0.25 ± 0.46 | 0.95 ± 0.03 | 0.00 ± 0.00 | 0.90 ± 0.12 | 0.62 ± 0.52 | Weak 6, Stronger 2 |

## Table 2: by game

| Game | Agent | Runs | Levels (mean) | Total levels | Robustness (mean) | Verdicts |
|---|---|---|---|---|---|---|
| cn04 | Claude Sonnet 5.5 | 2 | 0.00 | 6 | 0.95 | Weak 2 |
| ft09 | Claude Sonnet 5.5 | 2 | 0.50 | 6 | 0.72 | Weak 2 |
| r11l | Claude Sonnet 5.5 | 2 | 1.00 | 6 | 0.96 | Weak 2 |
| vc33 | Claude Sonnet 5.5 | 2 | 1.00 | 7 | 0.98 | Stronger 2 |

## Table 3: efficiency against human players

Human baseline = actions per level of the upper-median best first-run human playthrough (ARC-AGI-3 Technical Report), from ARC's scorecards (`scoring/human_baselines.json`). Action efficiency = A_human / A_agent averaged over completed levels (0 if none). ARC score = the benchmark's own environment score: per completed level min(1.15, (h/a)^2), levels weighted by index, capped at the weighted share of levels completed.

| Agent | Runs | Levels completed (total) | Actions to finish level 1 | Action efficiency (mean) | ARC score (mean) |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 8 | 5 | 40 on vc33 (human 7), 64 on vc33 (human 7), 13 on ft09 (human 43), 20 on r11l (human 22), 6 on r11l (human 22) | 1.045 | 0.0180 |

| Game | Human actions, level 1 | Human actions, all levels | Move cap as a multiple of level 1 | Levels completed by any agent |
|---|---|---|---|---|
| cn04 | 29 | 789 (6 levels) | 2.8x | 0 |
| ft09 | 43 | 208 (6 levels) | 1.9x | 1 |
| r11l | 22 | 233 (6 levels) | 3.6x | 2 |
| vc33 | 7 | 447 (7 levels) | 11.4x | 2 |

## Table 4: hypotheses, information and time (mean per run)

LLM agents keep up to 3 competing hypotheses per move, each predicting whether the move will change the grid and where. The code checks every prediction against what actually happened and tells the LLM. A refuted hypothesis that is gone the next move counts as eliminated; one still held counts as kept (an incorrect hypothesis pursued). Specific predictions = share of predictions naming a changed area of at most a quarter of the grid. Hypothesis efficiency = eliminated / actions. Information gained per action = new distinct grid states reached per action (applies to every agent).

| Agent | Runs | Hypotheses generated | Predictions checked | Prediction accuracy | Specific predictions | Refuted | Eliminated | Kept after refutation | Hypothesis efficiency | New states per action | Seconds per move | Tokens per move |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | 8 | 13.9 | 146.0 | 0.87 | 0.54 | 18.2 | 8.0 | 10.2 | 0.099 | 0.90 | 6.5 | 4,567 |

n/a: the agent does not state hypotheses, or the run predates per-move logging.

## Table 5: LLM run integrity

A run counts as an LLM-alone result only if at least 80% of its moves were chosen by the LLM (the rest are fallback moves when the API did not answer).

| Model | Game | Seed | Moves from LLM | Invalid replies | Counted |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 | cn04 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | cn04 | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ft09 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ft09 | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | r11l | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | r11l | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | vc33 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | vc33 | 2 | 100% | 0 | yes |

## Table 6: LLM usage and cost

Token counts as reported by the API. Cost uses list prices (claude-haiku-5-5: $0.10 in / $0.50 out per million tokens, claude-sonnet-5-5: $2.00 in / $10.00 out per million tokens).

| Model | Game | Seed | LLM calls | Input tokens | Output tokens | Cost (USD) |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.5 | cn04 | 1 | 80 | 461,869 | 38,085 | 1.3046 |
| Claude Sonnet 5.5 | cn04 | 2 | 80 | 462,683 | 40,484 | 1.3302 |
| Claude Sonnet 5.5 | ft09 | 1 | 80 | 246,773 | 127,716 | 1.7707 |
| Claude Sonnet 5.5 | ft09 | 2 | 80 | 258,726 | 83,702 | 1.3545 |
| Claude Sonnet 5.5 | r11l | 1 | 79 | 280,274 | 35,532 | 0.9159 |
| Claude Sonnet 5.5 | r11l | 2 | 79 | 275,339 | 33,296 | 0.8836 |
| Claude Sonnet 5.5 | vc33 | 1 | 80 | 254,334 | 57,888 | 1.0875 |
| Claude Sonnet 5.5 | vc33 | 2 | 81 | 254,887 | 47,971 | 0.9895 |
| **Total** | | | 639 | 2,494,885 | 464,674 | 9.64 |

- Claude Sonnet 5.5: 8 runs, $9.64 total, $1.205 per run.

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
