"""Blocked, paired virtual tables. No inference about real feelings or elapsed minutes."""

from functools import lru_cache
from random import Random
from pathlib import Path
import json
import csv
import time
import os
from concurrent.futures import ProcessPoolExecutor
from .schema import setup
from .engine import initial, choices, options, observe, step, owner, outcome, transition
from .agents import P, TEAMS, propose, visible
from .trace import encode, measure, controls

ARMS = ("base", "open", "advice", "closed", "timed", "fast")
MODES = ("short", "long", "noisy", "lottery", "strict")
REPS = {"verify": 1, "explore": 2, "main": 24, "sensitivity": 4}
FIELDS = "stage scenario rep n team board mission rotation variant seed end win noexec noidea gap unrecovered stall route steps duration seat0 seat1 seat2 seat3 idea0 idea1 idea2 idea3".split()
MAX = 144


@lru_cache(100000)
def useful(b, t, bridge, p, actions, h):
    # Milestones are columns 3 and 6, not every legal placement.
    def advances(q, left):
        for a in options(b, t, bridge, q):
            if a.row < 0:
                continue
            v = transition(q, a)
            if visible(b, t, bridge, v) and (
                len(v[a.arm]) in (3, 6) or (left > 1 and advances(v, left - 1))
            ):
                return True
        return False

    now = set()
    later = set()
    for a in actions:
        if a.row < 0:
            continue
        v = transition(p, a)
        if not visible(b, t, bridge, v):
            continue
        if len(v[a.arm]) in (3, 6):
            now.add(a.role)
            later.add(a.role)
        elif advances(v, h - 1):
            later.add(a.role)
    now, later = tuple(sorted(now)), tuple(sorted(later))
    return now, later


def finish(s, stopped=False, lost=False, cut=False):
    if outcome(s):
        return "completed"
    if stopped:
        return "stopped"
    if lost:
        return "loss"
    if not choices(s):
        return "deadlock"
    return "cutoff" if cut else None


def now_or_next(s, moves, history):
    cfg = s.setup
    return any(
        a.row >= 0
        and (p := transition(s.paths, a)) not in history[-4:]
        and visible(cfg.board, cfg.target, cfg.bridge, p)
        for a in moves
    )


def run_one(stage, m, n, team, rep, rot, arm, mode="", record=False):
    block = {"verify": 1, "explore": 2, "main": 3, "sensitivity": 3}[stage]
    scenario = (((block * 30 + m) * 5 + n) * 3 + list(TEAMS).index(team)) * 100 + rep
    seed = scenario * 10 + rot
    cfg = setup(m, n, rot, arm != "closed")
    name = f"{mode}:{arm}" if mode else arm
    meta = dict(
        stage=stage,
        scenario=scenario,
        rep=rep,
        n=n,
        team=team,
        board=cfg.board.world,
        mission=m,
        rotation=rot,
        variant=name,
        seed=seed,
    )
    players = [P[TEAMS[team][(i + rep) % 4]] for i in range(n)]
    streams = [Random(seed * 1000 + i) for i in range(n * 7 + 1)]
    s = initial(cfg)
    actors = [0] * n
    accepted = [0] * n
    clocks = [0] * n
    clock = gap = stalled = last = penalties = best = 0
    invite = rep % n
    history = []
    events = []
    incidents = []
    restore = None
    depth = {"short": 2, "long": 6}.get(mode, 3)
    passed = False
    for tick in range(MAX):
        moves = choices(s)
        now, within = useful(cfg.board, cfg.target, cfg.bridge, s.paths, moves, depth)
        bids = {}
        for i, policy in enumerate(players):
            rnd = [streams[i * 7 + j].random() for j in range(7)]
            bid = propose(observe(s, i), policy, history, rnd, rep % 2, mode)
            if bid:
                bids[i] = bid
        tie = streams[-1].random()
        picked = None
        if bids:
            # Decline low-quality offers when another player identifies a better public move.
            high = max(b[1] for b in bids.values())
            contenders = [i for i, b in bids.items() if b[1] == high]
            # Pause a contested prune for one invitation when a fresh growing option is visible.
            if (
                arm != "fast"
                and high < 3
                and (tick == 0 or not passed)
                and now_or_next(s, moves, history)
            ):
                pass
            elif mode == "lottery":
                picked = contenders[int(tie * len(contenders))]
            elif arm == "fast":
                picked = min(bids, key=lambda i: (bids[i][2], (i - int(tie * n)) % n))
            elif arm == "open":
                picked = min(contenders, key=lambda i: (bids[i][2], (i - int(tie * n)) % n))
            else:
                picked = min(contenders, key=lambda i: (i - invite) % n)
        passed = picked is None
        penalty = arm == "timed" and clock >= 18 * (penalties + 1)
        act = actor = origin = None
        dt = 1
        help_type = "none"
        if penalty:
            penalties += 1
            prunes = [a for a in moves if a.row < 0]
            if prunes:
                act = prunes[int(tie * len(prunes))]
                actor = owner(cfg, act.role)
        elif picked is not None:
            actor = origin = picked
            act, _, dt, ask, _, accept = bids[picked]
            helpers = [j for j, v in bids.items() if j != picked and v[4]]
            if helpers and accept and (ask or arm == "advice"):
                origin = helpers[int(tie * len(helpers))]
                help_type = "requested" if ask else "unsolicited"
            invite = (actor + 1) % n
        if record:
            ideas = [(i, i == origin and origin == actor, "none") for i in bids]
            if origin is not None and origin != actor:
                ideas.append((origin, True, help_type))
            events.append(
                dict(
                    time=clock,
                    dt=dt,
                    paths=s.paths,
                    now=now,
                    within=within,
                    actor=actor,
                    action=act,
                    ideas=ideas,
                    penalty=penalty,
                    bids=bids,
                    alternatives=moves,
                    invite_next=invite,
                )
            )
        clock += dt
        stalled = max(stalled, clock - last)
        active = {owner(cfg, r) for r in within}
        for i in range(n):
            clocks[i] = 0 if i in active else clocks[i] + dt
        gap = max(gap, max(clocks))
        if actor is not None:
            history.append(s.paths)
            actors[actor] += 1
            if origin is not None and (mode != "strict" or (origin == actor and act.row >= 0)):
                accepted[origin] += 1
            if act.row < 0 and restore is None:
                restore = sum(map(len, s.paths))
                incidents.append({"task": "length", "start": clock})
            if act.row >= 0 and sum(map(len, s.paths)) + 1 > best:
                last = clock
                best = sum(map(len, s.paths)) + 1
            s = step(s, act)
            if restore is not None and sum(map(len, s.paths)) >= restore:
                incidents[-1]["restored"] = clock
                restore = None
        if outcome(s):
            break
    end = finish(s, cut=True)
    assert end != "deadlock"
    route = "-".join("".join(map(str, p)) for p in s.paths) if end == "completed" else ""
    flag = any("restored" not in v or v["restored"] - v["start"] > 6 for v in incidents)
    row = dict(
        **meta,
        end=end,
        win=int(end == "completed"),
        noexec=int(not min(actors)),
        noidea=int(not min(accepted)),
        gap=gap,
        unrecovered=int(flag),
        stall=int(stalled >= 12),
        route=route,
        steps=tick + 1,
        duration=clock,
    )
    for i in range(n):
        row[f"seat{i}"] = actors[i]
        row[f"idea{i}"] = accepted[i]
    return row, encode(cfg, meta, events, end, penalties, incidents, depth) if record else None


def jobs(stage):
    for m in range(26):
        for n in (2, 3, 4):
            for team in TEAMS:
                if stage == "verify" and (m + n + list(TEAMS).index(team)) % 4:
                    continue
                for rep in range(REPS[stage]):
                    yield stage, m, n, team, rep


def block(job):
    stage, m, n, team, rep = job
    modes = MODES if stage == "sensitivity" else ("",)
    return [run_one(*job, rot, arm, mode)[0] for rot in range(n) for mode in modes for arm in ARMS]


def run(stage, root=".cache"):
    if stage not in REPS:
        raise ValueError("unknown stage")
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    if stage == "verify":
        controls()
        for arm in ARMS:
            _, tr = run_one("verify", 8, 4, "uneven", 0, 1, arm, record=True)
            measure(tr)
            (root / f"example-{arm}.json").write_text(json.dumps(tr))
    start = time.monotonic()
    total = 0
    with (
        (root / f"{stage}.csv").open("w") as f,
        ProcessPoolExecutor(max_workers=int(os.getenv("COOP_WORKERS", "8"))) as pool,
    ):
        out = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        out.writeheader()
        for rows in pool.map(block, jobs(stage), chunksize=4):
            out.writerows(rows)
            total += len(rows)
    print(stage, total, round(time.monotonic() - start, 2), "seconds")
