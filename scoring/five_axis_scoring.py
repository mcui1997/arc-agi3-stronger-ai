"""
Five-axis "Stronger AI" scoring for an ARC-AGI-3 run.

Turns a run log (the per-action records our HypothesisAgent writes) into the five
measurable dimensions the project defines, each normalized to [0, 1] with a
threshold, and an overall Weak / Stronger / Strong classification.

These are transparent, defensible PROXIES computed from one run. Thresholds are
placeholders meant to be calibrated once we have baseline and multi-seed data.
Each log record is a dict with keys:
    action (str), state (str), levels_completed (int), viable_hypotheses (int)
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
    return h / log2(len(counts))   # normalized to [0,1]


def _actions_per_level(log):
    """Segment the run into levels and return actions spent on each completed level."""
    segments, start, cur = [], 0, 0
    for i, e in enumerate(log):
        lv = e.get("levels_completed", 0)
        if lv > cur:                      # a level was just completed
            segments.append(i - start + 1)
            start, cur = i + 1, lv
    return segments


def score_five_axes(log, target_levels=None, threshold=THRESHOLD):
    """Return the five axis scores, their pass/fail, and the classification."""
    n = len(log)
    if n == 0:
        zero = {k: 0.0 for k in ("G", "A_d", "A_u", "T", "R")}
        return {**zero, "classification": "Weak", "passed": 0, "details": {"note": "empty log"}}

    final_levels = max(e.get("levels_completed", 0) for e in log)
    states = [e.get("state", "") for e in log]
    actions = [e.get("action", "") for e in log if e.get("action") != "RESET"]
    deaths = sum(1 for s in states if s == "GAME_OVER")

    # Generalization: progress beyond the tutorial level, normalized to a target
    tgt = target_levels or max(final_levels, 1)
    G = min(1.0, final_levels / tgt) if tgt else 0.0

    # Adaptation: did it recover after setbacks? actions-to-next-progress after a death
    recoveries, setbacks = 0, 0
    for i, s in enumerate(states):
        if s == "GAME_OVER":
            setbacks += 1
            lv_now = log[i].get("levels_completed", 0)
            if any(log[j].get("levels_completed", 0) > lv_now for j in range(i + 1, n)):
                recoveries += 1
    if setbacks == 0:
        A_d = 1.0 if final_levels > 0 else 0.5     # never needed to adapt
    else:
        A_d = recoveries / setbacks

    # Autonomy: breadth of self-directed strategy = normalized entropy of action choice
    A_u = _entropy(list(Counter(actions).values())) if actions else 0.0

    # Transfer: are later levels solved more efficiently than earlier ones?
    seg = _actions_per_level(log)
    if len(seg) >= 2:
        early = sum(seg[: len(seg) // 2]) / max(1, len(seg) // 2)
        late = sum(seg[len(seg) // 2:]) / max(1, len(seg) - len(seg) // 2)
        T = max(0.0, min(1.0, (early - late) / early)) if early > 0 else 0.0
    else:
        T = 0.0   # cannot demonstrate transfer with fewer than two solved levels

    # Robustness: useful behavior maintained under hazards (few deaths per action)
    R = max(0.0, 1.0 - deaths / n)

    scores = {"G": round(G, 3), "A_d": round(A_d, 3), "A_u": round(A_u, 3),
              "T": round(T, 3), "R": round(R, 3)}
    passed = sum(1 for v in scores.values() if v >= threshold)
    if passed <= 1:
        cls = "Weak"
    elif passed <= 3:
        cls = "Stronger"
    else:
        cls = "Strong"

    return {**scores, "classification": cls, "passed": passed,
            "details": {"actions": n, "final_levels": final_levels,
                        "deaths": deaths, "levels_segments": seg}}


if __name__ == "__main__":
    import json
    weak = ([{"action": "ACTION1", "state": "NOT_FINISHED", "levels_completed": 0, "viable_hypotheses": 4}] * 30
            + [{"action": "RESET", "state": "GAME_OVER", "levels_completed": 0, "viable_hypotheses": 0}] * 5)
    strong = []
    for lvl in range(4):
        for k in range(4):
            strong.append({"action": f"ACTION{(k % 4) + 1}", "state": "NOT_FINISHED",
                           "levels_completed": lvl, "viable_hypotheses": 4})
        strong.append({"action": "ACTION1", "state": "NOT_FINISHED", "levels_completed": lvl + 1, "viable_hypotheses": 4})
    print("WEAK  ->", json.dumps(score_five_axes(weak, target_levels=4)))
    print("STRONG->", json.dumps(score_five_axes(strong, target_levels=4)))
