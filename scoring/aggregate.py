"""Combine many runs into paper- and presentation-ready results.

Usage:
    python scoring/aggregate.py RAW_DIR OUT_DIR [key=value ...]

RAW_DIR holds the metrics JSON files written by the agents (any folder depth;
one file per agent per run). Extra key=value pairs (provider, ARC commit, ...)
are recorded in the summary.

Writes to OUT_DIR:
    summary.md               all tables, written to be pasted or read directly
    table_efficiency.tex     IEEE-ready efficiency-against-humans table
    table_hypotheses.tex     IEEE-ready hypothesis / information / cost table
    per_run.csv              one row per agent per run (the raw scores)
    table_agents.tex         IEEE-ready booktabs table (mean and SD per axis)
    table_controls.tex       IEEE-ready scoring sanity-check table
    llm_hypotheses.md        example LLM hypotheses H = (W, G, P, C) per game
    figures/fig_five_axis.png        mean score per axis per agent, with SD
    figures/fig_controls.png         sanity check: scoring of synthetic behaviors
    figures/fig_move_effect.png      share of moves that changed the grid, per game
    figures/fig_games.png            starting grid of every game (ARC's own colors)
    figures/games/<game>_start.png, <game>_end.png   single grids for slides
"""
import csv
import json
import os
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from controls import control_logs
from five_axis_scoring import THRESHOLD, score_five_axes

AXES = ["G", "A_d", "A_u", "T", "R"]
AXIS_NAMES = {"G": "Generalization", "A_d": "Adaptation", "A_u": "Autonomy",
              "T": "Transfer", "R": "Robustness"}
LABELS = {"randombaseline": "Random", "llm": "LLM", "hypothesisagent": "Rule-based"}
# LLM runs are labeled by model, so different LLMs get their own rows
MODEL_NAMES = {"claude-haiku-5-5": "Claude Haiku 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5"}
ORDER = ["Random", "Rule-based", "Claude Haiku 5.5", "Claude Sonnet 5.5"]
# fixed categorical order, validated for color-vision deficiency and normal-vision separation
COLORS = {"Random": "#257de0", "Claude Haiku 5.5": "#f47230",
          "Claude Sonnet 5.5": "#6a4ce2", "Rule-based": "#00b894"}
EXTRA_COLORS = ["#f2a600", "#ee7fac", "#008a17", "#ec4647"]
CONTROL_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]
LLM_VALID_SHARE = 0.8   # an LLM run counts only if at least 80% of moves came from the LLM

# List prices in USD per million tokens (input, output), from the provider's
# pricing page in December 2026. Used only to report cost; update if prices change.
PRICES_PER_MTOK = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}

# ARC-AGI-3's own 16-color palette (from the arc_agi package's rendering.py)
ARC_PALETTE = ["#FFFFFF", "#CCCCCC", "#999999", "#666666", "#333333", "#000000",
               "#E53AA3", "#FF7BCC", "#F93C31", "#1E93FF", "#88D8F1", "#FFDC00",
               "#FF851B", "#921231", "#4FCC30", "#A356D6"]


# ------------------------------------------------------------------ human baselines

def load_baselines():
    """Human actions per level per game (scoring/human_baselines.json)."""
    try:
        return json.load(open(os.path.join(os.path.dirname(__file__), "human_baselines.json")))["games"]
    except (OSError, json.JSONDecodeError, KeyError):
        return {}


def efficiency(log, baseline):
    """Efficiency of one run against the human baseline for its game.

    level_actions:  actions spent on each completed level (RESETs included, as ARC counts them)
    action_eff:     mean over completed levels of A_human / A_agent (0 if no level completed)
    arc_score:      ARC-AGI-3 environment score (technical report): per completed level
                    S = min(1.15, (h/a)^2); levels weighted by their index l; capped at the
                    weighted share of levels completed
    budget_x:       actions taken / human actions for level 1
    """
    if not baseline:
        return None
    first = {}
    for i, e in enumerate(log):
        for lvl in range(1, (e.get("levels_completed") or 0) + 1):
            first.setdefault(lvl, i)
    done = [lvl for lvl in sorted(first) if lvl <= len(baseline)]
    level_actions, prev = [], 0
    for lvl in done:
        level_actions.append(first[lvl] - prev)
        prev = first[lvl]
    effs, scores = [], {}
    for lvl, a in zip(done, level_actions):
        if a > 0:
            h = baseline[lvl - 1]
            effs.append(h / a)
            scores[lvl] = min(1.15, (h / a) ** 2)
    wsum = sum(range(1, len(baseline) + 1))
    arc = min(sum(l * scores.get(l, 0.0) for l in range(1, len(baseline) + 1)) / wsum,
              sum(done) / wsum)
    return {"human_l1": baseline[0], "level_actions": level_actions,
            "actions_to_l1": level_actions[0] if level_actions else None,
            "action_eff": st.mean(effs) if effs else 0.0, "arc_score": arc,
            "budget_x": len(log) / baseline[0]}


# ------------------------------------------------------------------ hypotheses, information, time

def hypothesis_metrics(log):
    """Hypothesis bookkeeping for one LLM run (None if the run has no hypothesis sets).

    generated     distinct hypothesis ids proposed
    checked       predictions checked against what the move actually did
    confirmed     of those, predictions that held
    refuted       predictions that failed
    eliminated    refutations after which the hypothesis was dropped next turn
    kept          refutations after which the hypothesis was still held next turn
                  ("incorrect hypotheses pursued")
    """
    steps = [e for e in log if e.get("hyps") is not None]
    if not steps:
        return None
    ids = set()
    checked = confirmed = refuted = eliminated = kept = 0
    for k, e in enumerate(steps):
        ids.update(h.get("id") for h in e.get("hyps") or [])
        nxt = steps[k + 1] if k + 1 < len(steps) else None
        nxt_ids = {h.get("id") for h in (nxt.get("hyps") or [])} if nxt else None
        for hid, v in (e.get("hyp_checks") or {}).items():
            if v is None:
                continue
            checked += 1
            if v:
                confirmed += 1
            else:
                refuted += 1
                if nxt_ids is not None:
                    if hid in nxt_ids:
                        kept += 1
                    else:
                        eliminated += 1
    preds = [h.get("predict") or {} for e in steps for h in e.get("hyps") or []]
    located = [p for p in preds if p.get("changes") and p.get("where")]
    specific = [p for p in located
                if (p["where"][2] - p["where"][0] + 1) * (p["where"][3] - p["where"][1] + 1) <= 1024]
    return {"specific_share": len(specific) / len(preds) if preds else None,
            "generated": len(ids), "checked": checked, "confirmed": confirmed,
            "refuted": refuted, "eliminated": eliminated, "kept": kept,
            "pred_accuracy": confirmed / checked if checked else None,
            "hyp_efficiency": eliminated / len(log) if log else 0.0}


def info_time_metrics(log, tokens_in=0, tokens_out=0):
    """New distinct grid states per action, seconds per move, tokens per move."""
    sigs = [e.get("sig") for e in log if e.get("sig")]
    ts = [e.get("t") for e in log if isinstance(e.get("t"), (int, float))]
    first_level = next((e.get("t") for e in log if (e.get("levels_completed") or 0) >= 1), None)
    return {"new_states_per_action": len(set(sigs)) / len(log) if sigs and log else None,
            "sec_per_move": (ts[-1] - ts[0]) / (len(ts) - 1) if len(ts) > 1 else None,
            "sec_to_l1": (first_level - ts[0]) if first_level is not None and ts else None,
            "tokens_per_move": (tokens_in + tokens_out) / len(log) if log and (tokens_in or tokens_out) else None}


# ------------------------------------------------------------------ loading

def action_types_by_game(raw_dir):
    """Distinct non-RESET action types seen per game, across every agent and run.
    The random agent samples uniformly from what the game offers, so over 80 moves
    this recovers the game's action set."""
    seen = defaultdict(set)
    for root, _, files in os.walk(raw_dir):
        for f in files:
            if f.startswith("metrics") and f.endswith(".json"):
                try:
                    data = json.load(open(os.path.join(root, f)))
                except (OSError, json.JSONDecodeError):
                    continue
                game = (data.get("game_id") or data.get("game_label") or "?").split("-")[0]
                seen[game] |= {e.get("action") for e in data.get("log", []) if e.get("action") != "RESET"}
    return seen


def load_runs(raw_dir):
    runs = []
    types = action_types_by_game(raw_dir)
    baselines = load_baselines()
    for root, _, files in os.walk(raw_dir):
        for f in sorted(files):
            if not (f.startswith("metrics") and f.endswith(".json")):
                continue
            path = os.path.join(root, f)
            try:
                data = json.load(open(path))
            except (OSError, json.JSONDecodeError):
                print(f"[skip] unreadable {path}")
                continue
            log = data.get("log", [])
            agent = LABELS.get(data.get("agent", ""), data.get("agent", "?"))
            is_llm = data.get("agent") == "llm"
            if is_llm:
                first_model = str((data.get("llm") or {}).get("model_list", "")).split(",")[0].strip()
                agent = MODEL_NAMES.get(first_model, f"LLM ({first_model or '?'})")
            game_id = data.get("game_id") or data.get("game_label") or "?"
            score = score_five_axes(log, n_action_types=len(types[game_id.split("-")[0]]) or None)
            win_levels = max([e.get("win_levels", 0) or 0 for e in log] or [0])
            llm = data.get("llm") or {}
            b = baselines.get(game_id.split("-")[0], {})
            eff = efficiency(log, b.get("baseline_actions")) if b.get("game_id") == game_id else None
            moves = llm.get("llm_moves", 0) + llm.get("fallback_moves", 0)
            share = llm.get("llm_moves", 0) / moves if moves else None
            runs.append({
                "agent": agent, "is_llm": is_llm, "game": game_id.split("-")[0], "game_id": game_id,
                "seed": data.get("seed", ""), "actions": len(log),
                "levels": score["details"].get("final_levels", 0) if log else 0,
                "win_levels": win_levels,
                "deaths": score["details"].get("deaths", 0) if log else 0,
                "classification": score["classification"], "passed": score["passed"],
                **{a: score[a] for a in AXES},
                "llm_share": share,
                "llm_models": llm.get("models_used", {}),
                "llm_invalid_replies": llm.get("invalid_replies", 0),
                "llm_calls": llm.get("calls", 0),
                "tokens_in": llm.get("tokens_in", 0), "tokens_out": llm.get("tokens_out", 0),
                "first_grid": data.get("first_grid"), "last_grid": data.get("last_grid"),
                "hyp": hypothesis_metrics(log) if is_llm else None,
                **info_time_metrics(log, llm.get("tokens_in", 0), llm.get("tokens_out", 0)),
                "human_l1": eff["human_l1"] if eff else None,
                "actions_to_l1": eff["actions_to_l1"] if eff else None,
                "action_eff": eff["action_eff"] if eff else None,
                "arc_score": eff["arc_score"] if eff else None,
                "budget_x": eff["budget_x"] if eff else None,
                "valid": not is_llm or (share is not None and share >= LLM_VALID_SHARE),
                "log": log, "path": path,
            })
    return runs


# ------------------------------------------------------------------ helpers

def mean_sd(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return None, None
    return st.mean(vals), (st.stdev(vals) if len(vals) > 1 else 0.0)


def fmt(m, s, digits=2):
    if m is None:
        return "n/a"
    return f"{m:.{digits}f} ± {s:.{digits}f}"


def agents_present(runs):
    seen = {r["agent"] for r in runs}
    return [a for a in ORDER if a in seen] + sorted(seen - set(ORDER))


# ------------------------------------------------------------------ tables

def agent_table(runs):
    rows = []
    for agent in agents_present(runs):
        rs = [r for r in runs if r["agent"] == agent and r["valid"]]
        excluded = sum(1 for r in runs if r["agent"] == agent and not r["valid"])
        if not rs:
            rows.append({"agent": agent, "n": 0, "excluded": excluded})
            continue
        row = {"agent": agent, "n": len(rs), "excluded": excluded}
        for a in AXES:
            row[a] = mean_sd([r[a] for r in rs])
        row["levels"] = mean_sd([r["levels"] for r in rs])
        row["runs_with_level"] = sum(1 for r in rs if r["levels"] > 0)
        row["verdicts"] = Counter(r["classification"] for r in rs)
        rows.append(row)
    return rows


def write_csv(runs, path):
    cols = ["agent", "game", "game_id", "seed", "actions", "levels", "win_levels", "deaths",
            *AXES, "passed", "classification", "llm_share", "llm_invalid_replies",
            "llm_calls", "tokens_in", "tokens_out",
            "human_l1", "actions_to_l1", "action_eff", "arc_score",
            "hyp_generated", "hyp_checked", "hyp_refuted", "hyp_eliminated", "hyp_kept",
            "pred_accuracy", "hyp_efficiency", "new_states_per_action", "sec_per_move",
            "sec_to_l1", "tokens_per_move", "valid"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in sorted(runs, key=lambda r: (r["game"], ORDER.index(r["agent"]) if r["agent"] in ORDER else 9, str(r["seed"]))):
            h = r.get("hyp") or {}
            w.writerow({**r, "llm_share": "" if r["llm_share"] is None else round(r["llm_share"], 3),
                        **{f"hyp_{k}": h.get(k) for k in ("generated", "checked", "refuted", "eliminated", "kept")},
                        "pred_accuracy": h.get("pred_accuracy"), "hyp_efficiency": h.get("hyp_efficiency")})


def latex_agent_table(rows, note=""):
    lines = [r"\begin{table}[t]", r"\centering",
             r"\caption{Five-axis scores on ARC-AGI-3 (mean $\pm$ SD over runs)." + note + "}",
             r"\label{tab:results}", r"\setlength{\tabcolsep}{3pt}",
             r"\begin{tabular}{lcccccc}", r"\toprule",
             r"Agent & $G$ & $A_d$ & $A_u$ & $T$ & $R$ & Verdict \\", r"\midrule"]
    for row in rows:
        if not row["n"]:
            continue
        cells = ["n/a" if row[a][0] is None else f"{row[a][0]:.2f}$\\pm${row[a][1]:.2f}" for a in AXES]
        verdict = ", ".join(f"{k} {v}/{row['n']}" for k, v in row["verdicts"].most_common())
        lines.append(f"{row['agent']} & " + " & ".join(cells) + f" & {verdict} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


def latex_efficiency_table(eff_rows):
    lines = [r"\begin{table}[t]", r"\centering",
             r"\caption{Efficiency against human players (mean over runs). Action efficiency is "
             r"$A_{human}/A_{agent}$ over completed levels (0 if none); ARC score is the "
             r"ARC-AGI-3 environment score.}",
             r"\label{tab:efficiency}", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{lcccc}", r"\toprule",
             r"Agent & Runs & Levels & Action eff. & ARC score \\", r"\midrule"]
    for r in eff_rows:
        lines.append(f"{r['agent']} & {r['n']} & {r['levels']} & {r['eff']:.3f} & {r['arc']:.4f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


def latex_hypotheses_table(rows):
    lines = [r"\begin{table}[t]", r"\centering",
             r"\caption{Hypotheses, information and cost per run (means). Eliminated: refuted "
             r"and dropped next move; kept: refuted but still held. New states: distinct grid "
             r"states reached per action.}",
             r"\label{tab:hypotheses}", r"\setlength{\tabcolsep}{2.5pt}",
             r"\begin{tabular}{lcccccc}", r"\toprule",
             r"Agent & Gen. & Acc. & Elim. & Kept & New st. & Tok./move \\", r"\midrule"]
    for r in rows:
        lines.append(f"{r['agent']} & {r['gen']} & {r['acc']} & {r['eli']} & {r['kept']} & "
                     f"{r['nov']} & {r['tok']} \\\\".replace(",", "{,}"))
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


def latex_controls_table(ctrl):
    lines = [r"\begin{table}[t]", r"\centering",
             r"\caption{Scoring sanity check on synthetic play logs.}",
             r"\label{tab:controls}", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{lcccccc}", r"\toprule",
             r"Synthetic behavior & $G$ & $A_d$ & $A_u$ & $T$ & $R$ & Verdict \\", r"\midrule"]
    for name, _, s in ctrl:
        lines.append(f"{name} & " + " & ".join(f"{s[a]:.2f}" for a in AXES)
                     + f" & {s['classification']} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    return "\n".join(lines)


# ------------------------------------------------------------------ figures

def _color(name, k):
    return COLORS.get(name, EXTRA_COLORS[k % len(EXTRA_COLORS)])


def _style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#9c9c9c")
    ax.tick_params(colors="#444444", labelsize=9)
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)


def _titles(ax, title, subtitle):
    ax.set_title(title, fontsize=11, loc="left", color="#222222", pad=24)
    ax.text(0, 1.035, subtitle, transform=ax.transAxes, fontsize=8, color="#666666")


def _legend(ax, ncol):
    ax.legend(frameon=False, fontsize=8, ncol=min(ncol, 3), loc="upper center",
              bbox_to_anchor=(0.5, -0.12))


def grouped_bars(ax, groups, series, values, errors, colors, ylim=(0, 1.1), value_fs=None, show_values=True):
    """values[s][g]; bars with a 2px-style gap; value labels above each bar."""
    import numpy as np
    n = len(series)
    width = 0.8 / n
    x = np.arange(len(groups))
    for i, name in enumerate(series):
        pos = x - 0.4 + width * (i + 0.5)
        vals = values[name]
        errs = errors.get(name) if errors else None
        ax.bar(pos, vals, width * 0.9, color=colors[i], label=name, zorder=2,
               edgecolor="white", linewidth=1)
        # scores live in [0, 1], so the SD whiskers are clipped to that range
        lo = [min(e, v) for v, e in zip(vals, errs)] if errs else [0] * len(vals)
        hi = [min(e, 1 - v) for v, e in zip(vals, errs)] if errs else [0] * len(vals)
        if errs is not None and any(e > 0 for e in errs):
            ax.errorbar(pos, vals, yerr=[lo, hi], fmt="none", ecolor="#444444",
                        elinewidth=1, capsize=2, zorder=3)
        for p, v, h in zip(pos, vals, hi):
            if v == 0 or not show_values:
                continue                      # zero bars stay unlabeled (noted in the subtitle)
            ax.text(p, v + h + 0.02, f"{v:.2f}", ha="center", va="bottom",
                    fontsize=value_fs or (7 if n <= 3 else 6), color="#444444")
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    ax.set_ylim(*ylim)
    ax.axhline(THRESHOLD, ls="--", color="#9c9c9c", lw=1, zorder=1,
               label=f"pass threshold ({THRESHOLD})")


def fig_five_axis(rows, path, subtitle):
    import matplotlib.pyplot as plt
    rows = [r for r in rows if r["n"]]
    names = [r["agent"] for r in rows]
    series = [f"{r['agent']} (n={r['n']})" for r in rows]
    groups = [AXIS_NAMES[a] for a in AXES]
    values = {f"{r['agent']} (n={r['n']})": [r[a][0] or 0.0 for a in AXES] for r in rows}
    errors = {f"{r['agent']} (n={r['n']})": [r[a][1] or 0.0 for a in AXES] for r in rows}
    fig, ax = plt.subplots(figsize=(7.2 if len(series) <= 3 else 8.6, 3.6), dpi=200)
    grouped_bars(ax, groups, series, values, errors, [_color(s, k) for k, s in enumerate(names)])
    _style(ax)
    ax.set_ylabel("score (mean ± SD)", fontsize=9, color="#444444")
    _titles(ax, "Five-axis scores on ARC-AGI-3", subtitle)
    _legend(ax, len(series) + 1)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def fig_controls(ctrl, path):
    import matplotlib.pyplot as plt
    series = [name for name, _, _ in ctrl]
    groups = [AXIS_NAMES[a] for a in AXES]
    values = {name: [s[a] for a in AXES] for name, _, s in ctrl}
    fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=200)
    grouped_bars(ax, groups, series, values, None, CONTROL_COLORS)
    _style(ax)
    ax.set_ylabel("score", fontsize=9, color="#444444")
    verdicts = " · ".join(f"{name}: {s['classification']}" for name, _, s in ctrl)
    _titles(ax, "Scoring sanity check (synthetic logs, not ARC runs)", "Verdicts: " + verdicts)
    _legend(ax, len(series) + 1)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def fig_move_effect(runs, path):
    """Robustness per game: share of moves that changed the grid."""
    import matplotlib.pyplot as plt
    games = sorted({r["game"] for r in runs})
    series = [a for a in agents_present(runs)]
    values, errors = {}, {}
    for a in series:
        vals, errs = [], []
        for g in games:
            m, s = mean_sd([r["R"] for r in runs if r["agent"] == a and r["game"] == g and r["valid"]])
            vals.append(m or 0.0)
            errs.append(s or 0.0)
        values[a], errors[a] = vals, errs
    # two sizes: full page width (slides) and one paper column; text prints at about 8-9 pt
    for out, size, ncol in ((path, (7.2, 2.4), len(series) + 1),
                            (path.replace(".png", "_col.png"), (3.5, 2.5), 3)):
        fig, ax = plt.subplots(figsize=size, dpi=300)
        grouped_bars(ax, games, series, values, errors,
                     [_color(s, k) for k, s in enumerate(series)], show_values=False)
        _style(ax)
        ax.tick_params(labelsize=8)
        ax.set_ylabel("Share of moves that\nchanged the grid", fontsize=8, color="#444444")
        labels = {"Claude Haiku 5.5": "Haiku 5.5", "Claude Sonnet 5.5": "Sonnet 5.5"}
        h, l = ax.get_legend_handles_labels()
        h, l = h[1:] + h[:1], l[1:] + l[:1]        # agents first, threshold last
        ax.legend(h, [labels.get(x, x) for x in l], frameon=False, fontsize=8, ncol=ncol,
                  loc="upper center", bbox_to_anchor=(0.5, -0.12), handlelength=1.2,
                  columnspacing=0.9)
        fig.tight_layout()
        fig.savefig(out, bbox_inches="tight")
        plt.close(fig)


def run_cost(r):
    """USD cost of one LLM run from its token counts, or None if price unknown."""
    models = list(r["llm_models"])
    if len(models) != 1 or models[0] not in PRICES_PER_MTOK:
        return None
    pin, pout = PRICES_PER_MTOK[models[0]]
    return r["tokens_in"] / 1e6 * pin + r["tokens_out"] / 1e6 * pout


def _draw_grid(ax, grid):
    from matplotlib.colors import ListedColormap
    import numpy as np
    arr = np.array(grid, dtype=int).clip(0, 15)
    ax.imshow(arr, cmap=ListedColormap(ARC_PALETTE), vmin=0, vmax=15, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color("#9c9c9c")


def game_grids(runs):
    """One representative (first, last) grid pair per game, preferring the LLM run with the lowest seed."""
    out = {}
    for r in sorted(runs, key=lambda r: (not r["is_llm"], r["agent"], str(r["seed"]))):
        if r["first_grid"] and r["game"] not in out:
            out[r["game"]] = (r["first_grid"], r["last_grid"] or r["first_grid"], r)
    return out


def fig_games(grids, out_dir):
    import matplotlib.pyplot as plt
    if not grids:
        return
    os.makedirs(os.path.join(out_dir, "games"), exist_ok=True)
    games = sorted(grids)
    for name, size, fs in (("fig_games.png", (1.7 * len(games), 2.0), 11),
                           ("fig_games_col.png", (3.5, 0.95), 8)):
        fig, axes = plt.subplots(1, len(games), figsize=size, dpi=300)
        axes = [axes] if len(games) == 1 else list(axes)
        for ax, g in zip(axes, games):
            _draw_grid(ax, grids[g][0])
            ax.set_title(g, fontsize=fs, color="#222222", pad=2)
        fig.tight_layout(pad=0.2, w_pad=0.3)
        fig.savefig(os.path.join(out_dir, name), bbox_inches="tight")
        plt.close(fig)
    for g in games:
        first, last, r = grids[g]
        for tag, grid in (("start", first), ("end", last)):
            f, ax = plt.subplots(figsize=(3, 3), dpi=200)
            _draw_grid(ax, grid)
            ax.set_title(f"{g} ({tag}{'' if tag == 'start' else ', ' + r['agent']})",
                         fontsize=9, color="#222222")
            f.tight_layout()
            f.savefig(os.path.join(out_dir, "games", f"{g}_{tag}.png"), bbox_inches="tight")
            plt.close(f)


# ------------------------------------------------------------------ LLM examples

def llm_examples(runs, per_game=3):
    out = ["# What the LLMs thought: example hypotheses", "",
           "On each move the LLM holds up to 3 hypotheses, picks one to test, and predicts",
           "where its action will change the grid. The code checks every prediction against",
           "what the move actually did (confirmed / refuted). Shown below: the tested",
           "hypothesis as W (world rules), G (goal), P (prediction), C (confidence), and the",
           "verdict on each active hypothesis. Examples are the first, middle and last move",
           "of one run per game, unedited.", ""]
    by_model = defaultdict(lambda: defaultdict(list))
    for r in runs:
        if r["is_llm"] and r["valid"]:
            by_model[r["agent"]][r["game"]].append(r)
    if not by_model:
        out.append("_No valid LLM runs._")
    models = [m for m in ORDER if m in by_model] + sorted(set(by_model) - set(ORDER))
    for model in models:
        finals = []
        for rs in by_model[model].values():
            for r in rs:
                hs = [e["hypothesis"] for e in r["log"] if e.get("hypothesis")]
                if hs:
                    finals.append(hs[-1])
        out += [f"# {model}", ""]
        if finals:
            unknown = sum(1 for h in finals if str(h.get("G", "")).strip().lower().startswith("unknown"))
            confs = [h.get("C") for h in finals if isinstance(h.get("C"), (int, float))]
            out.append(f"- Final hypothesis states the goal as unknown in {unknown} of {len(finals)} runs.")
            if confs:
                out.append(f"- Final confidence ranges from {min(confs)} to {max(confs)} "
                           f"(mean {st.mean(confs):.2f}).")
            out.append("")
        for game in sorted(by_model[model]):
            r = sorted(by_model[model][game], key=lambda r: str(r["seed"]))[0]
            moves = [(i, e) for i, e in enumerate(r["log"], 1) if e.get("hypothesis")]
            if not moves:
                continue
            picks = sorted({0, len(moves) // 2, len(moves) - 1})[:per_game]
            out += [f"## {model}: {game} (seed {r['seed']}, levels completed {r['levels']})", ""]
            for k in picks:
                i, e = moves[k]
                h = e["hypothesis"]
                active = e.get("hyps") or []
                checks = e.get("hyp_checks") or {}
                verdict = lambda v: "confirmed" if v else ("refuted" if v is False else "not checked")
                out += [f"**Move {i}: {e['action']}**"
                        + (f" (tested {e.get('test')}; active: "
                           + ", ".join(f"{a['id']} {verdict(checks.get(a['id']))}" for a in active) + ")"
                           if active else ""),
                        f"- W (rules): {h.get('W', '')}",
                        f"- G (goal): {h.get('G', '')}",
                        f"- P (prediction): {h.get('P', '')}",
                        f"- C (confidence): {h.get('C', '')}", ""]
    return "\n".join(out)


# ------------------------------------------------------------------ main

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    raw_dir, out_dir = sys.argv[1], sys.argv[2]
    meta = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    os.makedirs(os.path.join(out_dir, "figures"), exist_ok=True)

    runs = load_runs(raw_dir)
    rows = agent_table(runs) if runs else []
    ctrl = []
    for name, desc, log, tgt in control_logs():
        ctrl.append((name, desc, score_five_axes(log, target_levels=tgt)))

    games = sorted({r["game"] for r in runs})
    seeds = sorted({str(r["seed"]) for r in runs})
    types = action_types_by_game(raw_dir)
    one_action = sorted(g for g in games if len(types.get(g, ())) == 1)
    multi_action = sorted(g for g in games if len(types.get(g, ())) > 1)
    llm_runs = [r for r in runs if r["is_llm"]]
    models = Counter()
    for r in llm_runs:
        models.update(r["llm_models"])
    max_actions = sorted({r["actions"] for r in runs})
    subtitle = (f"{len(games)} games, up to {meta.get('max_actions', '?')} moves per run, n = runs per agent"
                + (f"; Autonomy over {', '.join(multi_action)} only" if one_action else "")
                + "; unlabeled bars are 0")

    # ---- summary.md
    md = ["# Results: Stronger AI test on ARC-AGI-3", "",
          f"_Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}_", "",
          "## Setup", "",
          f"- Games: {', '.join(games) or 'none'}"
          + (f" ({meta['game_selection']})" if meta.get("game_selection") else ""),
          f"- Runs per game per agent: {len(seeds)} (seeds {', '.join(seeds)})",
          f"- Move cap per run: {meta.get('max_actions', '?')}",
          f"- LLM provider: {meta.get('provider', '?')}; models that answered: "
          + (", ".join(f"{m} ({n} calls)" for m, n in models.most_common()) or "none"),
          f"- ARC-AGI-3 agents framework commit: {meta.get('arc_commit', '?')}",
          f"- Workflow run: {meta.get('run_url', 'local')}",
          f"- Pass threshold per axis: {THRESHOLD}. Generalization is a gate: zero levels "
          "completed means Weak regardless of the other axes.",
          "- Action types per game (seen across all agents): "
          + "; ".join(f"{g}: {', '.join(sorted(types.get(g, ())))}" for g in games),
          (f"- Autonomy is not applicable in {', '.join(one_action)} (one action type: "
           "every move is the same kind of action), so it is averaged over "
           f"{', '.join(multi_action) or 'no games'} only and left out of those runs' pass counts."
           if one_action else "- Autonomy applies in every game."), ""]

    md += ["## Headline", ""]
    for row in rows:
        if not row["n"]:
            md.append(f"- **{row['agent']}**: no valid runs ({row['excluded']} excluded).")
            continue
        verdicts = ", ".join(f"{k} in {v} of {row['n']}" for k, v in row["verdicts"].most_common())
        md.append(f"- **{row['agent']}**: {verdicts}; levels completed per run "
                  f"{fmt(*row['levels'])}; runs completing at least one level: "
                  f"{row['runs_with_level']} of {row['n']}.")
    md.append("")

    md += ["## Table 1: five-axis scores (mean ± SD over runs)", "",
           "| Agent | Runs | " + " | ".join(AXIS_NAMES[a] for a in AXES) + " | Levels | Verdicts |",
           "|---|---|" + "---|" * len(AXES) + "---|---|"]
    for row in rows:
        if not row["n"]:
            continue
        v = ", ".join(f"{k} {n}" for k, n in row["verdicts"].most_common())
        md.append(f"| {row['agent']} | {row['n']} | " + " | ".join(fmt(*row[a]) for a in AXES)
                  + f" | {fmt(*row['levels'])} | {v} |")
    excluded = [row for row in rows if row.get("excluded")]
    if excluded:
        md += ["", "Excluded runs: " + "; ".join(
            f"{row['agent']} {row['excluded']} (under {int(LLM_VALID_SHARE * 100)}% of moves from the LLM)"
            for row in excluded)]
    md.append("")

    md += ["## Table 2: by game", "",
           "| Game | Agent | Runs | Levels (mean) | Total levels | Robustness (mean) | Verdicts |",
           "|---|---|---|---|---|---|---|"]
    for g in games:
        for a in agents_present(runs):
            rs = [r for r in runs if r["game"] == g and r["agent"] == a and r["valid"]]
            if not rs:
                continue
            wl = max(r["win_levels"] for r in rs) or "?"
            v = ", ".join(f"{k} {n}" for k, n in Counter(r["classification"] for r in rs).most_common())
            md.append(f"| {g} | {a} | {len(rs)} | {st.mean(r['levels'] for r in rs):.2f} | {wl} | "
                      f"{st.mean(r['R'] for r in rs):.2f} | {v} |")
    md.append("")

    # ---- Table 3: efficiency against human players
    eff_rows = []
    base = load_baselines()
    if any(r["arc_score"] is not None for r in runs):
        md += ["## Table 3: efficiency against human players", "",
               "Human baseline = actions per level of the upper-median best first-run human "
               "playthrough (ARC-AGI-3 Technical Report), from ARC's scorecards "
               "(`scoring/human_baselines.json`). Action efficiency = A_human / A_agent averaged "
               "over completed levels (0 if none). ARC score = the benchmark's own environment "
               "score: per completed level min(1.15, (h/a)^2), levels weighted by index, capped "
               "at the weighted share of levels completed.", "",
               "| Agent | Runs | Levels completed (total) | Actions to finish level 1 | "
               "Action efficiency (mean) | ARC score (mean) |", "|---|---|---|---|---|---|"]
        for a in agents_present(runs):
            rs = [r for r in runs if r["agent"] == a and r["valid"] and r["arc_score"] is not None]
            if not rs:
                continue
            reached = [f"{r['actions_to_l1']} on {r['game']} (human {r['human_l1']})"
                       for r in rs if r["actions_to_l1"] is not None]
            row = {"agent": a, "n": len(rs), "levels": sum(r["levels"] for r in rs),
                   "eff": st.mean(r["action_eff"] for r in rs), "arc": st.mean(r["arc_score"] for r in rs)}
            eff_rows.append(row)
            md.append(f"| {a} | {row['n']} | {row['levels']} | "
                      f"{', '.join(reached) or 'never'} | {row['eff']:.3f} | {row['arc']:.4f} |")
        md += ["", "| Game | Human actions, level 1 | Human actions, all levels | "
               "Move cap as a multiple of level 1 | Levels completed by any agent |",
               "|---|---|---|---|---|"]
        cap = meta.get("max_actions")
        for g in games:
            bl = base.get(g, {}).get("baseline_actions")
            if not bl:
                continue
            got = sum(r["levels"] for r in runs if r["game"] == g and r["valid"])
            mult = f"{int(cap) / bl[0]:.1f}x" if cap and str(cap).isdigit() else "?"
            md.append(f"| {g} | {bl[0]} | {sum(bl)} ({len(bl)} levels) | {mult} | {got} |")
        md.append("")

    # ---- Table 4: hypotheses, information and time
    def avg(vals, fmt_="{:.2f}"):
        vals = [v for v in vals if v is not None]
        return fmt_.format(st.mean(vals)) if vals else "n/a"
    hyp_rows = []
    md += ["## Table 4: hypotheses, information and time (mean per run)", "",
           "LLM agents keep up to 3 competing hypotheses per move, each predicting whether the "
           "move will change the grid and where. The code checks every prediction against what "
           "actually happened and tells the LLM. A refuted hypothesis that is gone the next "
           "move counts as eliminated; one still held counts as kept (an incorrect hypothesis "
           "pursued). Specific predictions = share of predictions naming a changed area of at "
           "most a quarter of the grid. Hypothesis efficiency = eliminated / actions. "
           "Information gained per "
           "action = new distinct grid states reached per action (applies to every agent).", "",
           "| Agent | Runs | Hypotheses generated | Predictions checked | Prediction accuracy | "
           "Specific predictions | Refuted | Eliminated | Kept after refutation | "
           "Hypothesis efficiency | New states per action | Seconds per move | Tokens per move |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in agents_present(runs):
        rs = [r for r in runs if r["agent"] == a and r["valid"]]
        if not rs:
            continue
        hs = [r["hyp"] for r in rs if r.get("hyp")]
        g = lambda k: [h[k] for h in hs]
        row = {"agent": a, "n": len(rs),
               "gen": avg(g("generated"), "{:.1f}") if hs else "n/a",
               "chk": avg(g("checked"), "{:.1f}") if hs else "n/a",
               "acc": avg(g("pred_accuracy")) if hs else "n/a",
               "spec": avg(g("specific_share")) if hs else "n/a",
               "ref": avg(g("refuted"), "{:.1f}") if hs else "n/a",
               "eli": avg(g("eliminated"), "{:.1f}") if hs else "n/a",
               "kept": avg(g("kept"), "{:.1f}") if hs else "n/a",
               "heff": avg(g("hyp_efficiency"), "{:.3f}") if hs else "n/a",
               "nov": avg([r["new_states_per_action"] for r in rs]),
               "sec": avg([r["sec_per_move"] for r in rs], "{:.1f}"),
               "tok": avg([r["tokens_per_move"] for r in rs], "{:,.0f}")}
        hyp_rows.append(row)
        md.append(f"| {a} | {row['n']} | {row['gen']} | {row['chk']} | {row['acc']} | {row['spec']} | {row['ref']} | "
                  f"{row['eli']} | {row['kept']} | {row['heff']} | {row['nov']} | {row['sec']} | {row['tok']} |")
    md += ["", "n/a: the agent does not state hypotheses, or the run predates per-move logging.", ""]

    if llm_runs:
        md += ["## Table 5: LLM run integrity", "",
               "A run counts as an LLM-alone result only if at least "
               f"{int(LLM_VALID_SHARE * 100)}% of its moves were chosen by the LLM "
               "(the rest are fallback moves when the API did not answer).", "",
               "| Model | Game | Seed | Moves from LLM | Invalid replies | Counted |", "|---|---|---|---|---|---|"]
        for r in sorted(llm_runs, key=lambda r: (r["agent"], r["game"], str(r["seed"]))):
            share = "n/a" if r["llm_share"] is None else f"{r['llm_share'] * 100:.0f}%"
            md.append(f"| {r['agent']} | {r['game']} | {r['seed']} | {share} | {r['llm_invalid_replies']} | "
                      f"{'yes' if r['valid'] else 'no'} |")
        md.append("")

    if llm_runs:
        costs = [run_cost(r) for r in llm_runs]
        md += ["## Table 6: LLM usage and cost", "",
               "Token counts as reported by the API. Cost uses list prices "
               f"({', '.join(f'{m}: ${a:.2f} in / ${b:.2f} out per million tokens' for m, (a, b) in PRICES_PER_MTOK.items())}).", "",
               "| Model | Game | Seed | LLM calls | Input tokens | Output tokens | Cost (USD) |", "|---|---|---|---|---|---|---|"]
        for r, c in sorted(zip(llm_runs, costs), key=lambda rc: (rc[0]["agent"], rc[0]["game"], str(rc[0]["seed"]))):
            md.append(f"| {r['agent']} | {r['game']} | {r['seed']} | {r['llm_calls']} | {r['tokens_in']:,} | "
                      f"{r['tokens_out']:,} | {'n/a' if c is None else f'{c:.4f}'} |")
        known = [c for c in costs if c is not None]
        tin, tout = sum(r["tokens_in"] for r in llm_runs), sum(r["tokens_out"] for r in llm_runs)
        md.append(f"| **Total** | | | {sum(r['llm_calls'] for r in llm_runs)} | {tin:,} | {tout:,} | "
                  f"{sum(known):.2f} |" if known else f"| **Total** | | | | {tin:,} | {tout:,} | n/a |")
        md.append("")
        for model in sorted({r["agent"] for r in llm_runs}):
            mc = [c for r, c in zip(llm_runs, costs) if r["agent"] == model and c is not None]
            if mc:
                md.append(f"- {model}: {len(mc)} runs, ${sum(mc):.2f} total, ${st.mean(mc):.3f} per run.")
        md.append("")

    md += ["## Table 7: scoring sanity check (synthetic logs)", "",
           "Hand-built play logs with known behavior, scored by the same code. They show the "
           "scoring separates behaviors: only steady, varied, efficient progress is rated "
           "Stronger. These are synthetic, not ARC runs.", "",
           "| Synthetic behavior | Description | " + " | ".join(AXIS_NAMES[a] for a in AXES) + " | Verdict |",
           "|---|---|" + "---|" * len(AXES) + "---|"]
    for name, desc, s in ctrl:
        md.append(f"| {name} | {desc} | " + " | ".join(f"{s[a]:.2f}" for a in AXES)
                  + f" | {s['classification']} |")
    md += ["", "## Figures", "",
           "- `figures/fig_five_axis.png`: Table 1 as a chart",
           "- `figures/fig_move_effect.png`: Robustness by game",
           "- `figures/fig_controls.png`: Table 7 as a chart",
           "- `figures/fig_games.png`: starting grid of each game; single grids in `figures/games/`", "",
           "## Table 8: how each metric maps to the five dimensions", "",
           "| Metric | What it shows | Dimension |", "|---|---|---|",
           "| Levels completed (solve rate) | solving games never seen before | Generalization |",
           "| Action efficiency, ARC score | solving them as efficiently as people do | Generalization |",
           "| Recovery after game over (A_d) | changing course after a setback | Adaptation |",
           "| Hypotheses eliminated / kept after refutation | revising beliefs when evidence contradicts them | Adaptation |",
           "| Hypotheses generated, action variety (A_u), share of moves chosen by the agent | choosing its own hypotheses and experiments | Autonomy |",
           "| New states per action (information gain) | how much each experiment reveals | Autonomy |",
           "| Actions per level, earlier vs later levels (T) | using what earlier levels taught | Transfer |",
           "| Moves that changed the grid (R), prediction accuracy | acting usefully and predicting correctly in unfamiliar states | Robustness |",
           "| Tokens and seconds per move | computational cost of the above | Cost (reported, not scored) |",
           "", "Transfer needs at least two completed levels to observe; no run reached that here.", "",
           "## Notes for the paper", "",
           "- Because G is a pass/fail gate, completing 1 of a game's 6 or 7 levels already "
           "gives G = 1. Table 2 reports levels completed against each game's total so "
           "this is visible.",
           "- Generalization works as a gate: G = 1 if the agent completed at least one level, "
           "else 0. Its mean across runs is therefore the share of runs that completed a level.",
           "- Autonomy measures how varied the action choices were (normalized entropy over "
           "action types). A random agent scores high on it by construction, which is why "
           "Generalization gates the verdict. In games with one action type it is not applicable.",
           ""]
    open(os.path.join(out_dir, "summary.md"), "w").write("\n".join(md))

    write_csv(runs, os.path.join(out_dir, "per_run.csv"))
    if rows:
        note = (f" $A_u$ is averaged over {', '.join(multi_action)} only; the other games offer one action type."
                if one_action else "")
        open(os.path.join(out_dir, "table_agents.tex"), "w").write(latex_agent_table(rows, note))
    open(os.path.join(out_dir, "table_controls.tex"), "w").write(latex_controls_table(ctrl))
    if eff_rows:
        open(os.path.join(out_dir, "table_efficiency.tex"), "w").write(latex_efficiency_table(eff_rows))
    if any(r["gen"] != "n/a" for r in hyp_rows):
        open(os.path.join(out_dir, "table_hypotheses.tex"), "w").write(latex_hypotheses_table(hyp_rows))
    open(os.path.join(out_dir, "llm_hypotheses.md"), "w").write(llm_examples(runs))

    import matplotlib
    matplotlib.use("Agg")
    if any(r["n"] for r in rows):
        fig_five_axis(rows, os.path.join(out_dir, "figures", "fig_five_axis.png"), subtitle)
        fig_move_effect(runs, os.path.join(out_dir, "figures", "fig_move_effect.png"))
    fig_controls(ctrl, os.path.join(out_dir, "figures", "fig_controls.png"))
    fig_games(game_grids(runs), os.path.join(out_dir, "figures"))

    print("\n".join(md[: md.index("## Table 2: by game")]))
    print(f"wrote {out_dir}/ ({len(runs)} run files)")


if __name__ == "__main__":
    main()
