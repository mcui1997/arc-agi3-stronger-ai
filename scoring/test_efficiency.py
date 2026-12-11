"""Offline tests for efficiency against human baselines.

The first case is a real run (run 10, r11l, HypothesisAgent): ARC's own scorecard
reported 57 actions for level 1 and a level score of 14.897 = (22/57)^2 * 100.
Run: python scoring/test_efficiency.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from aggregate import efficiency, load_baselines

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
