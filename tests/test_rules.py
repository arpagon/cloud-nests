"""Release fixtures and rule examples independent of the PDF build."""

from hashlib import sha256
from pathlib import Path
import unittest

from coop.audit import follow, teaching
from coop.engine import choices, initial, legal, owner, resolve, step, stock
from coop.schema import Action, catalog, setup
from coop.select import frontier


class EditionTests(unittest.TestCase):
    def test_frozen_game(self):
        self.assertEqual(
            sha256(Path("spec/garden.json").read_bytes()).hexdigest(),
            "b0464599012c63825258013e4e3452bc16e8470b483c3415b07fc42c61d9847f",
        )
        self.assertEqual(teaching(), 30)

    def test_board_schema(self):
        boards, missions, lessons = catalog()
        self.assertEqual(len(boards), 8)
        self.assertEqual([w for w, _ in missions], [0] * 5 + [1] * 5 + [2] * 8 + [3] * 8)
        self.assertEqual(len(set(missions)), 26)
        for i, board in enumerate(boards):
            self.assertEqual((board.world, board.lesson), (i % 4, i >= 4))
            self.assertEqual(len(board.roles), 2)
            for roles, links, bridge in zip(board.roles, board.links, board.bridges, strict=True):
                self.assertEqual(len(roles), 6)
                for col in roles:
                    self.assertEqual(len(col), 3)
                    self.assertEqual(len(set(col)), 3)
                    self.assertTrue(set(col) <= set(range(4)))
                self.assertEqual(len(links), 5)
                for masks in links:
                    self.assertEqual(len(masks), 3)
                    for row, mask in enumerate(masks):
                        self.assertIn(mask, range(1, 8))
                        self.assertTrue(mask & (1 << row))
                    self.assertFalse(masks[0] & 4 or masks[2] & 1)
                    for row in (0, 1):
                        down = masks[row] & (1 << (row + 1))
                        up = masks[row + 1] & (1 << row)
                        self.assertNotEqual(bool(down), bool(up))
                src, dst = bridge
                self.assertEqual(abs(src - dst), 1)
                self.assertTrue(links[2][src] & (1 << dst))
        self.assertEqual(len(lessons), 4)
        for world, target in [*missions, *enumerate(lessons)]:
            self.assertEqual(len(target.end), 2)
            self.assertEqual(len(target.stars), 2)
            for arm in range(2):
                self.assertIn(target.end[arm], range(3))
                self.assertIn(target.stars[arm], range(3) if world > arm else (-1,))

    def test_frontier_retains_ties_and_tradeoffs(self):
        scores = {"a": (2, 1), "b": (2, 1), "c": (1, 2), "d": (1, 1)}
        self.assertEqual(frontier(scores), ["a", "b", "c"])


class RulesTests(unittest.TestCase):
    def test_unsupported_deals(self):
        for mission in (-1, 30):
            with self.assertRaises(ValueError):
                setup(mission)
        for seats, rotation in [(1, 0), (5, 0), (3, -1), (3, 3)]:
            with self.assertRaises(ValueError):
                initial(setup(0, seats, rotation))

    def test_two_seat_flower_opening(self):
        cfg = setup(0, 2)
        self.assertEqual([owner(cfg, role) for role in range(4)], [0, 1, 0, 1])
        self.assertEqual([owner(setup(0, 2, 1), role) for role in range(4)], [1, 0, 1, 0])
        start = initial(cfg)
        wind, leaf = Action(0, 0, 3), Action(0, 0, 2)
        self.assertIsNone(resolve(start, {0: wind}))
        self.assertEqual(resolve(start, {1: wind}), (1, wind))
        self.assertEqual(start.paths, ((), ()))  # A proposal is not a placement.
        first = step(start, wind)
        self.assertIn(leaf, legal(first, 0))
        second = step(first, leaf)
        self.assertIn(Action(0, 0, 0), legal(second, 0))
        self.assertIn(Action(0, 1, 1), legal(second, 1))
        with self.assertRaises(ValueError):
            step(second, Action(0, -1, 3))  # Wind is no longer the tip.
        self.assertEqual(step(second, Action(0, -1, 2)), first)

    def test_stock_shared_across_paths(self):
        full = follow(0, [(0, 1), (1, 1), (1, 0), (1, 0), (1, 1)])
        self.assertEqual(stock(full.setup.board, full.paths)[0], 0)
        fifth_sun = Action(1, 1, 0)
        self.assertNotIn(fifth_sun, choices(full))
        released = step(full, Action(0, -1, 0))
        self.assertIn(fifth_sun, choices(released))

    def test_bridge_closure_removes_only_the_crossing(self):
        prefix = [(0, 0)] * 3
        opened = set(choices(follow(0, prefix)))
        closed = set(choices(follow(0, prefix, bridge=False)))
        self.assertEqual(opened - closed, {Action(0, 1, 1)})
        self.assertTrue(closed < opened)
        self.assertIn(Action(0, 0, 0), closed)

    def test_stars_and_destinations_filter_connected_rows(self):
        for mission, prefix, arm, expected in [
            (5, [(0, 0), (0, 1)], 0, 0),
            (10, [(1, 1)] * 2, 1, 1),
            (0, [(1, 0)] * 5, 1, 1),
        ]:
            actions = choices(follow(mission, prefix))
            self.assertEqual([a.row for a in actions if a.arm == arm and a.row >= 0], [expected])

    def test_snowflake_does_not_allow_a_two_chip_gap(self):
        ahead = follow(18, [(0, 1), (1, 1), (0, 1)])
        self.assertTrue(all(a.arm == 1 if a.row >= 0 else a.arm == 0 for a in choices(ahead)))
        self.assertIn(Action(0, -1, 3), choices(ahead))
        self.assertIn(Action(1, 1, 1), choices(ahead))
