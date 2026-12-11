"""Offline tests for the five-axis scoring. Run: python scoring/test_five_axis.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from five_axis_scoring import score_five_axes


def rec(action="ACTION1", state="NOT_FINISHED", levels=0, changed=None):
    e = {"action": action, "state": state, "levels_completed": levels,
         "viable_hypotheses": 4}
    if changed is not None:
        e["changed"] = changed
    return e


def run():
    passed = total = 0

    def check(name, cond):
        nonlocal passed, total
        total += 1
        passed += bool(cond)
        print(("PASS" if cond else "FAIL"), name)

    # empty -> Weak
    check("empty -> Weak", score_five_axes([])["classification"] == "Weak")

    # the real GitHub run: 41 varied actions, 0 levels, no deaths -> must be Weak
    real = [rec(action=f"ACTION{(i % 6) + 1}") for i in range(41)]
    r = score_five_axes(real)
    check("zero-progress run -> Weak (gate)", r["classification"] == "Weak")
    check("zero-progress run: G == 0", r["G"] == 0.0)

    # weak: stalls and dies -> Weak
    weak = [rec() for _ in range(30)] + [rec(action="RESET", state="GAME_OVER")] * 5
    check("stalling/dying -> Weak", score_five_axes(weak)["classification"] == "Weak")

    # stronger: progresses through levels, varied actions, effective moves
    strong = []
    for lvl in range(4):
        for k in range(4):
            strong.append(rec(action=f"ACTION{(k % 4) + 1}", levels=lvl, changed=True))
        strong.append(rec(action="ACTION1", levels=lvl + 1, changed=True))
    s = score_five_axes(strong, target_levels=4)
    check("progressing agent -> Stronger or Strong",
          s["classification"] in ("Stronger", "Strong"))
    check("progressing agent: G passes", s["G"] >= 0.5)

    # a progressing but one-dimensional agent (only G) should NOT be Stronger
    only_g = [rec(action="ACTION1", levels=min(i // 3, 4), changed=False) for i in range(15)]
    og = score_five_axes(only_g, target_levels=4)
    check("progress but no breadth -> not Strong", og["classification"] != "Strong")

    # all scores bounded [0,1]
    check("scores bounded", all(0.0 <= s[k] <= 1.0 for k in ("G", "A_d", "A_u", "T", "R")))

    # click-only game: one action type -> Autonomy not applicable, not a 0
    clicks = [rec(action="ACTION6", changed=True) for _ in range(40)]
    c = score_five_axes(clicks, n_action_types=1)
    check("one action type -> Autonomy is None", c["A_u"] is None)
    check("one action type -> no progress still Weak", c["classification"] == "Weak")
    c2 = score_five_axes(clicks)
    check("unknown action set -> Autonomy scored (0)", c2["A_u"] == 0.0)

    print(f"\n{passed}/{total} checks passed")
    return passed == total


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
