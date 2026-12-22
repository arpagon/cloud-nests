"""Actions are atomic; independent proposals commute only if still legal on recheck."""

from functools import lru_cache
from .schema import Action, State, QUOTA


def initial(setup, seed=0):
    if not (2 <= setup.n <= 4 and 0 <= setup.rotation < setup.n):
        raise ValueError("unsupported deal")
    return State(setup)


def owner(cfg, role):
    return (role + cfg.rotation) % cfg.n


def stock(board, paths):
    counts = [QUOTA] * 4
    for arm, p in enumerate(paths):
        for c, r in enumerate(p):
            counts[board.roles[arm][c][r]] -= 1
    return counts


def transition(paths, a):
    p = paths[a.arm]
    v = p[:-1] if a.row < 0 else (*p, a.row)
    return (paths[0], v) if a.arm else (v, paths[1])


def outcome(s):
    return "completed" if all(len(p) == 6 for p in s.paths) else None


def options(board, target, bridge, paths):
    """Independent of seats; terminal states have no successors."""
    if len(paths[0]) + len(paths[1]) == 12:
        return ()
    available = stock(board, paths)
    actions = []
    for arm, p in enumerate(paths):
        c = len(p)
        delta = c - len(paths[1 - arm])
        role = board.roles[arm]
        if c and (board.world != 3 or delta >= 0):
            actions.append(Action(arm, -1, role[c - 1][p[-1]]))
        if c == 6 or (board.world == 3 and delta > 0):
            continue
        mask = 7 if not c else board.links[arm][c - 1][p[-1]]
        if c == 3 and not bridge and p[-1] == board.bridges[arm][0]:
            mask &= ~(1 << board.bridges[arm][1])
        req = target.end[arm] if c == 5 else target.stars[arm] if c == 2 else -1
        for r in range(3):
            k = role[c][r]
            if mask >> r & 1 and (req < 0 or req == r) and available[k]:
                actions.append(Action(arm, r, k))
    return tuple(actions)


@lru_cache(50000)
def choices(s):
    cfg = s.setup
    return options(cfg.board, cfg.target, cfg.bridge, s.paths)


def legal(s, seat):
    return tuple(a for a in choices(s) if owner(s.setup, a.role) == seat)


def observe(s, seat):
    if not 0 <= seat < s.setup.n:
        raise ValueError("invalid seat")
    # Every board component is public; never expose other memories, bids, RNG or distances.
    return s, legal(s, seat)


def resolve(s, proposals, invite=0):
    """For a contested claim, take the first *agreed* action in invitation order.
    The caller may submit a subset or none. Re-observe before a second placement."""
    for offset in range(s.setup.n):
        seat = (invite + offset) % s.setup.n
        a = proposals.get(seat)
        if a is not None and a in legal(s, seat):
            return seat, a
    return None


def step(s, action):
    if action not in choices(s):
        raise ValueError("illegal or stale action")
    return State(s.setup, transition(s.paths, action))
