"""
Five-axis "Stronger AI" scoring for an ARC-AGI-3 run.

Turns a run log into the five measurable dimensions the project defines, each in
[0, 1] with a threshold, and an overall Weak / Stronger / Strong classification.

Design note (important): Generalization is a GATE. A system that makes no real
task progress cannot be "Stronger," no matter how it scores on the other axes.
This prevents the false positive where an agent that solves nothing is labeled
Stronger because it was, e.g., autonomous-by-construction and never died.

Autonomy is "not applicable" (None) when the game offers only one action type
(for example click-only games, where every move is ACTION6): variety across
action types cannot be measured there, so the axis is left out of the pass
count instead of scoring every agent 0 by construction.

Each log record is a dict with keys:
    action (str), state (str), levels_completed (int), viable_hypotheses (int)
    changed (bool, optional) -- did this action change the world frame
"""
from collections import Counter
from math import log2

THRESHOLD = 0.5   # an axis "passes" at or above this


def _entropy(counts):
    total = sum(counts)
    if total <= 0 or len(counts) <= 1:
        return 0.0
    probs = [c / total for c in counts if c > 0]
    h = -sum(p * log2(p) for p in probs)
    return h / log2(len(counts))


def _actions_per_level(log):
    segments, start, cur = [], 0, 0
    for i, e in enumerate(log):
        lv = e.get("levels_completed", 0)
        if lv > cur:
            segments.append(i - start + 1)
            start, cur = i + 1, lv
    return segments


def score_five_axes(log, target_levels=None, threshold=THRESHOLD, n_action_types=None):
    """n_action_types: how many distinct (non-RESET) action types the game offers.
    If it is 1, Autonomy is not applicable and returned as None."""
    n = len(log)
    if n == 0:
        zero = {k: 0.0 for k in ("G", "A_d", "A_u", "T", "R")}
        return {**zero, "classification": "Weak", "passed": 0,
                "details": {"note": "empty log"}}

    final_levels = max(e.get("levels_completed", 0) for e in log)
    states = [e.get("state", "") for e in log]
    actions = [e.get("action", "") for e in log if e.get("action") != "RESET"]
    deaths = sum(1 for s in states if s == "GAME_OVER")

    # Generalization: progress beyond the tutorial level (the gate)
    tgt = target_levels or max(final_levels, 1)
    G = min(1.0, final_levels / tgt) if tgt else 0.0

    # Adaptation: recovery after setbacks; no free credit without progress
    recoveries = setbacks = 0
    for i, s in enumerate(states):
        if s == "GAME_OVER":
            setbacks += 1
            lv_now = log[i].get("levels_completed", 0)
            if any(log[j].get("levels_completed", 0) > lv_now for j in range(i + 1, n)):
                recoveries += 1
    if setbacks == 0:
        A_d = 1.0 if final_levels > 0 else 0.0
    else:
        A_d = recoveries / setbacks

    # Autonomy: breadth of self-directed action selection (normalized entropy)
    A_u = _entropy(list(Counter(actions).values())) if actions else 0.0
    if n_action_types == 1:
        A_u = None                         # one action type: variety not measurable

    # Transfer: later levels solved more efficiently than earlier ones
    seg = _actions_per_level(log)
    if len(seg) >= 2:
        half = len(seg) // 2
        early = sum(seg[:half]) / max(1, half)
        late = sum(seg[half:]) / max(1, len(seg) - half)
        T = max(0.0, min(1.0, (early - late) / early)) if early > 0 else 0.0
    else:
        T = 0.0

    # Robustness: useful behavior maintained. If the log records per-action
    # effect, use the fraction of actions that actually changed the world;
    # otherwise fall back to "did not die" (1 - deaths/actions).
    if any("changed" in e for e in log):
        effective = sum(1 for e in log if e.get("changed") is True)
        R = effective / n
    else:
        R = max(0.0, 1.0 - deaths / n)

    scores = {"G": round(G, 3), "A_d": round(A_d, 3),
              "A_u": None if A_u is None else round(A_u, 3),
              "T": round(T, 3), "R": round(R, 3)}
    applicable = [v for v in scores.values() if v is not None]
    passed = sum(1 for v in applicable if v >= threshold)

    # Classification with the generalization gate
    if scores["G"] < threshold:
        cls = "Weak"                       # no real progress -> cannot be Stronger
    elif passed == len(applicable):        # every applicable axis passes
        cls = "Strong"
    elif passed >= 3:                      # G + at least two other axes
        cls = "Stronger"
    else:
        cls = "Weak"

    return {**scores, "classification": cls, "passed": passed,
            "details": {"actions": n, "final_levels": final_levels,
                        "deaths": deaths, "levels_segments": seg,
                        "has_effect_data": any("changed" in e for e in log)}}
