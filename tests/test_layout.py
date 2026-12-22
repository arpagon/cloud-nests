"""Independent stock, spacing and hand-cut checks for both A4 candidates."""

import unittest
from dataclasses import FrozenInstanceError, replace
from itertools import combinations

from coop import layout


class LayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layouts = [layout.pack(method) for method in ('shelf', 'bssf')]

    def test_exact_oriented_inventory(self):
        expected = {f'panel-{i}-{q}': (180, 180) for i in range(8) for q in range(4)}
        for n in range(28):
            expected[f'card-{n}-f'] = expected[f'card-{n}-b'] = (84, 63)
        for kind, count, size in [('token', 52, (26, 26)), ('figure', 10, (22, 86)),
                                  ('tower', 2, (88, 98)), ('ability', 4, (48, 48))]:
            expected.update({f'{kind}-{i}': size for i in range(count)})
        expected.update(marker=(26, 26), track=(150, 34))
        for pieces in self.layouts:
            self.assertEqual(len(pieces), 158)
            self.assertEqual({p.id: (p.w, p.h) for p in pieces}, expected)
            self.assertEqual({p.page for p in pieces}, set(range(1, 1 + pieces[-1].page)))
            with self.assertRaises(FrozenInstanceError):
                pieces[0].x = 0

    def test_strips_and_pairs(self):
        pairs = dict(layout.mount_pairs())
        self.assertEqual(len(pairs), 44)
        self.assertEqual(len(set(pairs.values())), 44)
        for pieces in self.layouts:
            stock = {p.id: p for p in pieces}
            for page in range(1, 33):
                f, q = divmod(page - 1, 4)
                panel = stock[f'panel-{f}-{q}']
                self.assertEqual((panel.page, panel.x, panel.y), (page, 15, 18))
                if f < 4:
                    other = f'panel-{f + 4}-{(1, 0, 3, 2)[q]}'
                    self.assertEqual(pairs[panel.id], other)
                    self.assertEqual(panel.x + stock[other].x + panel.w, 210)
                strip = [p for p in pieces if p.page == page and p.id != panel.id]
                if page <= 28:
                    front, back = f'card-{page - 1}-f', f'card-{page - 1}-b'
                    self.assertEqual(pairs[front], back)
                    self.assertEqual([(p.id, p.x, p.y) for p in strip],
                                     [(front, 16, 208), (back, 110, 208)])
                else:
                    self.assertEqual(len(strip), 10)
                    self.assertTrue(all(p.id.startswith('token-') for p in strip))
                    self.assertEqual(len({p.x for p in strip}), 5)
                    self.assertEqual(len({p.y for p in strip}), 2)

    def test_printable_bleeds_and_clear_guillotine_paths(self):
        for pieces in self.layouts:
            for page in {p.page for p in pieces}:
                sheet = [p for p in pieces if p.page == page]
                for p in sheet:
                    self.assertGreaterEqual(p.x - 3, 10)
                    self.assertGreaterEqual(p.y - 3, 15)
                    self.assertLessEqual(p.x + p.w + 3, 200)
                    self.assertLessEqual(p.y + p.h + 3, 274 if page == 1 else 282)
                for a, b in combinations(sheet, 2):
                    dx = max(a.x, b.x) - min(a.x + a.w, b.x + b.w) - 6
                    dy = max(a.y, b.y) - min(a.y + a.h, b.y + b.h) - 6
                    self.assertTrue(dx >= 4 or dy >= 4, (a, b))
                cuts = iter(layout.hand_cuts(sheet))
                self.replay(sheet, cuts)
                self.assertIsNone(next(cuts, None))

    def replay(self, group, cuts):
        if len(group) == 1:
            return
        axis, pos = next(cuts)
        size = {'x': 'w', 'y': 'h'}[axis]
        # Require 2 mm clear on either side of every blade, beyond each bleed.
        before = [p for p in group if getattr(p, axis) + getattr(p, size) + 5 <= pos]
        after = [p for p in group if getattr(p, axis) - 5 >= pos]
        self.assertTrue(before and after)
        self.assertEqual(len(before) + len(after), len(group))
        self.replay(before, cuts)
        self.replay(after, cuts)

    def test_non_slicing_pinwheel(self):
        # Every pair has 10 mm trim clearance but no full-width first cut exists.
        sheet = [layout.Piece(str(i), 1, *box) for i, box in enumerate([
            (20, 20, 30, 10), (60, 20, 10, 30), (40, 60, 30, 10), (20, 40, 10, 30)])]
        with self.assertRaisesRegex(ValueError, 'guillotine'):
            layout.hand_cuts(sheet)

    def test_reject_corrupt_placements(self):
        pieces = self.layouts[0]
        back = next(p for p in pieces if p.id == 'card-0-b')
        rest = [p for p in pieces if p != back]
        for fault, changes in [('overlap', {'x': 16}), ('gutter', {'x': 109}),
                               ('unsafe', {'x': 114}), ('calibration', {'y': 209}),
                               ('split card', {'page': 2}), ('orientation', {'w': 63, 'h': 84})]:
            with self.subTest(fault=fault), self.assertRaisesRegex(ValueError, fault):
                layout.validate(rest + [replace(back, **changes)])
        for bad in [rest, rest + [rest[0]], pieces + [back], pieces[1:]]:
            with self.assertRaisesRegex(ValueError, 'missing|duplicate'):
                layout.validate(bad)
        shifted = replace(pieces[0], x=14)
        with self.assertRaisesRegex(ValueError, 'reverse'):
            layout.validate([shifted] + pieces[1:])

    def test_comparison_and_first_extra_page(self):
        shelf, bssf = self.layouts
        self.assertEqual((shelf[-1].page, bssf[-1].page), (34, 35))
        self.assertEqual(layout.pack(), shelf)
        for pieces in self.layouts:
            first = {p.id for p in pieces if p.page == 33}
            self.assertTrue({'tower-0', 'tower-1'} <= first)
            self.assertTrue({f'figure-{i}' for i in range(6)} <= first)
        self.assertIn('| shelf | 34 | 124 | 99 | 152500 |', layout.comparison())
        self.assertIn('| bssf | 35 | 123 | 102 | 203230 |', layout.comparison())
