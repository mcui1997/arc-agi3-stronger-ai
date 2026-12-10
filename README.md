# ARC-AGI-3 Stronger-AI Test

Group 1 project for JHU EN.695.753 (Quantum AI). A measurable test of "Stronger"
AI for cybersecurity, built on the ARC-AGI-3 interactive reasoning benchmark.

Michael Cui, Molly Pate · advisor: Lanier Watkins

## What's here

| Path | What it is |
|------|------------|
| `agents/arc_hypothesis_agent.py` | Our `HypothesisAgent` (information-seeking) and a `RandomBaseline` (weak), both logging in the same format so they are directly comparable. Built to ARC's official agent interface. |
| `agents/slim_init.py` | Replaces ARC's `agents/__init__.py`, which imports every template and breaks on one (langgraph_thinking vs current Pillow). Loads only what we use. |
| `scoring/five_axis_scoring.py` | Scores a run on the five dimensions (Generalization, Adaptation, Autonomy, Transfer, Robustness) and classifies Weak / Stronger / Strong. Generalization is a **gate**: no real progress means it cannot be Stronger. |
| `scoring/compare.py` | Compares several runs and writes `comparison.json`. |
| `scoring/run_scoring.py` | Scores a single run: `python scoring/run_scoring.py metrics.json` |
| `scoring/test_five_axis.py` | Offline tests for the scoring (incl. a regression on the real zero-progress run). |
| `notebook/` | The Colab notebook version. |
| `paper/main.tex` | The IEEE paper (compiles in Overleaf). |
| `.github/workflows/run-agent.yml` | Runs the baseline and our agent, scores both, uploads the comparison. |

## Run it on GitHub (no local setup)

1. **Add your ARC key as a secret.** Repo → Settings → Secrets and variables →
   Actions → New repository secret. Name it `ARC_API_KEY`, paste your key from
   <https://arcprize.org/platform>. The key is never stored in the code.
2. **Run the workflow.** Actions tab → "Run ARC-AGI-3 Comparison" → Run workflow.
   Optionally set the game and action cap.
3. **Get the results.** When it finishes, download the `comparison-results`
   artifact (`comparison.json`, each agent's metrics, and the log). The
   comparison table is also printed in the run's log.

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
cp agents/slim_init.py ARC-AGI-3-Agents/agents/__init__.py
export ARC_API_KEY=... ARC_BASE_URL=https://arcprize.org   # do not commit the key
cd ARC-AGI-3-Agents && python main.py --agent=hypothesisagent --game=ls20
```

## Status

Done: definition, ARC-AGI-3 expertise, harness, agent + weak baseline, five-axis
scoring (with the progress gate) and tests, the comparison workflow, paper
skeleton. Next: run the comparison across several games and seeds, add an LLM
baseline for a stronger contrast, and the GenAI code comparison (paper Section
F). The quantum hypothesis-search arm is Group 2's and drops into the agent's
`decide()` seam (future work).
