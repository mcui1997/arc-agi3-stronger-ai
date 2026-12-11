"""Offline tests for efficiency against human baselines.

The first case is a real run (run 10, r11l, HypothesisAgent): ARC's own scorecard
reported 57 actions for level 1 and a level score of 14.897 = (22/57)^2 * 100.
Run: python scoring/test_efficiency.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from aggregate import efficiency, hypothesis_metrics, info_time_metrics, load_baselines

R11L = [22, 33, 51, 26, 52, 49]


def log(levels_by_step):
    return [{"action": "ACTION6", "levels_completed": lv} for lv in levels_by_step]


def test_matches_arc_scorecard():
    e = efficiency(log([0] * 57 + [1] * 24), R11L)
    assert e["level_actions"] == [57]
    assert abs(e["action_eff"] - 22 / 57) < 1e-9
    level_score = min(1.15, (22 / 57) ** 2)
    assert abs(level_score * 100 - 14.89689135118498) < 1e-9      # ARC's own number
    wsum = sum(range(1, 7))
    assert abs(e["arc_score"] - min(level_score * 1 / wsum, 1 / wsum)) < 1e-12


def test_no_level():
    e = efficiency(log([0] * 80), R11L)
    assert e["actions_to_l1"] is None and e["action_eff"] == 0 and e["arc_score"] == 0
    assert abs(e["budget_x"] - 80 / 22) < 1e-9


def test_two_levels_and_cap():
    e = efficiency(log([0] * 10 + [1] * 20 + [2] * 5), R11L)   # faster than humans on both
    assert e["level_actions"] == [10, 20]
    s1, s2 = 1.15, 1.15                                         # both capped at 1.15
    wsum = sum(range(1, 7))
    assert abs(e["arc_score"] - min((1 * s1 + 2 * s2) / wsum, 3 / wsum)) < 1e-12


def test_hypothesis_metrics():
    H = lambda *ids: [{"id": i} for i in ids]
    log = [
        {"action": "RESET"},
        {"action": "ACTION1", "hyps": H("H1", "H2"), "hyp_checks": {"H1": True, "H2": False}},
        {"action": "ACTION2", "hyps": H("H1", "H3"), "hyp_checks": {"H1": False, "H3": None}},  # H2 eliminated
        {"action": "ACTION3", "hyps": H("H1", "H4"), "hyp_checks": {"H1": False, "H4": True}},  # H1 kept after refutation
        {"action": "ACTION4", "hyps": H("H4"), "hyp_checks": {"H4": False}},                     # H1 eliminated; last H4 refutation has no next turn
    ]
    m = hypothesis_metrics(log)
    assert m["generated"] == 4                       # H1, H2, H3, H4
    assert (m["checked"], m["confirmed"], m["refuted"]) == (6, 2, 4)
    assert (m["eliminated"], m["kept"]) == (2, 1)    # H2 dropped, H1 kept once then dropped
    assert abs(m["hyp_efficiency"] - 2 / 5) < 1e-12
    assert hypothesis_metrics([{"action": "ACTION1"}]) is None


def test_info_time_metrics():
    log = [{"sig": "a", "t": 0.0}, {"sig": "b", "t": 2.0}, {"sig": "a", "t": 4.0, "levels_completed": 1}]
    m = info_time_metrics(log, tokens_in=300, tokens_out=60)
    assert abs(m["new_states_per_action"] - 2 / 3) < 1e-12
    assert m["sec_per_move"] == 2.0 and m["sec_to_l1"] == 4.0 and m["tokens_per_move"] == 120
    assert info_time_metrics([{"action": "ACTION1"}])["new_states_per_action"] is None


def test_baselines_file():
    b = load_baselines()
    assert set(b) >= {"ls20", "ft09", "vc33", "cn04", "r11l"}
    assert b["r11l"]["baseline_actions"] == R11L


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("ok", t.__name__)
    print(f"all {len(tests)} tests passed")
