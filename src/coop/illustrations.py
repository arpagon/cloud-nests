"""Only decorative illustration slots can import pixels. No image model runs at build time."""

from pathlib import Path
from io import BytesIO
from hashlib import sha256
from functools import cache
import json
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.lib.units import mm
from . import art

# Slot, model-asset key and printable square (x,y,side in mm). No model-supplied geometry.
COVER = {
    "tree": ("tree", 64.5, 61, 86),
    **{
        f"guardian-{i}": (f"guardian-{i}", 27 if i < 2 else 154, 63 + 48 * (i % 2), 34)
        for i in range(4)
    },
}
BACK = {"tree": ("tree", 21, 10.5, 42)}
PRINTED = {k: v[-1] for k, v in COVER.items()}


def load(manifest, root):
    if manifest.get("version") != 1:
        raise ValueError("art schema")
    entries = manifest["approved"]
    if not entries.keys() <= PRINTED.keys():
        raise ValueError("unrecognized decorative slot")
    cast = {k for k in entries if k.startswith("guardian-")}
    if cast and len(cast) != 4:
        raise ValueError("review all four portraits as a set")
    assets = {}
    for key, info in entries.items():
        if any(not info.get(k) for k in ("model", "brief", "rights", "edits", "review", "sha256")):
            raise ValueError("missing provenance")
        p = root / (key + ".png")
        if p.is_symlink():
            raise ValueError("unapproved external asset")
        data = p.read_bytes()
        if sha256(data).hexdigest() != info["sha256"]:
            raise ValueError("changed asset")
        with Image.open(BytesIO(data)) as im:
            if (
                im.format != "PNG"
                or im.mode != "RGBA"
                or im.n_frames != 1
                or im.width != im.height
                or im.width > 4096
            ):
                raise ValueError("expected a single square RGBA PNG")
            if im.width * 25.4 / PRINTED[key] < 300:
                raise ValueError("below 300 effective ppi")
            alpha = im.getchannel("A")
            bounds = alpha.getbbox()
            if not bounds or min(bounds[:2]) < 2 or max(bounds[2:]) > im.width - 2:
                raise ValueError("empty or clipped art")
            # Composite against the two known flat papers before embedding. Avoid
            # page-wide transparency groups on home printer RIPs.
            assets[key] = {}
            for back, color in [(False, "#FFF9EC"), (True, "#E7F4F0")]:
                flat = Image.new("RGB", im.size, color)
                flat.paste(im, mask=alpha)
                assets[key][back] = ImageReader(flat)
    return assets


@cache
def approved():
    return load(json.loads(Path("spec/art.json").read_text()), Path("art/renders"))


def place(c, slot, back=False):
    if art.GRAY:
        return False
    key, x, y, d = (BACK if back else COVER)[slot]
    image = approved().get(key)
    if image is None:
        return False
    c.saveState()
    c.translate(x, y + d)
    c.scale(1, -1)
    path = c.beginPath()
    path.rect(0, 0, d, d)
    c.clipPath(path, stroke=0)
    c.drawImage(image[back], 0, 0, d, d)
    c.restoreState()
    return True


def audit_images(page, manual, gray):
    expected = []
    assets = {} if gray else approved()
    if manual and page.number == 0:
        expected = [(x, y, d) for key, x, y, d in COVER.values() if key in assets]
    if not manual and page.number < 28 and "tree" in assets:
        _, x, y, d = BACK["tree"]
        expected = [(110 + x, 208 + y, d)]
    images = page.get_image_info()
    if len(images) != len(expected):
        raise ValueError("unplanned raster")
    for image, (x, y, d) in zip(images, expected, strict=True):
        if max(abs(u / mm - v) for u, v in zip(image["bbox"], (x, y, x + d, y + d))) > 0.01:
            raise ValueError("misplaced raster")
        if min(image["width"], image["height"]) * 25.4 / d < 300:
            raise ValueError("insufficient resolution")
