"""A tabletop stage. Draw the pieces with the same pen as the print edition."""

from functools import cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import pymupdf
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas

from coop import render as pen
from coop.art import INK, WHITE, GOLD, MINT, CREAM, FOG, PALETTE
from coop.engine import initial, step, owner, legal, choices, outcome
from coop.schema import X, Y, setup, Action

CACHE = Path(".cache/films")
OUT = Path("build/films")
W, H = 1280, 720
TEAL = "#145F60"
PAPER = "#FFFAEF"


def prepare(lang):
    CACHE.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    pen.select_language(lang)
    pen.canvas(CACHE / "font-registration.pdf", 1, 1)


@cache
def face(size, weight="Bold"):
    return ImageFont.truetype(str(pdfmetrics.getFont(weight).face.filename), size)


def label(image, text, center, size, width, color=INK, lines=1, weight="Bold"):
    """Fit whole words only. Refuse a cut that needs tiny type."""
    glyphs = pdfmetrics.getFont(weight).face.charToGlyph
    if any(not glyphs.get(ord(ch)) for ch in text):
        raise ValueError(text)
    ctx = ImageDraw.Draw(image)
    for pt in range(size, max(17, int(0.7 * size)), -1):
        font = face(pt, weight)
        rows = [""]
        for word in text.split():
            trial = (rows[-1] + " " + word).strip()
            if font.getlength(trial) <= width:
                rows[-1] = trial
            else:
                rows.append(word)
        if len(rows) <= lines and max(map(font.getlength, rows)) <= width:
            break
    else:
        raise ValueError(text)
    x, y = center
    for i, row in enumerate(rows):
        cy = y + (i - (len(rows) - 1) / 2) * pt * 1.22
        left, top, right, bottom = ctx.textbbox((x, cy), row, font=font, anchor="mm")
        if left < 0 or right > image.width or top < 0 or bottom > image.height:
            raise ValueError(text)
        ctx.text((x, cy), row, font=font, fill=color, anchor="mm")


def vector(w, h, width, draw):
    data = BytesIO()
    c = Canvas(data, pagesize=(w, h), invariant=1)
    c.translate(0, h)
    c.scale(1, -1)
    c.setLineJoin(1)
    c.setLineCap(1)
    draw(c)
    c.save()
    with pymupdf.open(stream=data.getvalue(), filetype="pdf") as doc:
        pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(width / w, width / w), alpha=True)
        # MuPDF stores premultiplied alpha, unlike ordinary PNG.
        return Image.frombytes("RGBa", (pix.width, pix.height), pix.samples).convert("RGBA")


def put(image, item, x, y):
    image.paste(item, (round(x - item.width / 2), round(y - item.height / 2)), item)


@cache
def sprite(kind, i, size):
    return vector(100, 100, size, lambda c: pen.icon(c, kind, i, 50, 50, 46))


def icon(image, kind, i, x, y, size):
    put(image, sprite(kind, i, size), x, y)


@cache
def chip(role, size):
    def draw(c):
        pen.dot(c, 14, 14, 13, WHITE, INK, 0.4)
        pen.dot(c, 14, 14, 12, INK)
        pen.dot(c, 14, 14, 9.35, WHITE)
        for x, y in ((3.3, 14), (24.7, 14), (14, 3.3), (14, 24.7)):
            pen.dot(c, x, y, 0.71, WHITE)
        pen.icon(c, "role", role, 14, 14, 8.9)

    return vector(28, 28, size, draw)


@cache
def board(world, width):
    return vector(360, 360, width, lambda c: pen.trellis(c, world))


@cache
def card(m, width):
    def draw(c):
        pen.rect(c, 0, 0, 84, 63, 5, PAPER, INK, 0.7)
        cfg = setup(m)
        pen.mission(c, cfg.board, cfg.target)

    return vector(84, 63, width, draw)


def replay():
    """A face-up Flower deal. Every landing and return, including the ad, is replayed."""
    s = initial(setup(2, 2))
    states = [s]
    moves = (
        [(0, 0)] * 3
        + [(1, 0)]
        + [(0, r) for r in (-1, 1, 1, 1, 2)]
        + [(1, r) for r in (0, 0, 1, 1, 2)]
    )
    for arm, row in moves:
        (a,) = (a for a in choices(s) if (a.arm, a.row) == (arm, row))
        assert a in legal(s, owner(s.setup, a.role))
        s = step(s, a)
        states.append(s)
    assert s.setup.target.end == (2, 2) and outcome(s) == "completed"
    assert [s.setup.board.roles[0][k][0] for k in range(3)] == [3, 2, 0]
    assert Action(0, 1, 1) in legal(states[2], 1)
    assert Action(0, -1, 2) not in choices(states[3])
    assert states[5].paths[0] == states[2].paths[0]
    return states


def place_paths(image, s, scale, dx, dy, arms=(0, 1), stars=True):
    for a in arms:
        path = s.paths[a]
        if stars and len(path) < 3 and s.setup.target.stars[a] >= 0:
            icon(
                image,
                "star",
                None,
                dx + X[2] * scale,
                dy + Y[a][s.setup.target.stars[a]] * scale,
                round(29 * scale),
            )
        if stars and len(path) < 6:
            icon(
                image,
                "star",
                None,
                dx + X[-1] * scale,
                dy + Y[a][s.setup.target.end[a]] * scale,
                round(29 * scale),
            )
        for j, r in enumerate(path):
            put(
                image,
                chip(s.setup.board.roles[a][j][r], round(28 * scale)),
                dx + X[j] * scale,
                dy + Y[a][r] * scale,
            )


__all__ = ["PALETTE", "GOLD", "CREAM", "FOG", "MINT"]
