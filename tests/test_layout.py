"""Check the stock ledger, stable slots and every full-span stroke independently."""

from collections import Counter
from dataclasses import FrozenInstanceError, replace
from math import prod
from pathlib import Path
import unittest

from coop import layout
from coop.schema import setup


class LayoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = layout.manifest()
        cls.sheets = cls.plan["sheets"]
        cls.pieces = layout.pack()
        cls.stock = {p.id: p for p in cls.pieces}

    def test_inventory(self):
        expected = {f"panel-{i}-{q}": (180, 180) for i in range(4) for q in range(4)}
        expected.update({f"card-{n}-f": (84, 63) for n in range(28)})
        for kind, count, size in [
            ("token", 52, (26, 26)),
            ("figure", 10, (22, 86)),
            ("tower", 2, (88, 98)),
            ("ability", 4, (48, 48)),
        ]:
            expected.update({f"{kind}-{i}": size for i in range(count)})
        expected.update(marker=(26, 26), track=(150, 34))
        self.assertEqual(len(self.pieces), 114)
        self.assertEqual({p.id: (p.w, p.h) for p in self.pieces}, expected)
        self.assertEqual(layout.mount_pairs(), [])
        with self.assertRaises(FrozenInstanceError):
            self.pieces[0].x = 0

    def test_jobs_and_stock(self):
        self.assertEqual(self.plan["manual"]["pages"], 16)
        self.assertEqual(self.plan["manual"]["sides"], 1)
        self.assertEqual(self.plan["components"]["sides"], 1)
        self.assertEqual(self.plan["components"]["safe_xywh"], [10, 15, 190, 267])
        self.assertEqual(len(self.sheets), 23)
        for job, start, end, rigid, opaque, flexible in [
            ("flower", 1, 8, 6, 1, 1),
            ("extension", 9, 23, 12, 3, 0),
            ("full", 1, 23, 18, 4, 1),
        ]:
            self.assertEqual(self.plan["jobs"][job], [start, end])
            sheets = self.sheets[start - 1 : end]
            self.assertEqual(
                [s["id"] for s in sheets], [f"A{i:02}" for i in range(start, end + 1)]
            )
            self.assertEqual(
                Counter(s["backing"] for s in sheets),
                Counter(rigid=rigid, opaque=opaque, flexible=flexible),
            )
        self.assertEqual([s["kind"] for s in self.sheets[5:8]], ["chips", "tree", "tents"])
        for name, p in self.stock.items():
            if name.startswith("token-"):
                self.assertEqual(p.page, 6 if int(name.split("-")[1]) < 24 else 7)
            elif not name.startswith(("panel-", "card-")):
                kind = name.partition("-")[0]
                self.assertEqual(p.page, {"figure": 8, "tower": 7}.get(kind, 6))

    def test_panel_and_card_index(self):
        self.assertEqual(self.plan["specials"], {"help": "card-27-f", "party": "card-26-f"})
        for world, first in enumerate([1, 9, 14, 19]):
            for q in range(4):
                sheet = self.sheets[first + q - 1]
                self.assertEqual((sheet["world"], sheet["kind"]), (world, "board"))
                panel = f"panel-{world}-{q}"
                self.assertEqual(
                    self.stock[panel], layout.Piece(panel, first + q, 15, 18, 180, 180)
                )
            deck = self.sheets[first + 3]
            self.assertEqual(
                (deck["world"], deck["kind"], deck["backing"]), (world, "cards", "opaque")
            )
            indices = [i for i in range(26) if setup(i).board.world == world]
            if world == 0:
                indices += [27, 26]
            names = [f"card-{i}-f" for i in indices]
            self.assertEqual(deck["blocks"][0]["ids"], names + [None] * (8 - len(names)))
            for slot, name in enumerate(names):
                row, col = divmod(slot, 2)
                self.assertEqual(
                    self.stock[name],
                    layout.Piece(name, first + 4, 21 + 84 * col, 22.5 + 63 * row, 84, 63),
                )
            self.assertIn(("x", 105, 22.5, 274.5), layout.cut_plan(deck))

    def test_reachable_cuts(self):
        for method in ("grouped", "dense"):
            pieces = layout.pack(method)
            for sheet in layout._sheets(method):
                with self.subTest(method=method, sheet=sheet["id"]):
                    rectangles = {(0, 0, 210, 297)}
                    for axis, pos, start, end in layout.cut_plan(sheet):
                        # Each stroke must bisect one surviving rectangle, edge to edge.
                        for x, y, r, b in rectangles:
                            if axis == "x" and (y, b) == (start, end) and x < pos < r:
                                parts = [(x, y, pos, b), (pos, y, r, b)]
                                break
                            if axis == "y" and (x, r) == (start, end) and y < pos < b:
                                parts = [(x, y, r, pos), (x, pos, r, b)]
                                break
                        else:
                            self.fail((axis, pos, start, end))
                        rectangles.remove((x, y, r, b))
                        rectangles.update(parts)
                    for p in pieces:
                        if p.page == sheet["page"]:
                            self.assertIn((p.x, p.y, p.x + p.w, p.y + p.h), rectangles)
                            self.assertGreaterEqual(
                                min(p.x - 10, p.y - 15, 200 - p.x - p.w, 282 - p.y - p.h), 3
                            )

    def test_replacements(self):
        for i in range(28):
            card = self.stock[f"card-{i}-f"]
            strokes = layout.replacement_plan(card)
            x, y = card.x, card.y
            self.assertEqual(
                strokes,
                [
                    ("y", y + 63, 0, 210),
                    ("y", y, 0, 210),
                    ("x", x + 84, y, y + 63),
                    ("x", x, y, y + 63),
                ],
            )
            self.assertEqual(self.sheets[card.page - 1]["kind"], "cards")
        with self.assertRaises(ValueError):
            layout.replacement_plan(self.stock["marker"])

    def test_workshop_ledgers(self):
        manual, adhesive = self.plan["manual"], self.plan["components"]
        letter_area = prod(manual["size"])
        a4_area = prod(adhesive["size"])
        jobs = layout.comparison()
        example = self.stock["card-4-f"]
        jobs["revision"] = ([example.page], len(layout.replacement_plan(example)))
        for job in ("flower", "extension", "full", "revision"):
            pages, cuts = jobs[job]
            counts = Counter(self.sheets[i - 1]["backing"] for i in pages)
            copies = manual["pages"] if job in ("flower", "full") else 0
            cells = [f"{copies} / {copies * letter_area:.2f}" if copies else "0"]
            for n in [len(pages), counts["rigid"], counts["opaque"], counts["flexible"]]:
                cells.append(f"{n} / {n * a4_area}" if n else "0")
            row = " | ".join([*cells, str(cuts)])
            for lang in ("en", "es", "pt"):
                doc = Path(f"docs/{lang}/workshop.md").read_text(encoding="utf-8")
                self.assertIn(row if lang == "en" else row.replace(".", ","), doc)

    def test_bad_placements(self):
        p = self.stock["card-0-f"]
        rest = [item for item in self.pieces if item != p]
        for bad in [rest, rest + [rest[0]], self.pieces + [p], rest + [replace(p, id="card-0-b")]]:
            with self.assertRaisesRegex(ValueError, "missing|duplicate"):
                layout.validate(bad)
        for change in [dict(x=105), dict(page=1), dict(x=12), dict(h=84, w=63), dict(y=22)]:
            with self.assertRaises(ValueError):
                layout.validate(rest + [replace(p, **change)])
        with self.assertRaises(ValueError):
            layout.validate(layout.pack("dense"))

    def test_comparisons(self):
        for method, first, more, total in [("grouped", 117, 80, 197), ("dense", 125, 71, 196)]:
            report = layout.comparison(method)
            initial = list(range(1, 9)) + ([23] if method == "dense" else [])
            self.assertEqual(report["flower"], (initial, first))
            remaining = [page for page in range(1, 24) if page not in initial]
            self.assertEqual(report["extension"], (remaining, more))
            self.assertEqual(report["full"], (list(range(1, 24)), total))
            self.assertEqual(report["blanks"], 4)
            self.assertEqual(first + more, total)
