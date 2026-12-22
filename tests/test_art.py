"""Digital art checks. Run as a script to rebuild the internal two-page proof."""

import io
from pathlib import Path
import unittest
from unittest.mock import patch

import pymupdf
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

from coop import art


ROWS = ((art.role, 4, 3), (art.guardian, 4, 9), (art.friend, 6, 5),
        (art.world, 4, 5), (art.star, 1, 3), (art.tree, 1, 40))


def _draw(c, fn, i, x, y, radius):
    if fn in (art.star, art.tree):
        fn(c, x, y, radius)
    else:
        fn(c, i, x, y, radius)


def _canvas(buffer, width, height):
    c = Canvas(buffer, pagesize=(width * mm, height * mm), invariant=1)
    c.scale(mm, mm)
    return c


def contact_sheet():
    """Top: enlarged details. Bottom left: minimum sizes. Right: 80 mm tree."""
    path = Path('proofs/art.pdf')
    path.parent.mkdir(exist_ok=True)
    c = _canvas(str(path), 210, 238)
    for gray in (False, True):
        with patch.object(art, 'GRAY', gray):
            for (fn, n, r), y, small_y, large_r in zip(ROWS[:4], (219, 179, 140, 105),
                                                        (69, 51, 31, 14), (13, 19, 15, 15)):
                for i in range(n):
                    _draw(c, fn, i, 105 + (i - (n - 1) / 2) * (195 / n), y, large_r)
                    _draw(c, fn, i, 52 + (i - (n - 1) / 2) * (88 / n), small_y, r)
            art.star(c, 102, 69, 3)
            art.tree(c, 153, 45, 40)
        c.showPage()
        if not gray:
            c.scale(mm, mm)
    c.save()
    with pymupdf.open(path) as doc:
        for i, page in enumerate(doc):
            page.get_pixmap(dpi=160).save(path.with_name(f'art-{i}.png'))


class ArtTests(unittest.TestCase):
    def test_minimum_sizes(self):
        for gray in (False, True):
            with patch.object(art, 'GRAY', gray):
                for fn, n, r in ROWS:
                    seen = set()
                    for i in range(n):
                        with self.subTest(gray=gray, drawing=fn.__name__, i=i):
                            buf = io.BytesIO()
                            middle = r + 1
                            c = _canvas(buf, 2 * middle, 2 * middle)
                            c.setDash([2, 1])
                            c.setLineWidth(0.33)
                            before = {k: getattr(c, k) for k in c.STATE_ATTRIBUTES}
                            _draw(c, fn, i, middle, middle, r)
                            self.assertEqual(before, {k: getattr(c, k) for k in before})
                            c.save()
                            with pymupdf.open(stream=buf.getvalue(), filetype='pdf') as doc:
                                page = doc[0]
                                self.assertFalse(page.get_images())
                                self.assertFalse(page.get_text())
                                widths = [d['width'] / mm for d in page.get_drawings()
                                          if d['width'] is not None]
                                self.assertGreaterEqual(min(widths), 0.199)
                                # 20 pixels/mm. Allow a pixel for antialiasing at the boundary.
                                pix = page.get_pixmap(dpi=508, alpha=True)
                                box = pix.pil_image().getbbox()
                                self.assertIsNotNone(box)
                                self.assertGreaterEqual(min(box[:2]), 19)
                                self.assertLessEqual(max(box[2:]), 40 * r + 21)
                                if gray:
                                    self.assertEqual(pix.samples[0::4], pix.samples[1::4])
                                    self.assertEqual(pix.samples[0::4], pix.samples[2::4])
                                mask = page.get_pixmap(dpi=150, colorspace=pymupdf.csGRAY)
                                dark = bytes(v < 128 for v in mask.samples)
                                self.assertIn(1, dark)
                                seen.add(dark)
                    self.assertEqual(len(seen), n)


if __name__ == '__main__':
    contact_sheet()
