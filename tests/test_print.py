import unittest
from coop.audit import teaching
from coop.layout import pack
from coop.preflight import check_guide
from coop.schema import setup, X, Y, NEST
from itertools import combinations


class Guide(unittest.TestCase):
    def test_lessons(self):
        teaching()
        for i in range(30):
            check_guide(i)

    def test_replay_stars_and_inventory(self):
        keys = set()
        for i in range(26):
            cfg = setup(i)
            keys.add((cfg.board.world, cfg.target))
            self.assertLessEqual(2 + sum(s != -1 for s in cfg.target.stars), 4)
        self.assertEqual(len(keys), 26)
        pieces = pack()
        self.assertEqual(sum(p.id.startswith("token") and p.page <= 32 for p in pieces), 40)
        self.assertEqual(sum(p.id.startswith("card-") for p in pieces), 56)
        self.assertEqual(len([p for p in pieces if p.id.startswith("figure-")]), 10)

    def test_clearance(self):
        for x0, x1 in combinations(X + (NEST,), 2):
            self.assertGreaterEqual(abs(x1 - x0), 32)
        for x in X + (NEST,) + Y[0] + Y[1]:
            self.assertGreaterEqual(min(x, abs(180 - x), 360 - x), 17)
