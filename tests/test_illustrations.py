import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from hashlib import sha256
import pymupdf
import numpy as np
from PIL import Image, ImageDraw
from coop import illustrations as ill
from coop.manual import manual
from coop.render import MANUAL, SHEETS, stickers
from coop.preflight import raster, clip


class SlotTests(unittest.TestCase):
    def test_reject_unexpected(self):
        for key in ("panel-1", "role", "guardian-0"):
            with self.assertRaises(ValueError):
                ill.load(dict(version=1, approved={key: {}}), Path("."))

    def test_only_whitelisted_ink_changes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            png = root / "tree.png"
            entry = dict(
                model="test", brief="fixture", rights="internal", edits="circle", review="fixture"
            )
            spec = dict(version=1, approved=dict(tree=entry))
            for pixels in (320, 1050):
                image = Image.new("RGBA", (pixels, pixels))
                ImageDraw.Draw(image).ellipse((8, 8, pixels - 8, pixels - 8), fill="#BB3500")
                image.save(png)
                entry["sha256"] = sha256(png.read_bytes()).hexdigest()
                if pixels < 1000:
                    with self.assertRaisesRegex(ValueError, "300"):
                        ill.load(spec, root)
            deck = ill.load(spec, root)
            entry["sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "changed"):
                ill.load(spec, root)
            for file, draw in [(MANUAL, manual), (SHEETS, stickers)]:
                original = root / file
                alt = root / ("test-" + file)
                with patch.object(ill, "approved", return_value={}):
                    draw(original)
                with patch.object(ill, "approved", return_value=deck):
                    draw(alt)
                    with pymupdf.open(original) as a, pymupdf.open(alt) as b:
                        for i in [0, 1] if file == MANUAL else [0, 10, 27, 28, 32]:
                            ill.audit_images(b[i], file == MANUAL, False)
                            diff = np.any(raster(a[i]) != raster(b[i]), axis=-1)
                            if i == 0 or (file == SHEETS and i < 28):
                                self.assertTrue(diff.any())
                                region = (64, 60, 87, 88) if file == MANUAL else (130, 218, 44, 44)
                                clip(diff, *region)[:] = False
                            if diff.any():
                                y, x = np.where(diff)
                                self.fail(
                                    (file, i, x.min() / 5, x.max() / 5, y.min() / 5, y.max() / 5)
                                )
