"""Independent checks for the printed guide, optional exercises and three-card composition."""

from itertools import permutations
from pathlib import Path
from collections import Counter
import csv
from .schema import setup, catalog, QUOTA
from .engine import initial, step, choices, owner, stock, outcome
from .render import guide
from .search import graph
from .manual import LESSONS, CHALLENGES


def follow(m, seq):
    s = initial(setup(m))
    for arm, row in seq:
        (a,) = [v for v in choices(s) if v.arm == arm and v.row == row]
        s = step(s, a)
    return s


def teaching():
    assert len(LESSONS) == 11 and len(CHALLENGES) == 7
    # Quick-start teaching line, voluntary reversal and the dashed cut-through.
    assert setup(26).board.roles[0][0] == (0, 2, 3)
    assert setup(26).board.roles[1][0][0] == 0
    assert setup(26).board.roles[0][1][0] == 2
    assert setup(26).board.roles[0][2][0] == 3
    q = [(0, 0)] * 3 + [(1, 0)]
    assert follow(26, q) == follow(26, q + [(0, -1), (0, 0)])
    assert setup(26).board.bridges[0] == (2, 1)
    assert follow(26, [(0, 2)] * 3 + [(0, 1)] + [(0, -1)] * 4) == initial(setup(26))
    assert setup(26).target.end == (2, 2)
    assert setup(27).target.stars == (1, -1)
    assert setup(28).target.end == (1, 2)
    assert setup(29).board.world == 3
    assert setup(10).target == ((0, 0), (0, 1))
    for m in range(30):
        p = guide(m)
        assert (
            outcome(follow(m, [(a, p[a][j]) for j in range(6) for a in range(2)])) == "completed"
        )


def audit():
    teaching()
    records = {}
    adverse = 0
    with Path("reports/agency.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "mission families safe_openings reachable prune_events sun_min drop_min leaf_min wind_min fork_roles".split()
        )
        for m in range(30):
            cfg = setup(m)
            adj, d, goals = graph(cfg)
            assert len(goals) >= 2 and set(adj) == set(d)
            minimum = [min(QUOTA - stock(cfg.board, p)[r] for p in goals) for r in range(4)]
            assert min(minimum) >= 1
            # Counterfactual rain: every legally prunable tip, even off a winning path.
            count = 0
            forks = set()
            for p, edges in adj.items():
                useful = []
                for a, v in edges.items():
                    if a.row < 0:
                        assert v in d and d[v] <= d[p] + 1
                        count += 1
                    elif sum(map(len, p)) + d[v] == 11:
                        useful.append(a)
                # Distinct next spaces for the same power with a monotone finish.
                forks.update(k for k, n in Counter(a.role for a in useful).items() if n >= 2)
            w.writerow(
                [
                    m,
                    len(goals),
                    sum(d[t] == 11 for t in adj[((), ())].values()),
                    len(d),
                    count,
                    *minimum,
                    " ".join(str(x) for x in sorted(forks)) or "none",
                ]
            )
            if m < 26:
                adverse += count
            records[m] = minimum
    _, missions, _ = catalog()
    total = 0
    for w in range(4):
        cards = [m for m, (face, _) in enumerate(missions) if face == w]
        for order in permutations(cards, 3):
            for n in (2, 3, 4):
                for start in range(n):
                    for i, m in enumerate(order):
                        cfg = setup(m, n, (start + i) % n)
                        assert {owner(cfg, r) for r, q in enumerate(records[m]) if q} == set(
                            range(n)
                        )
                    total += 1
    print(
        f"{total} ordered three-card deals; {adverse} possible single rain reversals, all recoverable"
    )


if __name__ == "__main__":
    audit()
