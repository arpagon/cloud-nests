"""Generate bounded original trellises; enumerate paired paths and cover teaching needs."""

from collections import defaultdict, Counter
from itertools import product, combinations
from random import Random
import json
from pathlib import Path
from .schema import X, Y, NEST, Board, Target, QUOTA
from .select import frontier


def make(world, seed, lesson=False):
    rng = Random(seed)
    roles = tuple(tuple(tuple(rng.sample(range(4), 3)) for _ in X) for _ in Y)
    links, bridges = [], []
    for _ in Y:
        hops = []
        for j in range(5):
            m = [1, 2, 4]
            diag = [(k, k + 1) if rng.randrange(2) else (k + 1, k) for k in (0, 1)]
            if j == 2:
                bridges.append(rng.choice(diag))
            for a, b in diag:
                m[a] |= 1 << b
            hops.append(tuple(m))
        links.append(tuple(hops))
    return Board(world, roles, tuple(links), tuple(bridges), lesson)


def mutate(board, seed):
    r = Random(seed)
    arm, col = r.randrange(2), r.randrange(6)
    a, b = r.sample(range(3), 2)
    rows = list(board.roles[arm][col])
    rows[a], rows[b] = rows[b], rows[a]
    roles = [list(v) for v in board.roles]
    roles[arm][col] = tuple(rows)
    return board._replace(roles=tuple(map(tuple, roles))), f"swap emblems {arm}/{col}/{a}-{b}"


def geometry(board):
    pts = [(x, y) for x in X + (NEST,) for arm in Y for y in arm]
    return (
        all(17 <= v <= 343 and abs(v - 180) >= 17 for p in pts for v in p)
        and all((x - u) ** 2 + (y - v) ** 2 >= 32**2 for (x, y), (u, v) in combinations(pts, 2))
        and all(
            len(set(col)) == 3 and set(col) <= set(range(4))
            for lane in board.roles
            for col in lane
        )
    )


def routes(b, i):
    for path in product(range(3), repeat=6):
        if all(b.links[i][j][a] >> v & 1 for j, (a, v) in enumerate(zip(path, path[1:]))):
            used = Counter(b.roles[i][c][v] for c, v in enumerate(path))
            if max(used.values()) <= QUOTA:
                yield path, tuple(used[k] for k in range(4))


def pool(b):
    """All balanced route pairs. Straight interleaving works even in world four."""
    right = defaultdict(list)
    for p, c in routes(b, 1):
        right[c].append(p)
    groups = defaultdict(list)
    for a, c in routes(b, 0):
        for d in (
            d
            for counts, paths in right.items()
            if all(u + v <= QUOTA for u, v in zip(counts, c))
            for d in paths
        ):
            star = (a[2] if b.world >= 1 else -1, d[2] if b.world >= 2 else -1)
            t = Target((a[-1], d[-1]), star)
            groups[t].append((a, d))
    return groups


def includes_all(b, p):
    return len({b.roles[i][j][r] for i, v in enumerate(p) for j, r in enumerate(v)}) == 4


def no_bridge(b, p):
    return all(p[i][2:4] != b.bridges[i] for i in range(2))


def coverage(t):
    return {(i, x) for i, x in enumerate(t.end + t.stars) if x >= 0}


def variety(ts):
    return len({t.end for t in ts}), len(set().union(*(coverage(t) for t in ts)))


def choose(groups, size, seed):
    rng = Random(seed)
    keys = list(groups)
    rng.shuffle(keys)
    desired = {
        (i, k) for i, v in enumerate(keys[0].end + keys[0].stars) if v >= 0 for k in range(3)
    }

    def extend(chosen, missing):
        if not missing:
            return chosen + [t for t in keys if t not in chosen][: size - len(chosen)]
        remaining = size - len(chosen)
        if remaining <= 0 or max(Counter(i for i, _ in missing).values()) > remaining:
            return None
        by_need = {m: [t for t in keys if m in coverage(t)] for m in sorted(missing)}
        needed = min(by_need, key=lambda m: len(by_need[m]))
        for t in sorted(by_need[needed], key=lambda t: -len(coverage(t) & missing)):
            result = extend(chosen + [t], missing - coverage(t))
            if result:
                return result

    ts = extend([], desired)
    if not ts or len(ts) != size:
        return None

    def quality(ts):
        return (
            variety(ts)[0],
            len({(a[0], d[0]) for t in ts for a, d in groups[t]}),
            min(len(groups[t]) for t in ts),
        )

    for i in range(size):
        alternatives = [ts[:i] + [t] + ts[i + 1 :] for t in keys if t not in ts]
        ts = max([ts] + [a for a in alternatives if variety(a)[1] == len(desired)], key=quality)
    assert len(set(ts)) == size and variety(ts)[1] == len(desired)
    return ts


def write_or_check(filename, content, check):
    """In check mode, compare canonical bytes without changing the working tree."""
    path = Path(filename)
    expected = content.encode("utf-8")
    if check:
        if path.read_bytes() != expected:
            raise ValueError(f"generated data differs: {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(expected)


def generate(*, check=False):
    boards = []
    missions = []
    lessons = []
    log = []
    seen = set()
    for i in range(8):
        w = i % 4
        size = [5, 5, 8, 8][w]
        valid = {}
        scores = {}
        for j in range(90):
            seed = 610000 + 100 * i + j
            base = seed - j % 3
            b = make(w, base, i >= 4)
            change = "root"
            if base != seed:
                b, change = mutate(b, seed)
            entry = dict(seed=seed, parent=base, change=change)
            log.append(entry)
            if b in seen or not geometry(b):
                entry["reject"] = "duplicate or unsafe"
                continue
            seen.add(b)
            all_groups = pool(b)
            counts = [
                Counter((p[-1], p[2] if w > arm else -1) for p, _ in routes(b, arm))
                for arm in (0, 1)
            ]

            def density(t, p):
                return len(p) / (counts[0][t.end[0], t.stars[0]] * counts[1][t.end[1], t.stars[1]])

            groups = {
                t: p
                for t, p in all_groups.items()
                if len(p) >= 2
                and (w != 2 or density(t, p) >= 0.36)
                and any(no_bridge(b, v) for v in p)
                and all(includes_all(b, v) for v in p)
            }
            entry.update(total=len(all_groups), eligible=len(groups))
            if not groups or (i < 4 and len(groups) < size):
                entry["reject"] = "no alternative"
                continue
            ts = (
                choose(groups, size, seed)
                if i < 4
                else [max(groups, key=lambda t: len(groups[t]))]
            )
            if not ts:
                entry["reject"] = "coverage"
                continue
            values = (
                variety(ts)[0],
                min(len(groups[t]) for t in ts),
                sum(any(not no_bridge(b, a) for a in groups[t]) for t in ts),
                len({p[0] for t in ts for pair in groups[t] for p in pair}),
            )
            scores[seed] = values
            entry.update(scores=values, missions=ts)
            valid[seed] = (b, ts)
        if not scores:
            raise ValueError(("no eligible boards", i))
        front = frontier(scores)
        winner = max(front, key=lambda s: (scores[s][0], scores[s][2], scores[s][1], -s))
        for e in log[-90:]:
            e["pareto"] = e["seed"] in front
            e["selected"] = e["seed"] == winner
        b, ts = valid[winner]
        boards.append(b)
        if i < 4:
            missions.extend((w, t) for t in ts)
        else:
            lessons.extend(ts)
    write_or_check("reports/candidates.json", json.dumps(log, indent=1) + "\n", check)
    write_or_check(
        "spec/garden.json",
        json.dumps(
            dict(version=1, boards=boards, missions=missions, lessons=lessons),
            separators=(",", ":"),
        )
        + "\n",
        check,
    )
