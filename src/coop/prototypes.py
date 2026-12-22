"""Small reversible puzzles. The distance table labels useful proposals after play."""

from collections import defaultdict, deque
from functools import cache
from random import Random
from itertools import product
from statistics import mean
from pathlib import Path
import csv
from .select import screen

TASKS = ["opening", "collision", "repair"]
PAIRS = ((0, 1), (2, 3), (0, 2), (1, 3))
RING = tuple((i, (i + 1) % 8) for i in range(8))
VINE = (0, 1, 2, 3, 1, 0, 3, 2)


def moves(kind, s):
    if kind == "thread":
        for i, (a, b) in enumerate(RING):
            yield ((i + 1) // 2) % 4, i, s ^ (1 << a) ^ (1 << b)
    elif kind == "tide":
        for i, (a, b) in enumerate(PAIRS):
            p = list(s)
            p[a], p[b] = p[b], p[a]
            yield i, i, tuple(p)
    elif kind == "garden":
        left, r = s
        if left:
            yield VINE[left - 1], 0, (left - 1, r)
        if r < 8:
            yield VINE[r], 1, (left, r + 1)
        if left < 4:
            yield VINE[left], 2, (left + 1, r)
        if r > 4:
            yield VINE[r - 1], 3, (left, r - 1)
    else:
        raise KeyError(kind)


@cache
def distances(kind):
    goal = {"garden": (0, 8), "thread": 0, "tide": tuple(range(4))}[kind]
    q = deque([goal])
    dist = {goal: 0}
    while q:
        s = q.popleft()
        for _, _, t in moves(kind, s):
            if t not in dist:
                dist[t] = dist[s] + 1
                q.append(t)
    return dist


def opening(kind, task):
    # clockwise lamps, row-major pockets, or two fronts growing from the root
    return {
        "thread": [255, 85, 51],
        "garden": [(4, 4), (4, 5), (3, 5)],
        "tide": [(3, 2, 1, 0), (2, 3, 1, 0), (1, 0, 3, 2)],
    }[kind][task]


def visible(kind, state):
    if kind == "garden":
        return state[0] + 8 - state[1]
    if kind == "thread":
        return state.bit_count()
    return sum(i != v for i, v in enumerate(state))


def trial(kind, n, team, rep, task):
    d = distances(kind)
    state = opening(kind, task)
    who = [(r + rep) % n for r in range(4)]
    attended = set()
    origins = set()
    gap = worst = 0
    if task == 2:
        options = [s for _, _, s in moves(kind, state) if d[s] > d[state]]
        if options:
            state = options[rep % len(options)]
        else:
            raise ValueError((kind, state))
    after = d[state]
    invite = rep % n
    for i in range(18):
        if not d[state]:
            break
        bids = []
        for seat in range(n):
            r = Random(12345 + rep * 100000 + i * 100 + seat)
            attentive = 0.90 if team == "support" else (0.99 if seat == 0 else 0.63)
            if r.random() > attentive:
                continue
            permitted = [z for z in moves(kind, state) if who[z[0]] == seat]
            if not permitted:
                continue
            # Prefer an obvious gain; slips sample the alternatives.
            slip = r.random() < 0.16
            choice = min(permitted, key=lambda z: (0 if slip else visible(kind, z[2]), r.random()))
            gain = visible(kind, state) - visible(kind, choice[2])
            bids.append((gain, seat, choice[2]))
        if bids:
            # A dominant first speaker can suggest the same visible change.
            _, actor, nxt = max(bids, key=lambda z: (z[0], -((z[1] - invite) % n)))
            origin = 0 if team == "uneven" and (i + rep) % 3 == 0 else actor
            if d[nxt] < d[state]:
                attended.add(actor)
                origins.add(origin)
                gap = -1
            invite = (actor + 1) % n if task == 1 else (invite + 1) % n
            state = nxt
        gap += 1
        worst = max(worst, gap)
        after = min(after, d[state])
    return [
        int(d[state] == 0),
        int(len(attended) < n),
        int(len(origins) < n),
        len(origins) / n,
        int(worst >= 3),
        int(after <= d[opening(kind, task)]) if task == 2 else None,
    ]


def run():
    groups = defaultdict(list)
    for kind, n, team, rep, task in product(
        screen(), (2, 3, 4), ("support", "uneven"), range(24), range(3)
    ):
        groups[kind, n, team, TASKS[task]].append(trial(kind, n, team, rep, task))
    with Path("reports/pilot.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "puzzle",
                "seats",
                "team",
                "task",
                "count",
                "win",
                "no_useful_execution",
                "missing_useful_origin",
                "origin_coverage",
                "stall",
                "recovered",
            ]
        )
        for key, rows in groups.items():
            w.writerow(
                [
                    *key,
                    len(rows),
                    *[round(mean(col), 4) if col[0] is not None else "" for col in zip(*rows)],
                ]
            )
    for kind in screen():
        rows = [r for k, g in groups.items() if k[0] == kind for r in g]
        print(kind, len(rows), [round(mean(x for x in c if x is not None), 3) for c in zip(*rows)])
