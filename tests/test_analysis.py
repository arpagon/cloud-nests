"""Synthetic fixtures only. Never read or write an experiment batch."""

import csv
import unittest
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from coop import analysis as a


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(chdir(self.enterContext(TemporaryDirectory())))
        self.enterContext(
            patch.multiple(
                a,
                GROUPS=((2, "support"), (4, "novice")),
                BOARDS=(2, 1),
                REPS={"explore": 2, "main": 4, "sensitivity": 2},
                DRAWS=300,
            )
        )
        Path(".cache").mkdir()

    def fixture(self, stage):
        rows = []
        for n, team in a.GROUPS:
            for m in range(3):
                for j in range(a.REPS[stage]):
                    block = f"{n}-{m}-{j}"
                    for rot in range(n):
                        for check in a.CHECKS if stage == "sensitivity" else ("",):
                            for arm in a.ARMS:
                                missing = arm == "open" and n == 2
                                if stage == "explore":
                                    missing = arm == "open" and j == 1 and rot == 0
                                if check == "strict":
                                    missing = arm == "base" and n == 4
                                cutoff = arm == "closed" and n == 4 and m == j == 0
                                row = dict(
                                    stage=stage,
                                    scenario=block,
                                    rep=j,
                                    n=n,
                                    team=team,
                                    board=int(m == 2),
                                    mission=m,
                                    rotation=rot,
                                    variant=f"{check}:{arm}" if check else arm,
                                    seed=("pilot-" if stage == "explore" else "") + block,
                                    end="cutoff" if cutoff else "completed",
                                    win=int(not cutoff),
                                    noexec=0,
                                    noidea=int(missing),
                                    gap=float(m),
                                    unrecovered=int(arm == "timed"),
                                    stall=int(arm == "closed"),
                                    route="" if cutoff or m == 2 else f"route{rot % 2}",
                                    steps=10,
                                    duration=15,
                                )
                                for i in range(4):
                                    row[f"seat{i}"] = 1 if i < n else ""
                                    row[f"idea{i}"] = int(not missing or i > 0) if i < n else ""
                                rows.append(row)
        return rows

    def save(self, stage, rows):
        with Path(f".cache/{stage}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(reversed(rows))  # file order is not replicate order

    def report(self, name, **criteria):
        with Path(f"reports/{name}.csv").open(newline="") as f:
            matches = [r for r in csv.DictReader(f) if all(r[k] == v for k, v in criteria.items())]
        self.assertEqual(len(matches), 1)
        return matches[0]

    def test_pilot_uses_actual_rotation_means_without_main(self):
        self.save("explore", self.fixture("explore"))
        result = a.pilot()
        self.assertIn("12 blocks", result)
        raw = np.std([0, 0.5, 0, 0.25] * 3, ddof=1)
        within = np.sqrt((0.5**2 + 0.25**2) / 4)
        self.assertIn(f"| open | noidea | {raw:.5f} | {within:.5f} |", result)
        self.assertIn(f"{int(np.ceil((1.96 * within / 0.02) ** 2))} |", result)
        self.assertIn("shortfall", result)
        self.assertFalse(Path("reports").exists())

    def test_stratified_bootstrap_shared_weights(self):
        d = np.zeros((6, 4, 3))
        d[:, :, 0] = np.arange(6)[:, None]
        d[0, 0, 1:] = [1, -1]
        avg, groups = a._bootstrap(d, 7)
        np.testing.assert_array_equal(groups[0, :, 0], 1)
        np.testing.assert_array_equal(groups[1, :, 0], 4)
        np.testing.assert_array_equal(avg[:, 0], 2.5)
        np.testing.assert_array_equal(avg[:, 1], -avg[:, 2])
        self.assertGreater(avg[:, 1].std(), 0)
        np.testing.assert_array_equal(avg, a._bootstrap(d, 7)[0])

    def test_compare_complete_workflow(self):
        for stage in a.REPS:
            self.save(stage, self.fixture(stage))
        result = a.compare()
        self.assertEqual(Path("reports/analysis.md").read_text(), result)
        overall = self.report("effects", arm="open", metric="noidea", group="all")
        # Equal group weight: 1/2, not 1/3 despite twice as many 4-player rotations.
        for key in ("delta", "lo", "hi", "first", "second"):
            self.assertEqual(float(overall[key]), 0.5)
        self.assertEqual(overall["sensitivity_reversals"], "strict")
        self.assertEqual(overall["result"], "unresolved")
        check = self.report("checks", arm="open", check="strict")
        self.assertEqual(float(check["matched"]), 0.5)
        self.assertEqual(float(check["perturbed"]), -0.5)
        self.assertEqual(float(check["shift_lo"]), -1)
        closed = self.report("effects", arm="closed", metric="stall", group="all")
        self.assertAlmostEqual(float(closed["cutoff_lo"]), 23 / 24)
        self.assertEqual(float(closed["cutoff_hi"]), 1)
        self.assertEqual(closed["result"], "alternative fails")
        self.assertEqual(
            self.report("effects", arm="advice", metric="noidea", group="all")["result"],
            "unresolved",
        )
        group = self.report("outcomes", arm="closed", group="4/novice")
        self.assertEqual(int(group["cutoff"]), 4)
        self.assertEqual(int(group["loss"]), 0)
        self.assertEqual(int(group["sessions"]), 48)
        self.assertEqual(int(group["labeled_wins"]), 28)
        self.assertEqual(int(group["diversity_cells"]), 2)
        self.assertEqual(float(group["diversity"]), 0.5)
        seat = self.report("seats", arm="open", group="2/support", seat="0")
        self.assertEqual(seat["worst_idea"], "True")
        self.assertEqual(seat["cells_zero_idea"], "3")
        self.assertIn("systematic exclusion", self.report("decisions", arm="open")["reasons"])
        self.assertEqual(self.report("decisions", arm="fast")["eligible"], "False")
        for arm in ("base", "advice"):
            self.assertEqual(self.report("decisions", arm=arm)["frontier"], "True")

    def test_half_reversal_and_matched_subset(self):
        for stage in a.REPS:
            rows = self.fixture(stage)
            for row in rows:
                # +1 in the matched first half, -1 in the second.
                if row["variant"].split(":")[-1] == ("advice" if row["rep"] < 2 else "base"):
                    row.update(noidea=1, idea0=0)
            self.save(stage, rows)
        a.compare()
        row = self.report("effects", arm="advice", group="all", metric="noidea")
        self.assertEqual(float(row["delta"]), 0)
        self.assertEqual(row["half_reversal"], "True")
        self.assertEqual(float(self.report("checks", arm="advice", check="long")["matched"]), 1)

    def test_cutoff_uncertainty_blocks_directional_conclusion(self):
        rows = self.fixture("main")
        for row in rows:
            if row["variant"] == "base":
                row.update(noidea=1, idea0=0, end="cutoff", win=0, route="")
        self.save("main", rows)
        effects = list(a._effects(a._read("main"), []))
        advice = next(r for r in effects if r["arm"] == "advice" and r["result"])
        self.assertEqual(advice["hi"], -1)
        self.assertEqual(advice["cutoff_hi"], 0)
        self.assertEqual(advice["result"], "unresolved")
        for row in rows:
            if row["variant"] == "base":
                row.update(end="stopped")
        self.save("main", rows)
        effects = list(a._effects(a._read("main"), []))
        advice = next(r for r in effects if r["arm"] == "advice" and r["result"])
        self.assertEqual(advice["result"], "opposite")

    def test_worst_group_and_dominance(self):
        self.save("main", self.fixture("main"))
        pool = a._read("main")
        outcomes, seats = list(a._outcomes(pool)), list(a._seats(pool))
        group = next(r for r in outcomes if r["group"] == "2/support" and r["arm"] == "advice")
        group["stall"] = 0.20
        decisions = {r["arm"]: r for r in a._decisions(outcomes, seats)}
        self.assertTrue(decisions["advice"]["eligible"])
        self.assertFalse(decisions["advice"]["frontier"])
        group["stall"] = 0.21
        self.assertFalse(
            next(r for r in a._decisions(outcomes, seats) if r["arm"] == "advice")["eligible"]
        )
        group.update(stall=0, deadlock=1)
        self.assertIn(
            "deadlock",
            next(r for r in a._decisions(outcomes, seats) if r["arm"] == "advice")["reasons"],
        )

    def test_grid_rejects_corruption(self):
        rows = self.fixture("explore")
        for bad in (
            rows[1:],
            rows + rows[:1],
            *(
                [dict(rows[0], **change), *rows[1:]]
                for change in [
                    dict(idea0=""),
                    dict(idea2=1),
                    dict(seed="bad"),
                    dict(scenario="bad"),
                    dict(noidea=1),
                    dict(win=0),
                    dict(gap="nan"),
                    dict(rep=2),
                    dict(board=1),
                ]
            ),
        ):
            self.save("explore", bad)
            with self.assertRaises(ValueError):
                a.pilot()

    def test_seed_leak_and_unmatched_checks_abort_before_reports(self):
        for stage in a.REPS:
            rows = self.fixture(stage)
            for row in rows:
                row["seed"] = row["scenario"]
            self.save(stage, rows)
        with self.assertRaisesRegex(ValueError, "exploration seed"):
            a.compare()
        self.save("explore", self.fixture("explore"))
        rows = self.fixture("sensitivity")
        for row in rows:
            row["seed"] += "-new"
        self.save("sensitivity", rows)
        with self.assertRaisesRegex(ValueError, "not matched"):
            a.compare()
        self.assertFalse(Path("reports").exists())
