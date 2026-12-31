"""Play the worked examples and inspect the lines actually printed in each guide."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pymupdf
from reportlab.lib.units import mm

from coop import art, layout, render
from coop.engine import choices, legal, outcome, owner, step, stock
from coop.manual import CHALLENGES, LESSONS, PAGE_COUNT, manual, move, opening, solved
from coop.schema import Action


def words(s):
    return " ".join(s.split())


def segments(page, stride):
    """Select garden links by horizontal span, independently of path weight."""
    strokes = {}
    for path in page.get_drawings():
        for item in path["items"]:
            if item[0] != "l":
                continue
            _, start, end = item
            if abs((end.x - start.x) / mm - stride) < 0.001:
                coords = tuple(round(p / mm, 3) for p in (*start, *end))
                strokes[coords] = (
                    round(path["width"] / mm, 2),
                    "[" in path["dashes"] and path["dashes"] != "[] 0",
                )
    return strokes


class GuideTests(unittest.TestCase):
    def test_two_seats_and_reversible_fork(self):
        decision, sun, drop, prune = opening()
        cfg = decision.setup
        self.assertEqual((cfg.board.world, cfg.board.lesson, cfg.n), (0, False, 2))
        self.assertEqual(cfg.target, ((2, 2), (-1, -1)))
        self.assertEqual([owner(cfg, i) for i in range(4)], [0, 1, 0, 1])
        self.assertEqual([cfg.board.roles[0][i][0] for i in range(2)], [3, 2])
        self.assertEqual(decision.paths, ((0, 0), ()))
        self.assertIn(Action(0, 0, 0), legal(decision, 0))
        self.assertIn(Action(0, 1, 1), legal(decision, 1))
        self.assertEqual([a for a in choices(sun) if a.row < 0], [Action(0, -1, 0)])
        self.assertNotIn(Action(0, -1, 2), choices(sun))
        self.assertEqual(step(sun, prune), decision)
        self.assertEqual(stock(cfg.board, decision.paths), [4, 4, 3, 3])
        for state in (sun, drop):
            # Both proposals can finish this card without pruning.
            for row in (1, 1, 2):
                state = move(state, 0, row)
            for _ in range(6):
                state = move(state, 1, 2)
            self.assertEqual(outcome(state), "completed")

    def check_gardens(self, page, starts, dx, dy):
        expected = {}
        for x, top, state in starts:
            board = state.setup.board
            for arm, route in enumerate(state.paths):
                y = top + arm * 3.7 * dy
                for col, links in enumerate(board.links[arm]):
                    for row, bits in enumerate(links):
                        for dest in range(3):
                            if not bits & (1 << dest):
                                continue
                            coords = (
                                x + col * dx,
                                y + row * dy,
                                x + (col + 1) * dx,
                                y + dest * dy,
                            )
                            weight = 0.24
                            if route[col : col + 2] == (row, dest):
                                weight = 1.35
                            elif not board.lesson and (arm, col, row) == (0, 1, 0):
                                weight = 0.85
                            bridge = col == 2 and board.bridges[arm] == (row, dest)
                            expected[tuple(round(p, 3) for p in coords)] = (weight, bridge)
        self.assertEqual(segments(page, dx), expected)

    def test_published_page_order_and_charts(self):
        plan = layout.manifest()
        self.assertEqual(plan["manual"]["pages"], PAGE_COUNT)
        self.assertEqual((len(LESSONS), len(CHALLENGES)), (11, 7))
        self.addCleanup(render.select_language, render.LANG)
        self.addCleanup(setattr, art, "GRAY", art.GRAY)
        charts = []
        for i in range(4):
            state = solved(26 + i)
            self.assertTrue(state.setup.board.lesson)
            self.assertEqual(state.setup.board.world, i)
            charts.append((25 + 94 * (i % 2), 91 + 93 * (i // 2), state))
        with TemporaryDirectory() as tmp:
            for lang in ("en", "es", "pt"):
                with self.subTest(lang=lang):
                    render.select_language(lang)
                    art.GRAY = lang == "es"
                    copy = render.strings("manual")
                    self.assertEqual(copy["charts"], render.strings("print")["worlds"])
                    path = Path(tmp) / render.filenames(lang)[0]
                    manual(path)
                    with pymupdf.open(path) as doc:
                        self.assertEqual(len(doc), PAGE_COUNT)
                        self.assertEqual([n for _, _, n in doc.get_toc()], list(range(1, 17)))
                        pages = [words(page.get_text()) for page in doc]
                        self.assertIn(copy["name"], pages[0])
                        for page, entries in (
                            (2, copy["opening"]),
                            (3, copy["materials"]),
                            (4, copy["cuts"]),
                            (5, copy["stands"]),
                            (6, copy["setup"]),
                            (7, copy["map"]),
                            (8, copy["together"]),
                            (9, copy["lessons"][:6]),
                            (10, copy["lessons"][6:]),
                            (12, copy["challenges"]),
                            (13, copy["faq"]),
                        ):
                            for title, body in entries:
                                self.assertIn(words(title), pages[page - 1])
                                self.assertIn(words(body), pages[page - 1])
                        self.check_gardens(doc[1], [(30, 99, opening()[0])], 16.7, 10.5)
                        self.check_gardens(doc[10], charts, 12.25, 10.25)
                        for i, count in enumerate((10, 8, 8)):
                            self.assertEqual(len(segments(doc[13 + i], 9.4)), count * 10)
