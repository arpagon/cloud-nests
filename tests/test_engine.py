import unittest
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from coop.engine import initial, legal, step, choices, stock, outcome, resolve, observe, owner
from coop.search import graph, shortest, ROOT
from coop.schema import setup, Action, catalog
from coop.generate import geometry, includes_all
from coop.runner import run_one, block, finish
from coop.trace import controls, measure


class StateTests(unittest.TestCase):
    def test_breadth(self):
        cfg = setup(10)
        adj, d, goals = graph(cfg)
        self.assertEqual(shortest(adj)[1], 12)
        self.assertEqual(shortest(adj, limit=2)[0], "unknown")
        self.assertEqual(shortest(adj, allowed=(1, 2))[0], "impossible")
        self.assertEqual(shortest(adj, lambda a: 2)[1], 24)
        with self.assertRaises(ValueError):
            shortest(adj, lambda a: -1)
        # Independent reachability via the public seat interface and FIFO.
        visited = {initial(cfg)}
        q = deque(visited)
        while q:
            s = q.popleft()
            self.assertEqual(sum(stock(cfg.board, s.paths)) + sum(map(len, s.paths)), 16)
            self.assertEqual(sum(len(legal(s, i)) for i in range(4)), len(choices(s)))
            if outcome(s):
                self.assertIn(s.paths, goals)
                self.assertTrue(includes_all(cfg.board, s.paths))
            for i in range(4):
                for a in legal(s, i):
                    t = step(s, a)
                    if t not in visited:
                        visited.add(t)
                        q.append(t)
        self.assertEqual(set(d), {s.paths for s in visited})

    def test_tiny_independent(self):
        a, b, c = Action(0, 0, 0), Action(1, 0, 1), Action(1, 2, 2)
        mid = ((1,), ())
        end = ((1,) * 6, (0,) * 6)
        adj = {ROOT: {a: mid, b: end}, mid: {c: end}, end: {}}
        for charge in product(range(4), repeat=3):

            def cost(x):
                return charge[x.role]

            self.assertEqual(
                shortest(adj, cost)[1], min(sum(map(cost, p)) for p in [(a, c), (b,)])
            )

    def test_simultaneous(self):
        s = initial(setup(18))
        bids = {owner(s.setup, a.role): a for a in choices(s)}
        self.assertGreaterEqual(len(bids), 2)
        i, j = list(bids)[:2]
        self.assertEqual(resolve(s, bids, j), (j, bids[j]))
        self.assertIsNone(resolve(s, {i: bids[j]}))
        self.assertEqual(observe(s, i), (s, legal(s, i)))
        with self.assertRaises(ValueError):
            observe(s, 4)
        a = bids[i]
        with self.assertRaises(ValueError):
            step(step(s, a), a)  # length lead in the snow world
        self.assertEqual(step(step(s, a), Action(a.arm, -1, a.role)), s)
        self.assertEqual(
            [finish(s, stopped=True), finish(s, lost=True), finish(s, cut=True)],
            ["stopped", "loss", "cutoff"],
        )

    def test_replay(self):
        controls()
        job = ("verify", 8, 4, "uneven", 0)
        with ProcessPoolExecutor(2) as pool:
            self.assertEqual(list(pool.map(block, [job] * 2)), [block(job)] * 2)
        row, t = run_one(*job, 1, "timed", record=True)
        self.assertEqual(run_one(*job, 1, "timed", record=True), (row, t))
        self.assertEqual(row["win"], int(row["end"] == "completed"))
        measure(t)
        for p in t["proposals"]:
            p["origin"] = None
        self.assertNotIn("responses", t)
        measure(t)

    def test_catalog(self):
        boards, missions, lessons = catalog()
        self.assertTrue(all(map(geometry, boards)))
        self.assertEqual([sum(i == j for j, t in missions) for i in range(4)], [5, 5, 8, 8])
        self.assertEqual(len(lessons), 4)
