"""Translate a detailed run into the sibling research project's v0.1 stream."""

import json
import subprocess
import sys
from pathlib import Path


def measure(trace):
    data = subprocess.check_output(
        [sys.executable, "research/metrics.py"], input=json.dumps(trace), text=True
    )
    return json.loads(data)


def controls():
    d = Path("research")
    out = subprocess.check_output([sys.executable, "matched.py"], cwd=d)
    assert out == (d / "reports/matched-controls.json").read_bytes()


def encode(cfg, meta, steps, end, penalties, incidents, depth):
    seats = [str(i) for i in range(cfg.n)]
    rights = {i: [str(k) for k in range(4) if (k + cfg.rotation) % cfg.n == int(i)] for i in seats}
    intervals = []
    proposals = []

    def tokens(roles):
        return {
            i: [v for v in vs if int(v) in roles]
            for i, vs in rights.items()
            if any(int(v) in roles for v in vs)
        }

    for ix, e in enumerate(steps):
        row = dict(dt=e["dt"], now=tokens(e["now"]), within=tokens(e["within"]))
        if e["actor"] is not None:
            row.update(by=str(e["actor"]), move=str(e["action"].role))
            if e["action"].row >= 0:
                row["progress"] = {"auto": False}
        intervals.append(row)
        for k, (origin, adopted, help_type) in enumerate(e["ideas"]):
            proposals.append(
                dict(
                    id=f"{ix}-{k}",
                    origin=None if origin is None else str(origin),
                    adopted=adopted,
                    help=help_type,
                )
            )
    result = dict(
        source="synthetic",
        end=end,
        timed=meta["variant"].endswith("timed"),
        horizon=depth,
        recovery_cap_s=6,
        seats=seats,
        rights=rights,
        condition=meta,
        intervals=intervals,
        proposals=proposals,
        setbacks=incidents,
        events=steps,
    )
    if result["timed"]:
        result["clock"] = dict(
            decisions=[[18 - e["time"] % 18, 18] for e in steps], flips=0, penalties=penalties
        )
    return result
