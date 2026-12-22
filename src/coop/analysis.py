"""Paired, rotation-balanced simulation screen. See reports/protocol.md."""

import csv
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np

from .select import frontier

PRIMARY = {
    "open": ("noidea", 0.05),
    "advice": ("noidea", 0.05),
    "closed": ("stall", 0.03),
    "timed": ("unrecovered", 0.05),
    "fast": ("noidea", 0.05),
}
ARMS = ("base", *PRIMARY)
CHECKS = ("short", "long", "noisy", "lottery", "strict")
GROUPS = tuple(product((2, 3, 4), ("support", "uneven", "novice")))
BOARDS = (5, 5, 8, 8)
REPS = {"explore": 2, "main": 24, "sensitivity": 4}
DRAWS, SEED, TARGET = 2000, 54021, 0.02
BINARY = ("win", "noexec", "noidea", "unrecovered", "stall")
METRICS = (*BINARY, "gap")
ENDS = ("completed", "cutoff", "loss", "stopped", "deadlock")
LIMITS = {"noexec": 0.10, "noidea": 0.35, "stall": 0.20, "unrecovered": 0.25, "cutoff": 0.02}


@dataclass
class Pool:
    stage: str
    # Cell, replicate, arm, metric. Each entry already averages the n rotations.
    x: np.ndarray
    ends: np.ndarray
    censored_ones: np.ndarray
    seats: np.ndarray
    routes: dict
    boards: dict
    scenarios: dict
    seeds: dict

    def audit(self):
        slots = len(self.seeds)
        rows = slots * self.x.shape[2]
        return (
            f"{self.stage}: {rows:,} rows, {len(self.scenarios):,} blocks, "
            f"{slots:,} rotation slots, {len(set(self.seeds.values())):,} distinct seeds"
        )


def _read(stage):
    """Fail closed: no reduced denominators for missing or partially paired blocks."""
    reps = REPS[stage]
    names = [f"{p}:{a}" for p in CHECKS for a in ARMS] if stage == "sensitivity" else ARMS
    arms = {a: i for i, a in enumerate(names)}
    grid = ((n, t, m) for n, t in GROUPS for m in range(sum(BOARDS)))
    cells = {cell: i for i, cell in enumerate(grid)}
    shape = len(cells), reps, len(arms)
    x = np.zeros((*shape, len(METRICS)))
    counts = (len(cells), len(arms))
    ends = np.zeros((*counts, len(ENDS)), dtype=int)
    censored = np.zeros((*counts, len(BINARY)), dtype=int)
    seats = np.zeros((*counts, 4, 4), dtype=int)
    routes = defaultdict(Counter)
    boards, scenarios, seeds = {}, {}, {}
    owners, seen = {}, set()
    path = Path(".cache") / f"{stage}.csv"
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            try:
                if None in r or None in r.values():
                    raise ValueError("malformed CSV row")
                n, m, b, j, rot = (int(r[k]) for k in ("n", "mission", "board", "rep", "rotation"))
                c, a = cells[n, r["team"], m], arms[r["variant"]]
                block, slot = (c, j), (c, j, rot)
                if r["stage"] != stage or not (0 <= rot < n and 0 <= j < reps):
                    raise ValueError("invalid stage, rotation or replicate")
                if (slot, a) in seen:
                    raise ValueError("duplicate arm in rotation")
                seen.add((slot, a))
                if boards.setdefault(m, b) != b:
                    raise ValueError("inconsistent mission board")
                sid, seed = r["scenario"], r["seed"]
                if not sid or scenarios.setdefault(block, sid) != sid:
                    raise ValueError("scenario mismatch")
                if (
                    not seed
                    or seeds.setdefault(slot, seed) != seed
                    or owners.setdefault(seed, block) != block
                ):
                    raise ValueError("mismatched or reused seed")

                end = r["end"]
                flags = [int(r[k]) for k in BINARY]
                if not set(flags) <= {0, 1} or flags[0] != (end == "completed"):
                    raise ValueError("invalid flags or completion")
                gap, duration = float(r["gap"]), float(r["duration"])
                if not (0 <= gap < math.inf and 0 <= duration < math.inf and int(r["steps"]) >= 0):
                    raise ValueError("invalid observation")
                for i, key in enumerate(("seat", "idea")):
                    vals = [int(r[f"{key}{k}"]) for k in range(n)]
                    if min(vals) < 0 or flags[i + 1] != (0 in vals):
                        raise ValueError(f"inconsistent {key} counts")
                    if any(r[f"{key}{k}"] != "" for k in range(n, 4)):
                        raise ValueError("unexpected inactive seat")
                    if stage == "main":
                        for k, v in enumerate(vals):
                            seats[c, a, k, i] += v
                            seats[c, a, k, i + 2] += v == 0
                x[c, j, a] += (*flags, gap)
                ends[c, a, ENDS.index(end)] += 1
                if end == "cutoff":
                    censored[c, a] += flags
                if end == "completed" and r["route"]:
                    routes[c, a][r["route"]] += 1
            except (ValueError, KeyError, TypeError) as exc:
                raise ValueError(f"{path}:{reader.line_num}: {exc}") from exc
    rotations = np.array([n for n, _, _ in cells])
    missing = int(rotations.sum()) * reps * len(arms) - len(seen)
    if missing:
        raise ValueError(f"{stage}: missing {missing} rows from required grid")
    if Counter(boards.values()) != dict(enumerate(BOARDS)):
        raise ValueError("invalid board allocation")
    if len(set(scenarios.values())) != len(scenarios):
        raise ValueError("scenario reused across independent blocks")
    x /= rotations[:, None, None, None]
    return Pool(stage, x, ends, censored, seats, routes, boards, scenarios, seeds)


def _primary(x):
    return np.stack(
        [
            x[:, :, i, METRICS.index(k)] - x[:, :, 0, METRICS.index(k)]
            for i, (k, _) in enumerate(PRIMARY.values(), 1)
        ],
        axis=-1,
    )


def _plan(pool):
    d = _primary(pool.x)
    cells, _, arms = d.shape
    raw = d.reshape(-1, arms).std(axis=0, ddof=1)
    within = np.sqrt(d.var(axis=1, ddof=1).mean(axis=0))
    required = np.ceil((1.96 * np.stack([raw, within]) / TARGET) ** 2).astype(int)
    sets = math.ceil(int(required.max()) / cells)
    sessions = sum(n for n, _ in GROUPS) * sum(BOARDS) * len(ARMS)
    planned = REPS["main"]
    projected = 1.96 * max(raw.max(), within.max()) / math.sqrt(cells * planned)
    lines = [
        f"{pool.audit()}. Paired rotation means; target ±{TARGET:.2f}.",
        "",
        "| Alternative | Risk | SD pooled | SD within | Blocks pooled | Blocks within |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for i, (arm, (risk, _)) in enumerate(PRIMARY.items()):
        lines.append(
            f"| {arm} | {risk} | {raw[i]:.5f} | {within[i]:.5f} | "
            f"{required[0, i]} | {required[1, i]} |"
        )
    lines += [
        "",
        f"Largest planning estimate rounded to {sets} sets of {cells} blocks "
        f"({sets * sessions:,} sessions). Fixed allocation: {planned} sets, "
        f"{cells * planned:,} blocks, {sessions * planned:,} sessions; worst projected "
        f"half-width {projected:.4f} ({'shortfall' if sets > planned else 'within target'}). "
        "Two pilot replicates per cell; allow for noisy or zero SD and balanced halves. "
        "No precision guarantee or data-dependent extension.",
    ]
    return "\n".join(lines)


def pilot():
    """Return Markdown for the freeze without opening main or sensitivity files."""
    return _plan(_read("explore"))


def _bootstrap(d, seed):
    """Return overall and group draws using shared multinomial replicate weights."""
    rng = np.random.Generator(np.random.PCG64(seed))
    m, reps = sum(BOARDS), d.shape[1]
    out = np.empty((len(GROUPS), DRAWS, *d.shape[2:]))
    for i, group in enumerate(np.split(d, len(GROUPS))):
        weights = rng.multinomial(reps, np.full(reps, 1 / reps), size=(DRAWS, m))
        # Contract mission and replicate axes, leaving the paired columns together.
        out[i] = np.einsum("bmr,mr...->b...", weights.astype(float), group) / (m * reps)
    return out.mean(axis=0), out


def _bounds(draws):
    return np.quantile(draws, [0.025, 0.975], axis=0).round(12)


def _mean(d):
    # Rotation thirds can otherwise turn exact ties into sign flips or dominance.
    return d.mean(axis=(0, 1)).round(12)


def _checks(main, sensitivity):
    reps = REPS["sensitivity"]
    matched = _primary(main.x[:, :reps])
    variants = [_primary(x) for x in np.split(sensitivity.x, len(CHECKS), axis=2)]
    d = np.stack([matched, *variants], axis=2)
    means = _mean(d)
    draws, _ = _bootstrap(d, SEED + 1)
    low, high = _bounds(draws)
    shift_low, shift_high = _bounds(draws - draws[:, :1])
    for j, label in enumerate(CHECKS, 1):
        for k, (arm, (metric, _)) in enumerate(PRIMARY.items()):
            ref, alt = means[0, k], means[j, k]
            yield dict(
                check=label,
                arm=arm,
                metric=metric,
                blocks=d.shape[0] * reps,
                matched=ref,
                matched_lo=low[0, k],
                matched_hi=high[0, k],
                perturbed=alt,
                lo=low[j, k],
                hi=high[j, k],
                shift=alt - ref,
                shift_lo=shift_low[j, k],
                shift_hi=shift_high[j, k],
                reversal=ref * alt < 0,
            )


def _groups():
    m = sum(BOARDS)
    yield "all", slice(None)
    for i, (n, t) in enumerate(GROUPS):
        yield f"{n}/{t}", slice(i * m, (i + 1) * m)


def _effects(pool, checks):
    delta = pool.x[:, :, 1:] - pool.x[:, :, :1]
    draws, group_draws = _bootstrap(delta, SEED)
    cutoffs = pool.ends[:, :, ENDS.index("cutoff")]
    totals = pool.ends.sum(axis=2)[:, :, None]
    lower = pool.x.mean(axis=1)[:, :, : len(BINARY)] - pool.censored_ones / totals
    upper = lower + cutoffs[:, :, None] / totals
    for g, (label, s) in enumerate(_groups()):
        low, high = _bounds(draws if not g else group_draws[g - 1])
        d = delta[s]
        avg = _mean(d)
        first, last = map(_mean, np.split(d, 2, axis=1))
        worst, best = lower[s].mean(axis=0), upper[s].mean(axis=0)
        for j, (arm, (risk, margin)) in enumerate(PRIMARY.items()):
            for k, metric in enumerate(METRICS):
                lo, hi = low[j, k], high[j, k]
                width = round((hi - lo) / 2, 13)
                flip = first[j, k] * last[j, k] < 0
                c_lo = c_hi = ""
                if metric in BINARY:
                    c_lo = round(worst[j + 1, k] - best[0, k], 12)
                    c_hi = round(best[j + 1, k] - worst[0, k], 12)
                status = reversals = ""
                if not g and risk == metric:
                    reversals = ";".join(
                        r["check"] for r in checks if r["arm"] == arm and r["reversal"]
                    )
                    status = "unresolved"
                    if not flip and not reversals and width <= TARGET:
                        if min(lo, c_lo) > margin:
                            status = "alternative fails"
                        elif max(hi, c_hi) < -margin:
                            status = "opposite"
                yield dict(
                    group=label,
                    arm=arm,
                    metric=metric,
                    blocks=d.shape[0] * d.shape[1],
                    delta=avg[j, k],
                    lo=lo,
                    hi=hi,
                    half_width=width,
                    cutoff_lo=c_lo,
                    cutoff_hi=c_hi,
                    first=first[j, k],
                    second=last[j, k],
                    half_reversal=flip,
                    sensitivity_reversals=reversals,
                    margin=margin if metric == risk else "",
                    result=status,
                )


def _outcomes(pool):
    for group, s in _groups():
        cells = range(*s.indices(len(pool.x)))
        for a, arm in enumerate(ARMS):
            ends = pool.ends[s, a]
            routes, diversity = 0, []
            for c in cells:
                counter = pool.routes.get((c, a), Counter())
                total = counter.total()
                routes += total
                if total >= 2:
                    diversity.append(1 - sum(v * v for v in counter.values()) / total**2)
            yield dict(
                group=group,
                arm=arm,
                sessions=ends.sum(),
                **dict(zip(ENDS, ends.sum(axis=0))),
                **dict(zip(METRICS, _mean(pool.x[s, :, a]))),
                cutoff_rate=round((ends[:, 1] / ends.sum(axis=1)).mean(), 12),
                labeled_wins=routes,
                diversity_cells=len(diversity),
                cells=len(cells),
                diversity=np.mean(diversity) if diversity else "",
            )


def _seats(pool):
    for (group, s), (n, _) in zip(list(_groups())[1:], GROUPS, strict=True):
        for a, arm in enumerate(ARMS):
            sessions = pool.ends[s, a].sum()
            counts = pool.seats[s, a, :n]
            means = counts.sum(axis=0) / sessions
            for i, (execs, ideas, noexec, noidea) in enumerate(means):
                yield dict(
                    group=group,
                    arm=arm,
                    seat=i,
                    sessions=sessions,
                    executions=execs,
                    ideas=ideas,
                    noexec=noexec,
                    noidea=noidea,
                    worst_exec=noexec == means[:, 2].max(),
                    worst_idea=noidea == means[:, 3].max(),
                    cells_zero_exec=np.count_nonzero(counts[:, i, 0] == 0),
                    cells_zero_idea=np.count_nonzero(counts[:, i, 1] == 0),
                )


def _decisions(outcomes, seats):
    eligible, rows = {}, []
    for arm in ARMS:
        groups = [r for r in outcomes if r["arm"] == arm and r["group"] != "all"]
        people = [r for r in seats if r["arm"] == arm]
        worst = {k: (min if k == "win" else max)(r[k] for r in groups) for k in METRICS}
        worst["cutoff"] = max(r["cutoff_rate"] for r in groups)
        reasons = [k for k, limit in LIMITS.items() if worst[k] > limit]
        if worst["win"] < 0.85:
            reasons.append("win")
        if any(r["deadlock"] for r in groups):
            reasons.append("deadlock")
        if any(r["cells_zero_exec"] or r["cells_zero_idea"] for r in people):
            reasons.append("systematic exclusion")
        for k, limit in [("noexec", 0.05), ("noidea", 0.20)]:
            worst[f"seat_{k}"] = max(r[k] for r in people)
            if worst[f"seat_{k}"] > limit:
                reasons.append(f"seat_{k}")
        if arm == "fast":
            reasons.append("diagnostic")
        if not reasons:
            eligible[arm] = [worst[k] if k == "win" else -worst[k] for k in METRICS]
        rows.append(dict(arm=arm, eligible=not reasons, reasons=";".join(reasons), **worst))
    front = frontier(eligible)
    return [dict(r, frontier=r["arm"] in front) for r in rows]


def _write(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.8g}" if isinstance(v, float) else v for k, v in row.items()})


def compare():
    """Validate the three fixed grids, then write compact reports. Return Markdown."""
    explore, main, sens = (_read(stage) for stage in ("explore", "main", "sensitivity"))
    if not explore.boards == main.boards == sens.boards:
        raise ValueError("mission board changed between stages")
    if set(explore.seeds.values()).intersection(main.seeds.values()):
        raise ValueError("exploration seed reused in main")
    if any(main.scenarios[k] != v for k, v in sens.scenarios.items()) or any(
        main.seeds[k] != v for k, v in sens.seeds.items()
    ):
        raise ValueError("sensitivity not matched to main")
    checks = list(_checks(main, sens))
    effects = list(_effects(main, checks))
    outcomes, seats = list(_outcomes(main)), list(_seats(main))
    decisions = _decisions(outcomes, seats)
    reports = Path("reports")
    reports.mkdir(exist_ok=True)
    for name, rows in [
        ("effects", effects),
        ("checks", checks),
        ("outcomes", outcomes),
        ("seats", seats),
        ("decisions", decisions),
    ]:
        _write(reports / f"{name}.csv", rows)
    front = ", ".join(r["arm"] for r in decisions if r["frontier"])
    summary = [
        "# Selected-design simulation",
        "",
        _plan(explore),
        "",
        main.audit(),
        "",
        sens.audit(),
        "",
        "No missing cells or cross-block seed reuse. Sensitivity repeats "
        f"the first {REPS['sensitivity']} main blocks per cell; rotations and arms are not independent.",
        "",
        "## Alternative − base (percentage points)",
        "",
        "| Arm | Risk | Δ [95%] | Half-width | Half flip | Sensitivity flips | Result |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for r in effects:
        if r["result"]:
            summary.append(
                f"| {r['arm']} | {r['metric']} | {100 * r['delta']:.2f} "
                f"[{100 * r['lo']:.2f}, {100 * r['hi']:.2f}] | {100 * r['half_width']:.2f} "
                f"| {r['half_reversal']} | {r['sensitivity_reversals'] or '—'} | {r['result']} |"
            )
    summary += [
        "",
        "## Main screens",
        "",
        "Worst group and seat can differ by column. Rates in percent.",
        "",
        "| Arm | Min win | Max no exec | Max no idea | Worst seat no idea | Exclusions |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for r in decisions:
        summary.append(
            f"| {r['arm']} | {r['win']:.1%} | {r['noexec']:.1%} | {r['noidea']:.1%} "
            f"| {r['seat_noidea']:.1%} | {r['reasons'] or 'eligible'} |"
        )
    summary += [
        "",
        f"Eligible point-estimate frontier: **{front or 'none — revise'}**. "
        "Timed is optional only; fastest-first is diagnostic. No automatic winner. "
        "Require separate role and witness checks and paper testing.",
        "",
        "See [protocol](protocol.md), [end counts and route coverage](outcomes.csv), "
        "[seat risks](seats.csv), [paired effects, halves and cutoff bounds](effects.csv), "
        "[matched checks](checks.csv) and [worst-group screens](decisions.csv). "
        "Synthetic seconds are not human play time; these results do not measure enjoyment.",
        "",
    ]
    result = "\n".join(summary)
    (reports / "analysis.md").write_text(result)
    return result
