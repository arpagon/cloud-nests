import unittest
import json
from pathlib import Path
from coop.select import shortlist, frontier
from coop.prototypes import distances, moves, opening


class PrototypeTests(unittest.TestCase):
    def test_screen(self):
        data = json.loads(Path("spec/concepts.json").read_text())["concepts"]
        self.assertEqual(shortlist(data)[0], ["garden", "thread", "tide"])
        self.assertEqual(frontier({"a": [1, 1], "b": [1, 1], "c": [1, 0]}), ["a", "b"])
        with self.assertRaises(ValueError):
            shortlist(data[:2])

    def test_inverse(self):
        for kind in ("tide", "garden", "thread"):
            d = distances(kind)
            for t in range(3):
                self.assertGreater(d[opening(kind, t)], 0)
            for s in d:
                for _, _, v in moves(kind, s):
                    self.assertIn(s, [x for _, _, x in moves(kind, v)])
