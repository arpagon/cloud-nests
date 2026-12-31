"""Versioned, open-information game definitions. A route is a tuple of row indices."""

from typing import NamedTuple
from pathlib import Path
import json
from functools import cache

X = (48, 99, 150, 210, 255, 300)
Y = ((43, 90, 137), (223, 270, 317))
NEST = 339
QUOTA = 4


class Board(NamedTuple):
    world: int
    roles: tuple  # [arm][column][row]
    links: tuple  # [arm][column][source] bitmask to next column
    bridges: tuple  # [arm] pair of rows crossing center
    lesson: bool = False


class Target(NamedTuple):
    end: tuple
    stars: tuple  # -1 means free at column index 2


class Setup(NamedTuple):
    board: Board
    target: Target
    n: int
    rotation: int = 0
    bridge: bool = True


class Action(NamedTuple):
    arm: int
    row: int  # -1 prunes
    role: int


class State(NamedTuple):
    setup: Setup
    paths: tuple = ((), ())


def as_tuple(x):
    return tuple(map(as_tuple, x)) if isinstance(x, list) else x


@cache
def catalog():
    data = json.loads(Path("spec/garden.json").read_text(encoding="utf-8"))
    if data["version"] != 1:
        raise ValueError("unknown edition")
    return (
        [Board(*as_tuple(b)) for b in data["boards"]],
        [(w, Target(*as_tuple(t))) for w, t in data["missions"]],
        [Target(*as_tuple(t)) for t in data["lessons"]],
    )


def setup(m, n=4, r=0, bridge=True):
    b, ms, ls = catalog()
    if not 0 <= m < len(ms) + len(ls):
        raise ValueError("unknown mission")
    w, t = ms[m] if m < len(ms) else (m - len(ms) + 4, ls[m - len(ms)])
    return Setup(b[w], t, n, r, bridge)
