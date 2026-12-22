"""Local decision policies. Inspect public lanes only; no distance table, witnesses or RNG."""

from typing import NamedTuple
from functools import lru_cache
from .engine import stock, transition, options


class Policy(NamedTuple):
    attention: float
    delay: float
    depth: int
    slip: float
    memory: int
    ask: float
    offer: float
    accept: float


P = {
    "explorer": Policy(0.95, 1.2, 2, 0.07, 14, 0.08, 0.15, 0.60),
    "impulsive": Policy(0.93, 0.62, 1, 0.17, 4, 0.04, 0.40, 0.35),
    "beginner": Policy(0.93, 1.65, 1, 0.12, 5, 0.30, 0.05, 0.85),
    "analytical": Policy(0.97, 1.4, 5, 0.02, 36, 0.04, 0.22, 0.65),
    "cooperative": Policy(0.99, 1.15, 3, 0.03, 24, 0.12, 0.68, 0.80),
    "dominant": Policy(0.98, 0.70, 3, 0.06, 12, 0.01, 0.95, 0.26),
    "distracted": Policy(0.64, 1.8, 1, 0.19, 3, 0.14, 0.04, 0.67),
    "expert": Policy(0.99, 0.93, 6, 0.01, 40, 0.03, 0.45, 0.65),
}
TEAMS = {
    "support": ("cooperative", "analytical", "explorer", "beginner"),
    "uneven": ("dominant", "distracted", "impulsive", "expert"),
    "novice": ("beginner", "impulsive", "beginner", "explorer"),
}


@lru_cache(100000)
def grow(board, target, bridge, p):
    return tuple(transition(p, a) for a in options(board, target, bridge, p) if a.row >= 0)


@lru_cache(150000)
def window(board, target, bridge, p, depth):
    """Can a series of fresh placements fill a short planning window?"""
    if not depth or sum(map(len, p)) == 12:
        return True
    return any(window(board, target, bridge, t, depth - 1) for t in grow(board, target, bridge, p))


@lru_cache(60000)
def visible(board, target, bridge, p):
    # Reserve forced end/flower emblems and check that the next fixed spot on each
    # arm is still connected. Does NOT check joint route or consult solution guides.
    stock_now = stock(board, p)
    left = stock_now.copy()
    for arm, tip in enumerate(p):
        rows = (1 << tip[-1]) if tip else 7
        for c in range(len(tip), 6):
            if c:
                joined = 0
                for r in range(3):
                    if rows >> r & 1:
                        mask = board.links[arm][c - 1][r]
                        if c == 3 and not bridge and board.bridges[arm][0] == r:
                            mask &= ~(1 << board.bridges[arm][1])
                        joined |= mask
                rows = joined
            for row, k in enumerate(board.roles[arm][c]):
                if not stock_now[k]:
                    rows &= ~(1 << row)
            req = target.end[arm] if c == 5 else target.stars[arm] if c == 2 else -1
            if req >= 0:
                if not rows >> req & 1:
                    return False
                rows = 1 << req
                left[board.roles[arm][c][req]] -= 1
    return min(left) >= 0


def propose(view, policy, recent, randoms, exposure, mode):
    s, legal = view
    attention, latency, error, choice, ask, offer, accept = randoms
    if not legal or attention > policy.attention:
        return None
    cfg = s.setup
    params = cfg.board, cfg.target, cfg.bridge
    depth = {"short": 1, "long": 7}.get(mode, policy.depth + exposure)
    slip = error < policy.slip * (1.6 if mode == "noisy" else 1) / (1 + exposure)
    memory = recent[-policy.memory :]
    best = -100
    options_ = []
    for a in legal:
        p = transition(s.paths, a)
        if a.row >= 0:
            score = 5 if visible(*params, p) and window(*params, p, depth - 1) else -3
            if p in memory:
                score -= 9
        else:
            score = 0 if p in memory else 1
            if any(
                t not in memory and t != s.paths and visible(*params, t) for t in grow(*params, p)
            ):
                score += 1.5
        if slip:
            score = 2 if a.row >= 0 else -1
        if score > best:
            options_ = []
            best = score
        if score == best:
            options_.append(a)
    act = options_[int(len(options_) * choice)]
    delay = round(128 * policy.delay * (0.75 + latency * 0.5)) / 128
    return (act, best, delay, ask < policy.ask, offer < policy.offer, accept < policy.accept)
