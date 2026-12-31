"""A corrected mission should cost one sheet, not a new board."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import numpy as np
import pymupdf as pdf

from coop import render
from coop.layout import pack
from coop.preflight import clip, raster
from coop.schema import setup


class Revision(TestCase):
    def test_one_card_only(self):
        # Stand-in for an edited design: substitute a different legal Flower target
        # on a single front, without changing even the ID of the edited slot.
        slot = next(piece for piece in pack() if piece.id == "card-0-f")
        self.assertEqual(slot.page, 5)
        with TemporaryDirectory() as tmp:
            before, after = (Path(tmp) / name for name in ("original.pdf", "changed.pdf"))
            ids = render.stickers(before)
            with patch.object(render, "setup", side_effect=lambda i: setup(1 if i == 0 else i)):
                self.assertEqual(ids, render.stickers(after))
            changed = []
            with pdf.open(before) as a, pdf.open(after) as b:
                for i, (orig, revised) in enumerate(zip(a, b, strict=True), start=1):
                    x, y = raster(orig), raster(revised)
                    if sha256(x).digest() == sha256(y).digest():
                        continue
                    changed.append(i)
                    mask = np.any(x != y, axis=-1)
                    clip(mask, slot.x, slot.y, slot.w, slot.h)[:] = False
                    self.assertFalse(mask.any())
            self.assertEqual(changed, [slot.page])
