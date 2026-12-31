"""Breadth-first game graphs, optimal paths and exhaustive checks for each deal."""

from collections import Counter, deque, defaultdict
from heapq import heappop, heappush
from io import StringIO
from itertools import count, permutations
import csv
import json
from .engine import options, transition, initial, legal, step, outcome, owner, stock
from .schema import setup, catalog, QUOTA
from .generate import generate, geometry, pool, no_bridge, write_or_check

ROOT = ((), ())


def graph(cfg):
    adj = {}
    back = defaultdict(list)
    depth = {ROOT: 0}
    pending = deque([ROOT])
    while pending:
        p = pending.popleft()
        adj[p] = {}
        for a in options(cfg.board, cfg.target, cfg.bridge, p):
            t = transition(p, a)
            adj[p][a] = t
            back[t].append(p)
            if t not in depth:
                depth[t] = depth[p] + 1
                pending.append(t)
    goals = [p for p in depth if sum(map(len, p)) == 12]
    d = {g: 0 for g in goals}
    q = deque(goals)
    while q:
        p = q.popleft()
        for t in back[p]:
            if t not in d:
                d[t] = d[p] + 1
                q.append(t)
    return adj, d, goals


def shortest(adj, cost=lambda a: 1, allowed=tuple(range(4)), limit=None):
    # Unit-cost BFS from root is also available via graph's reverse BFS.
    serial = count()
    queue = [(0, next(serial), ROOT, ())]
    best = {ROOT: 0}
    while queue:
        val, _, p, actions = heappop(queue)
        if val != best[p]:
            continue
        if sum(map(len, p)) == 12:
            return "solved", val, actions
        if limit is not None and len(best) > limit:
            return "unknown", None, ()
        for a, t in adj[p].items():
            if a.role not in allowed:
                continue
            w = cost(a)
            if w < 0:
                raise ValueError("negative cost")
            if val + w < best.get(t, float("inf")):
                best[t] = val + w
                heappush(queue, (val + w, next(serial), t, actions + (a,)))
    return "impossible", None, ()


def proof(m, bridge):
    cfg = setup(m, bridge=bridge)
    adj, d, goals = graph(cfg)
    assert geometry(cfg.board)
    assert set(d) == set(adj), ("unrecoverable", m)
    expected = pool(cfg.board)[cfg.target]
    assert set(goals) == {v for v in expected if bridge or no_bridge(cfg.board, v)}
    status, length, path = shortest(adj)
    assert status == "solved" and d[ROOT] == length == 12
    assert all(min(stock(cfg.board, p)) >= 0 for p in adj)
    solo = {}
    rows = []
    for n in range(2, 5):
        for r in range(n):
            assigned = setup(m, n, r, bridge)
            s = initial(assigned)
            for a in path:
                assert a in legal(s, owner(assigned, a.role))
                s = step(s, a)
            assert outcome(s) == "completed"
            for seat in range(n):
                roles = tuple(k for k in range(4) if owner(assigned, k) == seat)
                if roles not in solo:
                    solo[roles] = shortest(adj, allowed=roles)[0]
                assert solo[roles] == "impossible"
            rows.append(
                [
                    m,
                    cfg.board.world + 4 * cfg.board.lesson,
                    int(bridge),
                    n,
                    r,
                    len(adj),
                    len(goals),
                    length,
                    sum(d[p] == 11 for p in adj[ROOT].values()),
                    max(d.values()),
                    max(d[p] + sum(map(len, p)) - 12 for p in d) // 2,
                    "0123",
                    "required",
                    " ".join(f"{a.arm}{a.row}" for a in path),
                ]
            )
    return rows, dict(id=m, bridge=bridge, goals=len(goals), actions=path, guide=s.paths)


def sessions(*, check):
    """Verify single-tip rain recovery and three-card sessions with rotating powers."""
    records = {}
    rain_events = 0
    with StringIO() as f:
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
            prunes = 0
            forks = set()
            for p, edges in adj.items():
                useful = []
                for a, v in edges.items():
                    if a.row < 0:
                        assert v in d and d[v] <= d[p] + 1
                        prunes += 1
                    elif sum(map(len, p)) + d[v] == 11:
                        useful.append(a)
                # Distinct next spaces for the same power with a monotone finish.
                forks.update(k for k, n in Counter(a.role for a in useful).items() if n >= 2)
            w.writerow(
                [
                    m,
                    len(goals),
                    sum(d[t] == 11 for t in adj[ROOT].values()),
                    len(d),
                    prunes,
                    *minimum,
                    " ".join(str(x) for x in sorted(forks)) or "none",
                ]
            )
            if m < 26:
                rain_events += prunes
            records[m] = minimum
        write_or_check("reports/agency.csv", f.getvalue(), check)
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
    return total, rain_events


def solve(*, check=False):
    """Regenerate game data and all reports, or verify them in memory."""
    if not __debug__:
        raise RuntimeError("run the game proofs without Python optimization")
    generate(check=check)
    catalog.cache_clear()
    boards, ms, ls = catalog()
    assert len(set(ms)) == 26 and len(set(boards)) == 8 and len(ls) == 4
    cases = []
    deals = 0
    with StringIO() as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "mission board bridge seats rotation states families cost first max_distance max_prunes roles cooperation path".split()
        )
        for m in range(30):
            for bridge in (True, False):
                rows, item = proof(m, bridge)
                w.writerows(rows)
                deals += len(rows)
                cases.append(item)
        write_or_check("reports/witnesses.csv", f.getvalue(), check)
    write_or_check(
        "reports/solutions.json", json.dumps(cases, separators=(",", ":")) + "\n", check
    )
    with StringIO() as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["face", "task", "n", "legal"])
        for b in range(8):
            for m in range(30):
                for n in (2, 3, 4):
                    w.writerow([b, m, n, int(boards[b] == setup(m).board)])
        write_or_check("reports/compatibility.csv", f.getvalue(), check)
    total, rain = sessions(check=check)
    return {"deals": deals, "sessions": total, "rain_recoveries": rain}
