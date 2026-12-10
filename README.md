# ARC-AGI-3 Stronger-AI Test

Group 1 project for JHU EN.695.753 (Quantum AI). A measurable test of "Stronger"
AI for cybersecurity, built on the ARC-AGI-3 interactive reasoning benchmark.

Michael Cui, Molly Pate · advisor: Lanier Watkins

**Run it in Colab:** [open the notebook](https://colab.research.google.com/github/mcui1997/arc-agi3-stronger-ai/blob/main/notebook/ARC_AGI3_Stronger_AI_Colab.ipynb).
Add `ARC_API_KEY` and an LLM key (Gemini, Groq, OpenRouter or OpenAI) in Colab Secrets,
pick the provider in the settings cell, then Runtime → Run all.

## What's here

| Path | What it is |
|------|------------|
| `agents/arc_hypothesis_agent.py` | Our `HypothesisAgent` (information-seeking) and a `RandomBaseline` (weak), both logging in the same format so they are directly comparable. Built to ARC's official agent interface. |
| `agents/llm_agent.py` | `LLMBaseline`: the "LLM alone" agent. Gemini (free tier) sees the grid as text plus its recent moves and picks every action, writing its guess about the rules in the shared H = (W, G, P, C) format. Paced for the free tier, switches models if one runs out of daily quota, and records any fallback moves so results stay honest. |
| `agents/test_llm_agent.py` | Offline tests for the LLM agent's parsing, prompts and retry logic. |
| `agents/slim_init.py` | Replaces ARC's `agents/__init__.py`, which imports every template and breaks on one (langgraph_thinking vs current Pillow). Loads only what we use. |
| `scoring/five_axis_scoring.py` | Scores a run on the five dimensions (Generalization, Adaptation, Autonomy, Transfer, Robustness) and classifies Weak / Stronger / Strong. Generalization is a **gate**: no real progress means it cannot be Stronger. |
| `scoring/compare.py` | Compares several runs and writes `comparison.json`. |
| `scoring/run_scoring.py` | Scores a single run: `python scoring/run_scoring.py metrics.json` |
| `scoring/test_five_axis.py` | Offline tests for the scoring (incl. a regression on the real zero-progress run). |
| `notebook/ARC_AGI3_Stronger_AI_Colab.ipynb` | Colab version of the three way comparison. Installs ARC's toolkit with uv in its own environment (no pip hang, no clash with Colab), lets you pick any OpenAI compatible LLM provider, charts the five axes and shows the LLM's hypotheses. |
| `paper/main.tex` | The IEEE paper (compiles in Overleaf). |
| `.github/workflows/run-agent.yml` | Runs random, LLM and HypothesisAgent on the same game, scores all three, uploads the comparison. |

## Run it on GitHub (no local setup)

1. **Add your ARC key as a secret.** Repo → Settings → Secrets and variables →
   Actions → New repository secret. Name it `ARC_API_KEY`, paste your key from
   <https://arcprize.org/platform>. The key is never stored in the code.
   Add a second secret, `GEMINI_API_KEY`, with a free key from
   <https://aistudio.google.com> for the LLM baseline.
2. **Run the workflow.** Actions tab → "Run ARC-AGI-3 Comparison" → Run workflow.
   Optionally set the game, action cap, Gemini models and the pause between
   LLM calls. The LLM agent waits about 10 s between calls to stay inside the
   free tier, so a 40-move game takes several minutes.
3. **Get the results.** When it finishes, download the `comparison-results`
   artifact (`comparison.json`, each agent's metrics, and the log). The
   comparison table is also printed in the run's log, followed by how many of
   the LLM agent's moves actually came from the LLM. If under 80% did (for
   example the API was rate limited), the run is flagged as not a valid LLM
   baseline.

The workflow installs ARC's toolkit with **uv** (fast), which avoids the slow
`pip install` that hangs on the heavy dependency tree, and sets `ARC_BASE_URL`
without a trailing slash (ARC's `.env.example` default produces a 404).

## The scoring, honestly

The five axes are transparent proxies, each in [0, 1] with a pass threshold:

- **Generalization** — fraction of target levels completed. **This is a gate:**
  an agent that completes zero levels is Weak regardless of the other axes.
- **Adaptation** — share of setbacks (deaths) followed by renewed progress; no
  credit without progress.
- **Autonomy** — normalized entropy of action selection (a structural property;
  the gate prevents it from inflating a hollow verdict).
- **Transfer** — reduction in actions-per-level from early to late levels.
- **Robustness** — fraction of actions that actually change the world (falls back
  to 1 − deaths/actions for logs without per-action effect data).

Classification: Generalization must pass; then two or more other axes passing is
Stronger, all five is Strong, otherwise Weak. Thresholds are initial values to
calibrate against more runs.

## Run it locally

```bash
git clone https://github.com/arcprize/ARC-AGI-3-Agents.git
pip install uv && (cd ARC-AGI-3-Agents && uv pip install --system .)
cp agents/arc_hypothesis_agent.py ARC-AGI-3-Agents/agents/templates/
cp agents/llm_agent.py ARC-AGI-3-Agents/agents/templates/llm_baseline_agent.py
cp agents/slim_init.py ARC-AGI-3-Agents/agents/__init__.py
export ARC_API_KEY=... ARC_BASE_URL=https://arcprize.org   # do not commit keys
export GEMINI_API_KEY=...                                  # for llmbaseline
cd ARC-AGI-3-Agents && python main.py --agent=llmbaseline --game=ls20
```

## Status

Done: definition, ARC-AGI-3 expertise, harness, HypothesisAgent, random
baseline, LLM baseline (Gemini), five-axis scoring (with the progress gate) and
tests, the three-way comparison workflow, paper skeleton. Next: run the
comparison across several games and seeds, then the GenAI code comparison
(paper Section F). The quantum hypothesis-search arm is Group 2's and drops into
the same `decide()` seam (future work).
