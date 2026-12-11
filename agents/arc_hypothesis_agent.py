"""
HypothesisAgent for ARC-AGI-3. Built to the official agents interface
(subclasses agents.agent.Agent). The decision logic is pure and testable,
and is split out so it can be unit-tested without any network.

It is an information-seeking agent: it externalizes hypotheses about which
available actions actually change the world, and prefers the least-tried,
most-effective action. This plays any ARC-AGI-3 game with no game-specific
knowledge, and leaves a clean seam where an LLM or a quantum hypothesis
search can replace `decide_action`.
"""
import hashlib
import os
import random
import time
from arcengine import FrameData, GameAction, GameState

VALUE_TO_ACTION = {a.value: a for a in GameAction}


def grid_signature(frame):
    """frame is list[list[list[int]]] (a stack of grids); hash the top grid."""
    if not frame:
        return None
    grid = frame[-1]
    return tuple(tuple(row) for row in grid)


def available_actions(latest_frame):
    """Return playable GameActions (excluding RESET) from the frame's ints."""
    vals = getattr(latest_frame, "available_actions", None) or []
    acts = [VALUE_TO_ACTION[v] for v in vals if v in VALUE_TO_ACTION]
    acts = [a for a in acts if a is not GameAction.RESET]
    if not acts:  # fall back to all non-reset actions if none advertised
        acts = [a for a in GameAction if a is not GameAction.RESET]
    return acts


def build_hypotheses(latest_frame, action_stats):
    """Externalize H = (W, G, P, C) over the available actions."""
    hyps = []
    for a in available_actions(latest_frame):
        st = action_stats.get(a.value, {"tries": 0, "changes": 0})
        eff = (st["changes"] + 1) / (st["tries"] + 2)   # smoothed effectiveness
        hyps.append({
            "W": {"action": a.name, "effective_prob": round(eff, 3)},
            "G": {"objective": "increase levels_completed"},
            "P": {a.name: "changes world state" if eff > 0.5 else "little/no effect"},
            "C": round(eff, 3),
        })
    return hyps


def decide_action(latest_frame, action_stats):
    """Pure policy: RESET when needed, else least-tried / most-effective action.
    Returns (GameAction, hypotheses). This is the seam for an LLM or quantum search."""
    if latest_frame.state in (GameState.NOT_PLAYED, GameState.GAME_OVER):
        return GameAction.RESET, []
    hyps = build_hypotheses(latest_frame, action_stats)

    def key(a):
        st = action_stats.get(a.value, {"tries": 0, "changes": 0})
        eff = (st["changes"] + 1) / (st["tries"] + 2)
        return (st["tries"], -eff)   # fewest tries first, then most effective

    action = sorted(available_actions(latest_frame), key=key)[0]
    return action, hyps


# --- the Agent subclass is defined only when the official repo is importable ---
try:
    from agents.agent import Agent

    class HypothesisAgent(Agent):
        # fewer actions = faster runs; raise ARC_MAX_ACTIONS for a fuller attempt
        MAX_ACTIONS = int(os.getenv("ARC_MAX_ACTIONS", "40"))

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.action_stats = {}
            self.hypotheses = []
            self.metrics_log = []
            self._prev_sig = None
            self._prev_action = None
            self._next_xy = None      # a subclass may set click coordinates for ACTION6
            self._extra_log = {}      # a subclass may add fields to this step's log entry
            # AGENT_SEED makes repeat runs reproducible (random moves, probe clicks)
            self.seed = int(os.getenv("AGENT_SEED", "0") or 0)
            random.seed(self.seed)
            self._first_grid = None   # game's starting grid (for figures)
            self._last_grid = None    # grid before the final move (for figures)

        def is_done(self, frames, latest_frame):
            return latest_frame.state is GameState.WIN

        def decide(self, latest_frame):
            """The policy seam. Override this to swap in an LLM or quantum search."""
            return decide_action(latest_frame, self.action_stats)

        def extra_metrics(self):
            """Extra top-level fields for the metrics file (subclasses override)."""
            return {"agent": type(self).__name__.lower(), "seed": self.seed,
                    "max_actions": self.MAX_ACTIONS,
                    "game_label": os.getenv("GAME_LABEL", ""),
                    "first_grid": self._first_grid, "last_grid": self._last_grid}

        def choose_action(self, frames, latest_frame):
            sig = grid_signature(latest_frame.frame)
            if latest_frame.frame:
                grid = [list(row) for row in latest_frame.frame[-1]]
                if self._first_grid is None:
                    self._first_grid = grid
                self._last_grid = grid
            # learn whether the previous action actually changed the world,
            # and backfill that effect onto the previous log entry
            if self._prev_action is not None and self._prev_action is not GameAction.RESET:
                st = self.action_stats.setdefault(self._prev_action.value, {"tries": 0, "changes": 0})
                st["tries"] += 1
                changed = sig != self._prev_sig
                if changed:
                    st["changes"] += 1
                if self.metrics_log:
                    self.metrics_log[-1]["changed"] = bool(changed)

            action, hyps = self.decide(latest_frame)
            self.hypotheses = hyps

            if action.is_complex():
                if self._next_xy is not None:
                    x, y = self._next_xy
                    reason = "coordinate chosen by the policy"
                else:
                    x, y = random.randint(0, 63), random.randint(0, 63)
                    reason = "probe a coordinate (information seeking)"
                action.set_data({"x": x, "y": y})
                action.reasoning = {"desired_action": action.value, "my_reason": reason}
            else:
                try:
                    action.reasoning = "info-seeking: least-tried, most-effective available action"
                except Exception:
                    pass

            xy = None
            if action.is_complex():
                d = getattr(action, "action_data", None)
                xy = [getattr(d, "x", None), getattr(d, "y", None)]
            self.metrics_log.append({
                "action": action.name, "xy": xy, "state": latest_frame.state.name,
                # wall-clock time and a short fingerprint of the grid this move was chosen on
                "t": round(time.time(), 3),
                "sig": hashlib.md5(repr(sig).encode()).hexdigest()[:12] if sig else None,
                "levels_completed": getattr(latest_frame, "levels_completed", 0),
                "win_levels": getattr(latest_frame, "win_levels", 0),
                "viable_hypotheses": len(hyps), "changed": None,
                **(self._extra_log or {}),
            })
            self._next_xy, self._extra_log = None, {}
            # persist our metrics so they survive the subprocess run (best-effort)
            try:
                import json, os
                path = os.getenv("ARC_METRICS_PATH", "hypothesis_metrics.json")
                with open(path, "w") as fh:
                    json.dump({"game_id": self.game_id, "log": self.metrics_log,
                               "last_hypotheses": self.hypotheses,
                               **self.extra_metrics()}, fh)
            except Exception:
                pass
            self._prev_sig, self._prev_action = sig, action
            return action

    class RandomBaseline(HypothesisAgent):
        """Weak baseline: picks a random available action, but logs identically
        to HypothesisAgent so the two runs are directly comparable."""

        def decide(self, latest_frame):
            if latest_frame.state in (GameState.NOT_PLAYED, GameState.GAME_OVER):
                return GameAction.RESET, []
            action = random.choice(available_actions(latest_frame))
            return action, build_hypotheses(latest_frame, self.action_stats)
except Exception:   # agents repo not importable (e.g. during offline unit tests)
    HypothesisAgent = None
    RandomBaseline = None
