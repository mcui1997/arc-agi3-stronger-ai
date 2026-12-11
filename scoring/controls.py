"""Scoring sanity check: synthetic play logs with known behavior.

The real ARC-AGI-3 runs only tell us how today's agents score. These hand-built
logs check that the five-axis scoring itself can tell behaviors apart: an agent
that makes steady progress must score above one that stalls or wanders. They are
synthetic by design and are always labeled that way in the results.
"""


def _rec(action="ACTION1", state="NOT_FINISHED", levels=0, changed=None):
    e = {"action": action, "state": state, "levels_completed": levels}
    if changed is not None:
        e["changed"] = changed
    return e


def control_logs():
    """Return [(name, description, log, target_levels)]."""
    stalling = ([_rec(changed=False) for _ in range(30)]
                + [_rec(action="RESET", state="GAME_OVER", changed=False)] * 5)

    wandering = [_rec(action=f"ACTION{(i % 4) + 1}", changed=(i % 3 != 0)) for i in range(40)]

    narrow = [_rec(action="ACTION1", levels=min(i // 4, 3), changed=False) for i in range(16)]

    progressing = []
    for lvl in range(4):
        steps = 6 - lvl                       # gets faster on later levels
        for k in range(steps):
            progressing.append(_rec(action=f"ACTION{(k % 4) + 1}", levels=lvl, changed=True))
        progressing.append(_rec(action="ACTION2", levels=lvl + 1, changed=True))
    progressing.insert(8, _rec(action="RESET", state="GAME_OVER", levels=1, changed=False))

    return [
        ("Stalling", "repeats one action, nothing changes, dies", stalling, 4),
        ("Wandering", "varied actions that change the grid, but no level completed", wandering, 4),
        ("Narrow progress", "completes levels with a single repeated action", narrow, 4),
        ("Progressing", "completes all 4 levels, recovers from a death, faster on later levels", progressing, 4),
    ]
