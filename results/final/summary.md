# Results: Stronger AI test on ARC-AGI-3

_Generated 2026-12-11 21:16 UTC_

## Setup

- Games: cn04, ft09, ls20, r11l, vc33 (ls20, ft09, vc33 plus cn04 and r11l chosen at random (seed 2026))
- Runs per game per agent: 3 (seeds 1, 2, 3)
- Move cap per run: 80
- LLM provider: anthropic; models that answered: claude-haiku-5-5 (1204 calls), claude-sonnet-5-5 (1202 calls)
- ARC-AGI-3 agents framework commit: 4743e7d
- Workflow run: GitHub Actions workflow runs run-14, run-15, run-16, run-17, run-18
- Pass threshold per axis: 0.5. Generalization is a gate: zero levels completed means Weak regardless of the other axes.
- Action types per game (seen across all agents): cn04: ACTION1, ACTION2, ACTION3, ACTION4, ACTION5, ACTION6; ft09: ACTION6; ls20: ACTION1, ACTION2, ACTION3, ACTION4; r11l: ACTION6; vc33: ACTION6
- Autonomy is not applicable in ft09, r11l, vc33 (one action type: every move is the same kind of action), so it is averaged over cn04, ls20 only and left out of those runs' pass counts.

## Headline

- **Random**: Weak in 15 of 15; levels completed per run 0.00 ± 0.00; runs completing at least one level: 0 of 15.
- **Claude Haiku 5.5**: Weak in 15 of 15; levels completed per run 0.07 ± 0.26; runs completing at least one level: 1 of 15.
- **Claude Sonnet 5.5**: Weak in 11 of 15, Stronger in 4 of 15; levels completed per run 0.53 ± 0.52; runs completing at least one level: 8 of 15.
- **HypothesisAgent**: Weak in 15 of 15; levels completed per run 0.07 ± 0.26; runs completing at least one level: 1 of 15.

## Table 1: five-axis scores (mean ± SD over runs)

| Agent | Runs | Generalization | Adaptation | Autonomy | Transfer | Robustness | Levels | Verdicts |
|---|---|---|---|---|---|---|---|---|
| Random | 15 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.99 ± 0.01 | 0.00 ± 0.00 | 0.73 ± 0.37 | 0.00 ± 0.00 | Weak 15 |
| Claude Haiku 5.5 | 15 | 0.07 ± 0.26 | 0.00 ± 0.00 | 0.93 ± 0.05 | 0.00 ± 0.00 | 0.83 ± 0.29 | 0.07 ± 0.26 | Weak 15 |
| Claude Sonnet 5.5 | 15 | 0.53 ± 0.52 | 0.27 ± 0.46 | 0.93 ± 0.06 | 0.00 ± 0.00 | 0.91 ± 0.11 | 0.53 ± 0.52 | Weak 11, Stronger 4 |
| HypothesisAgent | 15 | 0.07 ± 0.26 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.76 ± 0.37 | 0.07 ± 0.26 | Weak 15 |

## Table 2: by game

| Game | Agent | Runs | Levels (mean) | Total levels | Robustness (mean) | Verdicts |
|---|---|---|---|---|---|---|
| cn04 | Random | 3 | 0.00 | 6 | 0.64 | Weak 3 |
| cn04 | Claude Haiku 5.5 | 3 | 0.00 | 6 | 0.95 | Weak 3 |
| cn04 | Claude Sonnet 5.5 | 3 | 0.00 | 6 | 0.95 | Weak 3 |
| cn04 | HypothesisAgent | 3 | 0.00 | 6 | 0.79 | Weak 3 |
| ft09 | Random | 3 | 0.00 | 6 | 0.07 | Weak 3 |
| ft09 | Claude Haiku 5.5 | 3 | 0.00 | 6 | 0.26 | Weak 3 |
| ft09 | Claude Sonnet 5.5 | 3 | 0.33 | 6 | 0.71 | Weak 3 |
| ft09 | HypothesisAgent | 3 | 0.00 | 6 | 0.06 | Weak 3 |
| ls20 | Random | 3 | 0.00 | 7 | 0.99 | Weak 3 |
| ls20 | Claude Haiku 5.5 | 3 | 0.00 | 7 | 0.98 | Weak 3 |
| ls20 | Claude Sonnet 5.5 | 3 | 0.33 | 7 | 0.96 | Weak 2, Stronger 1 |
| ls20 | HypothesisAgent | 3 | 0.00 | 7 | 0.99 | Weak 3 |
| r11l | Random | 3 | 0.00 | 6 | 0.97 | Weak 3 |
| r11l | Claude Haiku 5.5 | 3 | 0.33 | 6 | 0.97 | Weak 3 |
| r11l | Claude Sonnet 5.5 | 3 | 1.00 | 6 | 0.97 | Weak 3 |
| r11l | HypothesisAgent | 3 | 0.33 | 6 | 0.97 | Weak 3 |
| vc33 | Random | 3 | 0.00 | 7 | 0.97 | Weak 3 |
| vc33 | Claude Haiku 5.5 | 3 | 0.00 | 7 | 0.97 | Weak 3 |
| vc33 | Claude Sonnet 5.5 | 3 | 1.00 | 7 | 0.98 | Stronger 3 |
| vc33 | HypothesisAgent | 3 | 0.00 | 7 | 0.97 | Weak 3 |

## Table 3: efficiency against human players

Human baseline = actions per level of the upper-median best first-run human playthrough (ARC-AGI-3 Technical Report), from ARC's scorecards (`scoring/human_baselines.json`). Action efficiency = A_human / A_agent averaged over completed levels (0 if none). ARC score = the benchmark's own environment score: per completed level min(1.15, (h/a)^2), levels weighted by index, capped at the weighted share of levels completed.

| Agent | Runs | Levels completed (total) | Actions to finish level 1 | Action efficiency (mean) | ARC score (mean) |
|---|---|---|---|---|---|
| Random | 15 | 0 | never | 0.000 | 0.0000 |
| Claude Haiku 5.5 | 15 | 1 | 30 on r11l (human 22) | 0.049 | 0.0017 |
| Claude Sonnet 5.5 | 15 | 8 | 64 on vc33 (human 7), 56 on vc33 (human 7), 40 on vc33 (human 7), 13 on ft09 (human 43), 24 on ls20 (human 22), 6 on r11l (human 22), 17 on r11l (human 22), 20 on r11l (human 22) | 0.713 | 0.0148 |
| HypothesisAgent | 15 | 1 | 57 on r11l (human 22) | 0.026 | 0.0005 |

| Game | Human actions, level 1 | Human actions, all levels | Move cap as a multiple of level 1 | Levels completed by any agent |
|---|---|---|---|---|
| cn04 | 29 | 789 (6 levels) | 2.8x | 0 |
| ft09 | 43 | 208 (6 levels) | 1.9x | 1 |
| ls20 | 22 | 776 (7 levels) | 3.6x | 1 |
| r11l | 22 | 233 (6 levels) | 3.6x | 5 |
| vc33 | 7 | 447 (7 levels) | 11.4x | 3 |

## Table 4: hypotheses, information and time (mean per run)

LLM agents keep up to 3 competing hypotheses per move, each predicting whether the move will change the grid and where. The code checks every prediction against what actually happened and tells the LLM. A refuted hypothesis that is gone the next move counts as eliminated; one still held counts as kept (an incorrect hypothesis pursued). Specific predictions = share of predictions naming a changed area of at most a quarter of the grid. Hypothesis efficiency = eliminated / actions. Information gained per action = new distinct grid states reached per action (applies to every agent).

| Agent | Runs | Hypotheses generated | Predictions checked | Prediction accuracy | Specific predictions | Refuted | Eliminated | Kept after refutation | Hypothesis efficiency | New states per action | Seconds per move | Tokens per move |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Random | 15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0.70 | 0.1 | n/a |
| Claude Haiku 5.5 | 15 | 47.0 | 177.9 | 0.68 | 0.61 | 54.5 | 37.9 | 16.7 | 0.467 | 0.77 | 4.0 | 4,476 |
| Claude Sonnet 5.5 | 15 | 16.5 | 147.4 | 0.88 | 0.54 | 17.4 | 9.5 | 7.9 | 0.118 | 0.91 | 6.7 | 4,460 |
| HypothesisAgent | 15 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0.70 | 0.1 | n/a |

n/a: the agent does not state hypotheses, or the run predates per-move logging.

## Table 5: LLM run integrity

A run counts as an LLM-alone result only if at least 80% of its moves were chosen by the LLM (the rest are fallback moves when the API did not answer).

| Model | Game | Seed | Moves from LLM | Invalid replies | Counted |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | cn04 | 1 | 100% | 0 | yes |
| Claude Haiku 5.5 | cn04 | 2 | 100% | 0 | yes |
| Claude Haiku 5.5 | cn04 | 3 | 100% | 0 | yes |
| Claude Haiku 5.5 | ft09 | 1 | 100% | 0 | yes |
| Claude Haiku 5.5 | ft09 | 2 | 100% | 0 | yes |
| Claude Haiku 5.5 | ft09 | 3 | 100% | 0 | yes |
| Claude Haiku 5.5 | ls20 | 1 | 100% | 0 | yes |
| Claude Haiku 5.5 | ls20 | 2 | 100% | 0 | yes |
| Claude Haiku 5.5 | ls20 | 3 | 100% | 0 | yes |
| Claude Haiku 5.5 | r11l | 1 | 100% | 0 | yes |
| Claude Haiku 5.5 | r11l | 2 | 99% | 1 | yes |
| Claude Haiku 5.5 | r11l | 3 | 100% | 0 | yes |
| Claude Haiku 5.5 | vc33 | 1 | 100% | 0 | yes |
| Claude Haiku 5.5 | vc33 | 2 | 100% | 0 | yes |
| Claude Haiku 5.5 | vc33 | 3 | 100% | 0 | yes |
| Claude Sonnet 5.5 | cn04 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | cn04 | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | cn04 | 3 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ft09 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ft09 | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ft09 | 3 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ls20 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ls20 | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ls20 | 3 | 100% | 0 | yes |
| Claude Sonnet 5.5 | r11l | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | r11l | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | r11l | 3 | 100% | 0 | yes |
| Claude Sonnet 5.5 | vc33 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | vc33 | 2 | 100% | 0 | yes |
| Claude Sonnet 5.5 | vc33 | 3 | 100% | 0 | yes |

## Table 6: LLM usage and cost

Token counts as reported by the API. Cost uses list prices (claude-haiku-5-5: $0.10 in / $0.50 out per million tokens, claude-sonnet-5-5: $2.00 in / $10.00 out per million tokens).

| Model | Game | Seed | LLM calls | Input tokens | Output tokens | Cost (USD) |
|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | cn04 | 1 | 80 | 470,209 | 53,807 | 0.0739 |
| Claude Haiku 5.5 | cn04 | 2 | 80 | 467,898 | 50,065 | 0.0718 |
| Claude Haiku 5.5 | cn04 | 3 | 80 | 466,714 | 52,292 | 0.0728 |
| Claude Haiku 5.5 | ft09 | 1 | 81 | 248,040 | 70,457 | 0.0600 |
| Claude Haiku 5.5 | ft09 | 2 | 81 | 247,805 | 75,268 | 0.0624 |
| Claude Haiku 5.5 | ft09 | 3 | 81 | 248,115 | 76,189 | 0.0629 |
| Claude Haiku 5.5 | ls20 | 1 | 81 | 265,453 | 69,865 | 0.0615 |
| Claude Haiku 5.5 | ls20 | 2 | 81 | 267,596 | 57,425 | 0.0555 |
| Claude Haiku 5.5 | ls20 | 3 | 81 | 267,737 | 59,190 | 0.0564 |
| Claude Haiku 5.5 | r11l | 1 | 80 | 255,296 | 61,151 | 0.0561 |
| Claude Haiku 5.5 | r11l | 2 | 80 | 256,254 | 63,364 | 0.0573 |
| Claude Haiku 5.5 | r11l | 3 | 78 | 270,878 | 62,344 | 0.0583 |
| Claude Haiku 5.5 | vc33 | 1 | 80 | 256,583 | 63,768 | 0.0575 |
| Claude Haiku 5.5 | vc33 | 2 | 80 | 257,875 | 62,797 | 0.0572 |
| Claude Haiku 5.5 | vc33 | 3 | 80 | 253,899 | 60,075 | 0.0554 |
| Claude Sonnet 5.5 | cn04 | 1 | 80 | 461,869 | 38,085 | 1.3046 |
| Claude Sonnet 5.5 | cn04 | 2 | 80 | 462,683 | 40,484 | 1.3302 |
| Claude Sonnet 5.5 | cn04 | 3 | 80 | 460,889 | 38,457 | 1.3063 |
| Claude Sonnet 5.5 | ft09 | 1 | 80 | 246,773 | 127,716 | 1.7707 |
| Claude Sonnet 5.5 | ft09 | 2 | 80 | 258,726 | 83,702 | 1.3545 |
| Claude Sonnet 5.5 | ft09 | 3 | 80 | 248,141 | 127,974 | 1.7760 |
| Claude Sonnet 5.5 | ls20 | 1 | 81 | 258,172 | 58,373 | 1.1001 |
| Claude Sonnet 5.5 | ls20 | 2 | 81 | 262,927 | 63,563 | 1.1615 |
| Claude Sonnet 5.5 | ls20 | 3 | 81 | 260,147 | 66,038 | 1.1807 |
| Claude Sonnet 5.5 | r11l | 1 | 79 | 280,274 | 35,532 | 0.9159 |
| Claude Sonnet 5.5 | r11l | 2 | 79 | 275,339 | 33,296 | 0.8836 |
| Claude Sonnet 5.5 | r11l | 3 | 80 | 280,912 | 29,169 | 0.8535 |
| Claude Sonnet 5.5 | vc33 | 1 | 80 | 254,334 | 57,888 | 1.0875 |
| Claude Sonnet 5.5 | vc33 | 2 | 81 | 254,887 | 47,971 | 0.9895 |
| Claude Sonnet 5.5 | vc33 | 3 | 80 | 255,136 | 49,848 | 1.0088 |
| **Total** | | | 2406 | 9,021,561 | 1,836,153 | 18.94 |

- Claude Haiku 5.5: 15 runs, $0.92 total, $0.061 per run.
- Claude Sonnet 5.5: 15 runs, $18.02 total, $1.202 per run.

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
