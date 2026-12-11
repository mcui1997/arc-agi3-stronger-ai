"""Builds notebook/ARC_AGI3_Stronger_AI_Colab.ipynb (final, concise version)."""
import json
import sys

cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")})


def code(text):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": text.strip("\n")})


md(r"""
# Stronger AI on ARC-AGI-3

Michael Cui, Molly Pate · Advisor: Lanier Watkins · JHU EN.695.753 Quantum AI

We test whether an AI agent is "Weak" or "Stronger" by having it play ARC-AGI-3 games it has never
seen, scored on five axes (Generalization, Adaptation, Autonomy, Transfer, Robustness) and on the
efficiency, hypothesis and information metrics. Agents: a random baseline, two LLMs that play on
their own (Claude Haiku 5.5 and Claude Sonnet 5.5) and our rule-based HypothesisAgent.

**Runtime → Run all** shows the final results; no keys needed. To watch agents play live, list them
in `AGENTS` and add `ARC_API_KEY` (and `ANTHROPIC_API_KEY` for the LLMs) in Colab Secrets.
""")

md("## Settings")
code(r"""
AGENTS = []                      # to play live, add any of: "random", "haiku", "sonnet", "hypothesis"
GAMES = ["ls20"]                 # games to play live (the final results used ls20, ft09, vc33, cn04, r11l)
RUNS = 1                         # live runs per game
MAX_ACTIONS = 80                 # moves per run (same as the final results)
INCLUDE_FINAL_RESULTS = True     # include the final results from the repo
""")

md("## Setup")
code(r"""
import glob, os, re, shutil, subprocess, sys, time

BASE = os.environ.get("NB_BASE", "/content")
ARC_DIR, OUR_DIR, ENV_DIR = f"{BASE}/ARC-AGI-3-Agents", f"{BASE}/arc-agi3-stronger-ai", f"{BASE}/arcenv"
PY = f"{ENV_DIR}/bin/python"
ARC_REF = "4743e7d0aaae0ded0d98a89a7e282e63564cd58b"   # ARC framework version used in the main run

def sh(cmd, cwd=None):
    r = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-3000:])
        raise RuntimeError(cmd)
    return r.stdout

t0 = time.time()
os.makedirs(BASE, exist_ok=True)
if os.path.isdir(OUR_DIR):
    subprocess.run("git pull -q", shell=True, cwd=OUR_DIR)
else:
    sh(f"git clone -q --depth 1 https://github.com/mcui1997/arc-agi3-stronger-ai.git {OUR_DIR}")
sh(f"{sys.executable} -m pip install -q uv matplotlib")
if AGENTS and not os.path.isdir(ARC_DIR):      # the game runner is only needed to play live
    sh(f"git init -q {ARC_DIR}")
    sh("git remote add origin https://github.com/arcprize/ARC-AGI-3-Agents.git", cwd=ARC_DIR)
    sh(f"git fetch -q --depth 1 origin {ARC_REF} && git checkout -q FETCH_HEAD", cwd=ARC_DIR)

# ARC's toolkit goes in its own environment, installed once with uv
if AGENTS and not os.path.exists(f"{ENV_DIR}/.installed"):
    sh(f"{sys.executable} -m uv venv -q {ENV_DIR} --python 3.12")
    sh(f"{sys.executable} -m uv pip install -q --python {PY} .", cwd=ARC_DIR)
    open(f"{ENV_DIR}/.installed", "w").close()

if AGENTS:
    for src, dst in [("arc_hypothesis_agent.py", "templates/arc_hypothesis_agent.py"),
                     ("llm_agent.py", "templates/llm_baseline_agent.py"),
                     ("slim_init.py", "__init__.py")]:
        shutil.copy(f"{OUR_DIR}/agents/{src}", f"{ARC_DIR}/agents/{dst}")

TEST_PY = PY if AGENTS else sys.executable
print(sh(f"{TEST_PY} {OUR_DIR}/agents/test_llm_agent.py").splitlines()[-1])
print(sh(f"{TEST_PY} {OUR_DIR}/scoring/test_five_axis.py").splitlines()[-1])
print(sh(f"{TEST_PY} {OUR_DIR}/scoring/test_efficiency.py").splitlines()[-1])
print(f"ready in {time.time() - t0:.0f}s")
""")

md("## Keys")
code(r"""
def secret(name):
    try:
        from google.colab import userdata
        return userdata.get(name)
    except Exception:
        return os.environ.get(name)

ARC_KEY, CLAUDE_KEY = secret("ARC_API_KEY"), secret("ANTHROPIC_API_KEY")
if AGENTS:
    assert ARC_KEY, "Add ARC_API_KEY in Colab Secrets"
if {"haiku", "sonnet"} & set(AGENTS):
    assert CLAUDE_KEY, "Add ANTHROPIC_API_KEY in Colab Secrets"
    sys.path.insert(0, f"{OUR_DIR}/agents")
    from llm_agent import PROVIDERS, LLMClient
    p = PROVIDERS["anthropic"]
    for model in [m for a, m in (("haiku", "claude-haiku-5-5"), ("sonnet", "claude-sonnet-5-5")) if a in AGENTS]:
        c = LLMClient(CLAUDE_KEY, p["base_url"], [model], min_interval=0, reasoning=None,
                      json_mode=False, max_tokens=p["max_tokens"])
        text, used = c.complete('Reply with the JSON object {"ok": true}.', "ping")
        print(f"{model}: {'ok' if text else 'FAILED: ' + str(c.last_error)}")
print("keys loaded")
""")

md(r"""
## Play (only if `AGENTS` is set)

Each run plays one game for up to `MAX_ACTIONS` moves. A Sonnet run takes 5 to 10 minutes and about
$1.50 of API credit; a Haiku run about 5 cents.
""")
code(r"""
AGENT_DEFS = {
    "random":     ("randombaseline",  {}),
    "haiku":      ("llmbaseline",     {"LLM_PROVIDER": "anthropic", "LLM_MODELS": "claude-haiku-5-5"}),
    "sonnet":     ("llmbaseline",     {"LLM_PROVIDER": "anthropic", "LLM_MODELS": "claude-sonnet-5-5"}),
    "hypothesis": ("hypothesisagent", {}),
}
LIVE = f"{BASE}/live_runs"
shutil.rmtree(LIVE, ignore_errors=True)
env_base = {**os.environ, "ARC_API_KEY": ARC_KEY or "", "ANTHROPIC_API_KEY": CLAUDE_KEY or "",
            "ARC_BASE_URL": "https://arcprize.org", "ARC_MAX_ACTIONS": str(MAX_ACTIONS),
            "MPLBACKEND": "Agg"}   # Colab's inline chart backend doesn't exist in the game's environment

if AGENTS:   # make sure the game runner starts before spending any time or credit
    check = subprocess.run([PY, "-c", "from agents import AVAILABLE_AGENTS as A; print(sorted(A))"],
                           cwd=ARC_DIR, env=env_base, capture_output=True, text=True)
    assert "llmbaseline" in check.stdout, "game runner failed to start:\n" + (check.stdout + check.stderr)[-1500:]

for game in GAMES:
    for seed in range(1, RUNS + 1):
        for name in AGENTS:
            agent, extra = AGENT_DEFS[name]
            out = f"{LIVE}/{game}/run{seed}"
            os.makedirs(out, exist_ok=True)
            env = {**env_base, **extra, "AGENT_SEED": str(seed), "GAME_LABEL": game,
                   "ARC_METRICS_PATH": f"{out}/metrics_{name}.json"}
            t = time.time()
            proc = subprocess.run([PY, "main.py", f"--agent={agent}", f"--game={game}"], cwd=ARC_DIR,
                                  env=env, capture_output=True, text=True)
            done = os.path.exists(f"{out}/metrics_{name}.json")
            levels = re.findall(r"levels completed (\d+)", proc.stdout + proc.stderr)
            print(f"{game} run {seed} {name:<10} {'done' if done else 'FAILED'}"
                  f"  levels={levels[-1] if levels else '?'}  {time.time() - t:.0f}s")
            if not done:
                print((proc.stdout + proc.stderr)[-1500:])
""")

md("## Results")
code(r"""
from IPython.display import Image, Markdown, display

# combine the final results with any runs played live here
COMBINED, OUT = f"{BASE}/combined_runs", f"{BASE}/results"
shutil.rmtree(COMBINED, ignore_errors=True)
shutil.rmtree(OUT, ignore_errors=True)
if os.path.isdir(LIVE):
    shutil.copytree(LIVE, f"{COMBINED}/live")
if INCLUDE_FINAL_RESULTS:
    final_raw = f"{OUR_DIR}/results/final/raw"
    # agents played live replace their final-results runs, so nothing is counted twice
    skip = {"random": "main/*/run*/metrics_random.json", "haiku": "main/*/run*/metrics_llm.json",
            "hypothesis": "main/*/run*/metrics_hypothesis.json", "sonnet": "sonnet/*/run*/metrics_llm.json"}
    skipped = {f for a in AGENTS if a in skip for f in glob.glob(f"{final_raw}/{skip[a]}")}
    for f in glob.glob(f"{final_raw}/**/metrics_*.json", recursive=True):
        if f not in skipped:
            dst = f"{COMBINED}/final/{os.path.relpath(f, final_raw)}"
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(f, dst)

sh(f"{sys.executable} {OUR_DIR}/scoring/aggregate.py {COMBINED} {OUT} provider=anthropic "
   f"max_actions={MAX_ACTIONS} arc_commit={ARC_REF[:7]}")
summary = open(f"{OUT}/summary.md").read()
display(Markdown(summary[summary.index("## Headline"):summary.index("## Figures")]))
for fig in ("fig_games.png", "fig_five_axis.png", "fig_move_effect.png", "fig_controls.png"):
    if os.path.exists(f"{OUT}/figures/{fig}"):
        display(Image(f"{OUT}/figures/{fig}", width=760))
""")

md("What each LLM concluded about the games (its final hypotheses, plus examples):")
code(r"""
display(Markdown(open(f"{OUT}/llm_hypotheses.md").read()))
""")

md("## Download")
code(r"""
if os.path.isdir(LIVE):   # keep this notebook's raw move logs with the results
    shutil.copytree(LIVE, f"{OUT}/raw_live", dirs_exist_ok=True)
archive = shutil.make_archive(f"{BASE}/final_results", "zip", BASE, "results")
try:
    from google.colab import files
    files.download(archive)
except Exception:
    print("saved", archive)
""")

nb = {"cells": cells,
      "metadata": {"colab": {"provenance": []},
                   "kernelspec": {"display_name": "Python 3", "name": "python3"},
                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 0}
json.dump(nb, open(sys.argv[1], "w"), indent=1)
print("wrote", sys.argv[1], len(cells), "cells")
