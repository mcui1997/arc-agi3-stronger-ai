# ARC-AGI-3 Stronger-AI Test

Group 1 project for JHU EN.695.753 (Quantum AI). A measurable test of "Stronger"
AI for cybersecurity, built on the ARC-AGI-3 interactive reasoning benchmark.

Michael Cui, Molly Pate · advisor: Lanier Watkins

## What's here

| Path | What it is |
|------|------------|
| `agents/arc_hypothesis_agent.py` | Our information-seeking agent. Externalizes `H = (W, G, P, C)` hypotheses and prefers the least-tried, most-effective action. Built to ARC's official agent interface; verified offline. |
| `scoring/five_axis_scoring.py` | Turns a run log into the five dimensions (Generalization, Adaptation, Autonomy, Transfer, Robustness) with thresholds and a Weak / Stronger / Strong verdict. |
| `scoring/run_scoring.py` | CLI: `python scoring/run_scoring.py hypothesis_metrics.json` |
| `notebook/` | The Colab notebook version. |
| `paper/main.tex` | The IEEE paper (compiles in Overleaf). |
| `.github/workflows/run-agent.yml` | Runs the agent on GitHub's servers, unattended. |

## Run it on GitHub (no local setup)

1. **Add your ARC key as a secret.** Repo → Settings → Secrets and variables →
   Actions → New repository secret. Name it `ARC_API_KEY`, paste your key from
   <https://arcprize.org/platform>. The key is never stored in the code.
2. **Run the workflow.** Actions tab → "Run ARC-AGI-3 Agent" → Run workflow.
   Optionally set the game and action cap.
3. **Get the results.** When it finishes, open the run and download the
   `run-results` artifact (`hypothesis_metrics.json` plus the log). The five-axis
   score is printed in the run's log too.

The workflow installs ARC's toolkit with **uv** (fast), which avoids the slow
`pip install` that can hang on the heavy dependency tree.

## Run it locally

```bash
git clone https://github.com/arcprize/ARC-AGI-3-Agents.git
pip install uv && (cd ARC-AGI-3-Agents && uv pip install --system .)
cp agents/arc_hypothesis_agent.py ARC-AGI-3-Agents/agents/templates/
# register HypothesisAgent in ARC-AGI-3-Agents/agents/__init__.py, then:
export ARC_API_KEY=...        # do not commit this
cd ARC-AGI-3-Agents && python main.py --agent=hypothesisagent --game=ls20
```

## Status

Done: definition, ARC-AGI-3 expertise, harness + agent, five-axis scoring, paper
skeleton. Next: Weak-vs-Stronger comparison, GenAI code comparison (paper Section
F), write-up from real runs. The quantum hypothesis-search arm is Group 2's and
drops into the same action-selection seam (future work).
