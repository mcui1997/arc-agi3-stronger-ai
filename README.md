# ARC-AGI-3 Stronger-AI Test

Group 1 project for JHU EN.695.753 (Quantum AI). A measurable test of "Stronger"
AI for cybersecurity, built on the ARC-AGI-3 interactive reasoning benchmark.

Michael Cui, Molly Pate · advisor: Lanier Watkins

- **Final results:** [`results/final/summary.md`](results/final/summary.md)
  (tables), [`results/final/figures/`](results/final/figures) (figures),
  [`results/final/table_agents.tex`](results/final/table_agents.tex) (IEEE table).
- **Colab (final notebook):** [open it](https://colab.research.google.com/github/mcui1997/arc-agi3-stronger-ai/blob/main/notebook/ARC_AGI3_Stronger_AI_Colab.ipynb).
  Run all shows the final tables and figures from this repo with no keys needed.
  Add `ARC_API_KEY` (and an LLM key) in Colab Secrets only to replay agents live.

## Headline result

5 ARC-AGI-3 games (ls20, ft09, vc33, cn04, r11l) × 3 runs × 4 agents, 80 moves
each: 60 runs. All 30 LLM runs are valid (every move chosen by the LLM). Total
LLM cost $18.94 (Haiku $0.92, Sonnet $18.02).

| Agent | Verdicts | Runs completing a level |
|---|---|---|
| Random | Weak 15 | 0 of 15 |
| Claude Haiku 5.5 (LLM alone) | Weak 15 | 1 of 15 |
| Claude Sonnet 5.5 (LLM alone) | Weak 11, Stronger 4 | 8 of 15 |
| Rule-based (our HypothesisAgent) | Weak 15 | 1 of 15 |

- **Claude Sonnet 5.5** is the only agent rated Stronger (all 3 vc33 runs, 1 ls20
  run). It completed level 1 of r11l in all 3 runs (6, 17 and 20 actions vs 22
  for the human baseline) and level 1 of ft09 in 13 actions (human 43). No agent
  completed a second level, so Transfer is 0 everywhere.
- **Hypotheses:** Sonnet kept a small, accurate hypothesis set (16.5 generated
  per run, 88% of predictions correct); Haiku churned through more (47 per run,
  68% correct) and eliminated more per action (0.47 vs 0.12) without solving more.
- **Cost of the gain:** Sonnet costs about 20× Haiku per run ($1.20 vs $0.06)
  for 8 vs 1 runs completing a level.
- **Scoring sanity check** (synthetic logs): only steady, varied, efficient
  progress is rated Stronger, so the verdicts come from the agents, not from a
  scoring that can only say one thing.

## What's here

| Path | What it is |
|------|------------|
| `agents/llm_agent.py` | `LLMBaseline`, the "LLM alone" agent. The LLM sees the grid as text plus its recent moves and their effects, picks every action, and keeps up to 3 testable hypotheses, each with a prediction of where the next action will change the grid; the code checks each prediction against what happened and reports CONFIRMED / REFUTED back on the next turn. Works with any OpenAI-compatible provider; presets for Claude (default), OpenAI, Gemini, OpenRouter, NVIDIA, Groq and Mistral. Records tokens and any fallback moves. |
| `agents/arc_hypothesis_agent.py` | Our `HypothesisAgent` (information seeking) and `RandomBaseline`, all logging in the same format. Built to ARC's official agent interface. |
| `agents/slim_init.py` | Replaces ARC's `agents/__init__.py`, which imports every template and breaks on one (langgraph_thinking vs current Pillow). Loads only what we use. |
| `agents/test_llm_agent.py` | Offline tests for the LLM agent (parsing, prompts, retries, provider presets). |
| `scoring/five_axis_scoring.py` | The five-axis score and Weak / Stronger / Strong verdict. |
| `scoring/controls.py` | Synthetic play logs with known behavior (scoring sanity check). |
| `scoring/aggregate.py` | Turns raw run logs into the tables, LaTeX, figures and LLM examples in `results/`. |
| `scoring/build_final.py` | Builds `results/final/` from the workflow runs. |
| `scoring/compare.py`, `scoring/run_scoring.py` | Quick comparison of a few runs; score a single run. |
| `scoring/test_five_axis.py` | Offline tests for the scoring. |
| `results/run-N/` | Output of an experiment run, including `raw/` (every move log), so all tables and figures can be rebuilt without replaying games. |
| `notebook/ARC_AGI3_Stronger_AI_Colab.ipynb` | Final notebook: loads the final results and rebuilds every table and figure; can optionally replay agents live. |
| `paper/main.tex` | The IEEE paper (compiles in Overleaf). |
| `.github/workflows/run-agent.yml` | The experiment: one click runs every game and repeat in parallel and commits the results. |

## Run the experiment on GitHub

1. **Secrets** (repo → Settings → Secrets and variables → Actions): `ARC_API_KEY`
   from <https://arcprize.org/platform>, and an LLM key, by default
   `ANTHROPIC_API_KEY` (prepaid credits at platform.claude.com). Keys never
   appear in the code.
2. **Run:** Actions → "Run ARC-AGI-3 Experiment" → Run workflow. Inputs: games,
   repeat runs, move cap, LLM provider and models. Tick "check only" to just list
   the games your key can play and test the LLM key (about a minute).
3. **Results:** the run page shows the summary, and the tables and figures are
   committed to `results/run-<number>/`.

How it works: a setup job lists the games and checks the LLM key; one job per
(game, run) plays all three agents in parallel; a results job builds everything
with `scoring/aggregate.py`. ARC's framework is pinned to a fixed commit and
installed with **uv** (a plain `pip install .` hangs on its dependency tree).
`ARC_BASE_URL` is set without a trailing slash (the `.env.example` default gives
a 404).

## The scoring

The five axes are transparent proxies, each in [0, 1] with a pass threshold of 0.5:

- **Generalization (G):** 1 if the agent completed at least one level, else 0.
  **This is a gate:** an agent that completes zero levels is Weak regardless of
  the other axes. Its mean across runs is the share of runs that completed a level.
- **Adaptation (A_d):** share of setbacks (game overs) followed by renewed
  progress; no credit without progress.
- **Autonomy (A_u):** normalized entropy over the action types the agent chose.
  Not applicable in games that offer a single action type (click-only games such
  as ft09, r11l and vc33), where it would be 0 for every agent by construction.
- **Transfer (T):** reduction in actions per level from earlier to later levels.
- **Robustness (R):** share of moves that actually changed the grid.

Verdict: Generalization must pass; then G plus at least two other axes passing
is Stronger, all applicable axes passing is Strong, otherwise Weak. A random
agent scores high on Autonomy by construction, which is why the gate exists.

An LLM run counts only if at least 80% of its moves came from the LLM (the rest
are fallback moves when the API did not answer); otherwise it is excluded and
listed.

## Run it locally

```bash
git clone https://github.com/arcprize/ARC-AGI-3-Agents.git
cd ARC-AGI-3-Agents && git checkout 4743e7d0aaae0ded0d98a89a7e282e63564cd58b && cd ..
pip install uv && (cd ARC-AGI-3-Agents && uv pip install --system .)
cp agents/arc_hypothesis_agent.py ARC-AGI-3-Agents/agents/templates/
cp agents/llm_agent.py ARC-AGI-3-Agents/agents/templates/llm_baseline_agent.py
cp agents/slim_init.py ARC-AGI-3-Agents/agents/__init__.py
export ARC_API_KEY=... ARC_BASE_URL=https://arcprize.org   # do not commit keys
export ANTHROPIC_API_KEY=...                               # for llmbaseline
export ARC_METRICS_PATH=$PWD/metrics_llm.json ARC_MAX_ACTIONS=80
cd ARC-AGI-3-Agents && python main.py --agent=llmbaseline --game=ls20
python ../scoring/run_scoring.py ../metrics_llm.json
```

## Status

Done: definition, ARC-AGI-3 harness, Random / LLM alone / rule-based HypothesisAgent,
five-axis scoring with the progress gate and a synthetic sanity check, the
experiment workflow, and final results (runs 14-18, `results/final`). Remaining: the paper text and
the presentation. The quantum hypothesis-search arm is Group 2's; it plugs into
the same `decide()` seam and would run on the same games as a fourth agent.
