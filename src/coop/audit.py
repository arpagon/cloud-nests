"""Read-only game regression checks. No renderer, fonts or PDF libraries required."""

import json
from pathlib import Path

from .engine import choices, initial, outcome, step
from .schema import Action, as_tuple, setup
from .search import solve


def follow(m, seq, bridge=True):
    """Replay a diagram in column order, inferring the required powers from its rows."""
    s = initial(setup(m, bridge=bridge))
    for arm, row in seq:
        (a,) = [v for v in choices(s) if v.arm == arm and v.row == row]
        s = step(s, a)
    return s


def teaching():
    """Check the Flower opening and replay each solution both as actions and as a guide."""
    opening = [(0, 0), (0, 0)]
    wind, leaf = 3, 2
    assert setup(0).board.roles[0][0][0] == wind
    assert setup(0).board.roles[0][1][0] == leaf
    assert {a for a in choices(follow(0, opening)) if a.arm == 0} == {
        Action(0, -1, leaf),
        Action(0, 0, 0),
        Action(0, 1, 1),
    }
    # The four teaching boards are independent of the regular mission boards.
    assert setup(26).target.end == (2, 2)
    assert setup(27).target.stars == (1, -1)
    assert setup(28).target.end == (1, 2)
    assert setup(29).board.world == 3
    solutions = json.loads(Path("reports/solutions.json").read_text(encoding="utf-8"))
    seen = set()
    for item in solutions:
        m, bridge = item["id"], item["bridge"]
        assert (m, bridge) not in seen
        seen.add((m, bridge))
        state = initial(setup(m, bridge=bridge))
        for action in item["actions"]:
            state = step(state, Action(*action))
        guide = as_tuple(item["guide"])
        assert state.paths == guide and outcome(state) == "completed", (m, bridge)
        sequence = ((arm, guide[arm][col]) for col in range(6) for arm in range(2))
        assert follow(m, sequence, bridge) == state, (m, bridge)
    assert seen == {(m, bridge) for m in range(30) for bridge in (True, False)}
    return len({m for m, _ in seen})


def audit():
    counts = solve(check=True)
    counts["witnesses"] = teaching()
    assert counts == {"deals": 540, "sessions": 7128, "rain_recoveries": 81234, "witnesses": 30}
    return counts


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
