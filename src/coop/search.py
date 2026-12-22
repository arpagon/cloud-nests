"""Independent finite-state audit; no distances exposed to behavioral policies."""

from collections import deque, defaultdict
from heapq import heappop, heappush
from itertools import count
from pathlib import Path
import csv
import json
from .engine import options, transition, initial, step, outcome, owner, stock
from .schema import setup, catalog
from .generate import generate, geometry, pool, no_bridge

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


def solve():
    generate()
    catalog.cache_clear()
    boards, ms, ls = catalog()
    assert len(set(ms)) == 26 and len(set(boards)) == 8 and len(ls) == 4
    cases = []
    with open("reports/witnesses.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "mission board bridge seats rotation states families cost first max_distance max_prunes roles cooperation path".split()
        )
        for m in range(30):
            for bridge in (True, False):
                rows, item = proof(m, bridge)
                w.writerows(rows)
                cases.append(item)
    Path("reports/solutions.json").write_text(json.dumps(cases, separators=(",", ":")) + "\n")
    with open("reports/compatibility.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["face", "task", "n", "legal"])
        for b in range(8):
            for m in range(30):
                for n in (2, 3, 4):
                    w.writerow([b, m, n, int(boards[b] == setup(m).board)])
    print(len(cases) * 9, "verified deals, including lessons and closed bridges")
