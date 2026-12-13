"""Extra analyses requested in review, computed from the saved move logs (no new runs).

1. Null predictor: how often "the grid will change" is right on the same moves
   the language model made predictions for, versus the model's own accuracy.
2. Information efficiency from confidences: entropy (bits) of the model's
   confidence-weighted hypothesis set, and its net reduction per action.
3. Adaptation variant: count only game overs that happen before the run's
   last level progress, and the verdicts that result.
4. For runs that completed a level and then hit a game over: actions left.

Usage: python scoring/review_checks.py results/final
"""
import csv
import glob
import json
import os
import sys
from collections import defaultdict
from math import log2
from statistics import mean

MODEL = {"claude-haiku-5-5": "Claude Haiku 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5"}
AGENT = {"random": "Random", "hypothesis": "Rule-based"}


def load_runs(root):
    runs = []
    for path in sorted(glob.glob(os.path.join(root, "raw", "*", "*", "run*", "metrics_*.json"))):
        d = json.load(open(path))
        log = d["log"]
        kind = os.path.basename(path)[len("metrics_"):-len(".json")]
        if kind == "llm":
            model = next((e.get("model") for e in log if e.get("model")), None)
            name = MODEL.get(model, model)
        else:
            name = AGENT.get(kind, kind)
        runs.append({"agent": name, "game": d["game_label"], "seed": str(d["seed"]), "log": log})
    return runs


def entropy_bits(hyps):
    cs = [max(float(h.get("C") or 0), 0.0) for h in hyps]
    tot = sum(cs)
    if len(cs) <= 1 or tot <= 0:
        return 0.0
    return -sum((c / tot) * log2(c / tot) for c in cs if c > 0)


def adaptation(log, only_before_last_progress):
    n = len(log)
    levels = [e.get("levels_completed", 0) for e in log]
    final = max(levels) if levels else 0
    last_progress = max((i for i in range(1, n) if levels[i] > levels[i - 1]), default=-1)
    rec = setbacks = 0
    for i, e in enumerate(log):
        if e.get("state") != "GAME_OVER":
            continue
        if only_before_last_progress and i > last_progress:
            continue
        setbacks += 1
        if any(levels[j] > levels[i] for j in range(i + 1, n)):
            rec += 1
    if setbacks == 0:
        return 1.0 if final > 0 else 0.0
    return rec / setbacks


def verdict(G, others, tau=0.5):
    if G < tau:
        return "Weak"
    return "Stronger" if sum(x >= tau for x in others if x is not None) >= 2 else "Weak"


def main(root):
    runs = load_runs(root)
    per_run = {(r["agent"], r["game"], r["seed"]): r for r in csv.DictReader(open(os.path.join(root, "per_run.csv")))}
    out = []

    # 1. null predictor
    out.append("## 1. Prediction accuracy vs. a null predictor\n")
    out.append("Null predictor: always predict that the grid will change, on the same moves.\n")
    out.append("| Model | Game | Checked | Model accuracy | Null accuracy |")
    out.append("|---|---|---|---|---|")
    tot = defaultdict(lambda: [0, 0, 0])
    for r in runs:
        if r["agent"] not in MODEL.values():
            continue
        for e in r["log"]:
            checks = e.get("hyp_checks") or {}
            if not checks:
                continue
            k = (r["agent"], r["game"])
            tot[k][0] += len(checks)
            tot[k][1] += sum(bool(v) for v in checks.values())
            tot[k][2] += len(checks) * (1 if e.get("changed") else 0)
    for model in MODEL.values():
        allc = [0, 0, 0]
        for game in sorted({g for (m, g) in tot if m == model}):
            c, ok, nul = tot[(model, game)]
            allc = [a + b for a, b in zip(allc, (c, ok, nul))]
            out.append(f"| {model} | {game} | {c} | {ok / c:.2f} | {nul / c:.2f} |")
        out.append(f"| {model} | all | {allc[0]} | {allc[1] / allc[0]:.2f} | {allc[2] / allc[0]:.2f} |")

    # 2. confidence entropy
    out.append("\n## 2. Information efficiency from the model's confidences\n")
    out.append("Entropy in bits of the normalized confidences of the hypotheses held at each move.")
    out.append("Net reduction per action = (entropy at first move - entropy at last move) / actions.\n")
    out.append("| Model | Runs | Mean entropy, first move | Mean entropy, last move | Net reduction per action |")
    out.append("|---|---|---|---|---|")
    ent = defaultdict(list)
    for r in runs:
        if r["agent"] not in MODEL.values():
            continue
        hs = [entropy_bits(e["hyps"]) for e in r["log"] if e.get("hyps")]
        if hs:
            ent[r["agent"]].append((hs[0], hs[-1], (hs[0] - hs[-1]) / len(r["log"])))
    for model, v in ent.items():
        out.append(f"| {model} | {len(v)} | {mean(x[0] for x in v):.2f} | {mean(x[1] for x in v):.2f} | "
                   f"{mean(x[2] for x in v):.4f} |")

    # 3. adaptation variant
    out.append("\n## 3. Adaptation variant: only game overs before the last level progress\n")
    out.append("| Agent | Game | Seed | A_d (paper) | A_d (variant) | Verdict (paper) | Verdict (variant) |")
    out.append("|---|---|---|---|---|---|---|")
    changed = defaultdict(lambda: [0, 0])
    f = lambda x: None if x in ("", "None", None) else float(x)
    for r in runs:
        row = per_run[(r["agent"], r["game"], r["seed"])]
        G, Au, T, R = f(row["G"]), f(row["A_u"]), f(row["T"]), f(row["R"])
        a0, a1 = adaptation(r["log"], False), adaptation(r["log"], True)
        assert abs(a0 - f(row["A_d"])) < 1e-9, (r["agent"], r["game"], r["seed"])
        v0, v1 = verdict(G, [a0, Au, T, R]), verdict(G, [a1, Au, T, R])
        assert v0 == row["classification"], (r["agent"], r["game"], r["seed"])
        changed[r["agent"]][0] += v0 == "Stronger"
        changed[r["agent"]][1] += v1 == "Stronger"
        if a0 != a1 or v0 != v1:
            out.append(f"| {r['agent']} | {r['game']} | {r['seed']} | {a0:.2f} | {a1:.2f} | {v0} | {v1} |")
    out.append("\nStronger verdicts per agent (paper rule -> variant): " +
               ", ".join(f"{a} {p} -> {q}" for a, (p, q) in changed.items()))

    # 4. actions left after a post-success game over
    out.append("\n## 4. Runs that completed a level and later hit a game over\n")
    out.append("| Agent | Game | Seed | Level done at action | First later game over at action | Actions left after it |")
    out.append("|---|---|---|---|---|---|")
    for r in runs:
        log = r["log"]
        lv = [e.get("levels_completed", 0) for e in log]
        if max(lv) == 0:
            continue
        done = next(i for i in range(len(log)) if lv[i] > 0)
        go = next((i for i in range(done + 1, len(log)) if log[i].get("state") == "GAME_OVER"), None)
        if go is not None:
            out.append(f"| {r['agent']} | {r['game']} | {r['seed']} | {done + 1} | {go + 1} | {len(log) - go - 1} |")

    text = "\n".join(out) + "\n"
    open(os.path.join(root, "review_checks.md"), "w").write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/final")
