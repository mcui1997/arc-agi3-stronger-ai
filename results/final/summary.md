# Results: Stronger AI test on ARC-AGI-3

_Generated 2026-12-11 07:22 UTC_

## Setup

- Games: cn04, ft09, ls20, r11l, vc33
- Runs per game per agent: 3 (seeds 1, 2, 3)
- Move cap per run: 80
- LLM provider: anthropic; models that answered: claude-haiku-5-5 (1206 calls), claude-sonnet-5-5 (241 calls)
- ARC-AGI-3 agents framework commit: 4743e7d
- Workflow run: local
- Pass threshold per axis: 0.5. Generalization is a gate: zero levels completed means Weak regardless of the other axes.
- Action types per game (seen across all agents): cn04: ACTION1, ACTION2, ACTION3, ACTION4, ACTION5, ACTION6; ft09: ACTION6; ls20: ACTION1, ACTION2, ACTION3, ACTION4; r11l: ACTION6; vc33: ACTION6
- Autonomy is not applicable in ft09, r11l, vc33 (one action type: every move is the same kind of action), so it is averaged over cn04, ls20 only and left out of those runs' pass counts.

## Headline

- **Random**: Weak in 15 of 15; levels completed per run 0.00 ± 0.00; runs completing at least one level: 0 of 15.
- **Claude Haiku 5.5**: Weak in 15 of 15; levels completed per run 0.00 ± 0.00; runs completing at least one level: 0 of 15.
- **Claude Sonnet 5.5**: Weak in 3 of 3; levels completed per run 0.00 ± 0.00; runs completing at least one level: 0 of 3.
- **HypothesisAgent**: Weak in 15 of 15; levels completed per run 0.07 ± 0.26; runs completing at least one level: 1 of 15.

## Table 1: five-axis scores (mean ± SD over runs)

| Agent | Runs | Generalization | Adaptation | Autonomy | Transfer | Robustness | Levels | Verdicts |
|---|---|---|---|---|---|---|---|---|
| Random | 15 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.99 ± 0.01 | 0.00 ± 0.00 | 0.73 ± 0.37 | 0.00 ± 0.00 | Weak 15 |
| Claude Haiku 5.5 | 15 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.98 ± 0.02 | 0.00 ± 0.00 | 0.79 ± 0.34 | 0.00 ± 0.00 | Weak 15 |
| Claude Sonnet 5.5 | 3 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.89 ± 0.12 | 0.00 ± 0.00 | 0.88 ± 0.15 | 0.00 ± 0.00 | Weak 3 |
| HypothesisAgent | 15 | 0.07 ± 0.26 | 0.00 ± 0.00 | 1.00 ± 0.00 | 0.00 ± 0.00 | 0.76 ± 0.37 | 0.07 ± 0.26 | Weak 15 |

## Table 2: by game

| Game | Agent | Runs | Levels (mean) | Total levels | Robustness (mean) | Verdicts |
|---|---|---|---|---|---|---|
| cn04 | Random | 3 | 0.00 | 6 | 0.64 | Weak 3 |
| cn04 | Claude Haiku 5.5 | 3 | 0.00 | 6 | 0.88 | Weak 3 |
| cn04 | Claude Sonnet 5.5 | 1 | 0.00 | 6 | 0.96 | Weak 1 |
| cn04 | HypothesisAgent | 3 | 0.00 | 6 | 0.79 | Weak 3 |
| ft09 | Random | 3 | 0.00 | 6 | 0.07 | Weak 3 |
| ft09 | Claude Haiku 5.5 | 3 | 0.00 | 6 | 0.16 | Weak 3 |
| ft09 | Claude Sonnet 5.5 | 1 | 0.00 | 6 | 0.70 | Weak 1 |
| ft09 | HypothesisAgent | 3 | 0.00 | 6 | 0.06 | Weak 3 |
| ls20 | Random | 3 | 0.00 | 7 | 0.99 | Weak 3 |
| ls20 | Claude Haiku 5.5 | 3 | 0.00 | 7 | 0.99 | Weak 3 |
| ls20 | Claude Sonnet 5.5 | 1 | 0.00 | 7 | 0.96 | Weak 1 |
| ls20 | HypothesisAgent | 3 | 0.00 | 7 | 0.99 | Weak 3 |
| r11l | Random | 3 | 0.00 | 6 | 0.97 | Weak 3 |
| r11l | Claude Haiku 5.5 | 3 | 0.00 | 6 | 0.97 | Weak 3 |
| r11l | HypothesisAgent | 3 | 0.33 | 6 | 0.97 | Weak 3 |
| vc33 | Random | 3 | 0.00 | 7 | 0.97 | Weak 3 |
| vc33 | Claude Haiku 5.5 | 3 | 0.00 | 7 | 0.97 | Weak 3 |
| vc33 | HypothesisAgent | 3 | 0.00 | 7 | 0.97 | Weak 3 |

## Table 3: LLM run integrity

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
| Claude Sonnet 5.5 | ft09 | 1 | 100% | 0 | yes |
| Claude Sonnet 5.5 | ls20 | 1 | 100% | 0 | yes |

## Table 4: LLM usage and cost

Token counts as reported by the API. Cost uses list prices (claude-haiku-5-5: $0.10 in / $0.50 out per million tokens, claude-sonnet-5-5: $2.00 in / $10.00 out per million tokens).

| Model | Game | Seed | LLM calls | Input tokens | Output tokens | Cost (USD) |
|---|---|---|---|---|---|---|
| Claude Haiku 5.5 | cn04 | 1 | 80 | 417,776 | 21,026 | 0.0523 |
| Claude Haiku 5.5 | cn04 | 2 | 80 | 415,616 | 33,745 | 0.0584 |
| Claude Haiku 5.5 | cn04 | 3 | 80 | 417,797 | 20,629 | 0.0521 |
| Claude Haiku 5.5 | ft09 | 1 | 81 | 201,040 | 44,649 | 0.0424 |
| Claude Haiku 5.5 | ft09 | 2 | 81 | 201,421 | 46,202 | 0.0432 |
| Claude Haiku 5.5 | ft09 | 3 | 81 | 199,545 | 41,090 | 0.0405 |
| Claude Haiku 5.5 | ls20 | 1 | 81 | 215,153 | 27,269 | 0.0351 |
| Claude Haiku 5.5 | ls20 | 2 | 81 | 214,622 | 27,448 | 0.0352 |
| Claude Haiku 5.5 | ls20 | 3 | 81 | 214,807 | 27,059 | 0.0350 |
| Claude Haiku 5.5 | r11l | 1 | 80 | 209,879 | 40,694 | 0.0413 |
| Claude Haiku 5.5 | r11l | 2 | 80 | 210,068 | 39,875 | 0.0409 |
| Claude Haiku 5.5 | r11l | 3 | 80 | 210,333 | 43,478 | 0.0428 |
| Claude Haiku 5.5 | vc33 | 1 | 80 | 209,792 | 42,934 | 0.0424 |
| Claude Haiku 5.5 | vc33 | 2 | 80 | 209,510 | 43,779 | 0.0428 |
| Claude Haiku 5.5 | vc33 | 3 | 80 | 209,559 | 43,367 | 0.0426 |
| Claude Sonnet 5.5 | cn04 | 1 | 80 | 415,287 | 31,165 | 1.1422 |
| Claude Sonnet 5.5 | ft09 | 1 | 80 | 204,566 | 119,228 | 1.6014 |
| Claude Sonnet 5.5 | ls20 | 1 | 81 | 212,253 | 49,101 | 0.9155 |
| **Total** | | | 1447 | 4,589,024 | 742,738 | 4.31 |

- Claude Haiku 5.5: 15 runs, $0.65 total, $0.043 per run.
- Claude Sonnet 5.5: 3 runs, $3.66 total, $1.220 per run.

## Table 5: scoring sanity check (synthetic logs)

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
- `figures/fig_controls.png`: Table 5 as a chart
- `figures/fig_games.png`: starting grid of each game; single grids in `figures/games/`

## Notes for the paper

- Because G is a pass/fail gate, completing 1 of a game's 6 or 7 levels already gives G = 1. Table 2 reports levels completed against each game's total so this is visible.
- Generalization works as a gate: G = 1 if the agent completed at least one level, else 0. Its mean across runs is therefore the share of runs that completed a level.
- Autonomy measures how varied the action choices were (normalized entropy over action types). A random agent scores high on it by construction, which is why Generalization gates the verdict. In games with one action type it is not applicable.
