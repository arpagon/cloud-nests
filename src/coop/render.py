"""Deterministic, millimeter-native print proofs. All layout coordinates from top left."""

from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from . import art, layout, illustrations
from .schema import catalog, setup, X, Y, NEST

LANG = "en"
LANGUAGES = ("en", "es", "pt")


def select_language(lang):
    global LANG
    if lang not in LANGUAGES:
        raise ValueError("unknown locale")
    LANG = lang


def strings(module, lang=None):
    return json.loads((Path("locales") / (lang or LANG) / f"{module}.json").read_text("utf-8"))


def filenames(lang):
    return tuple(f"cloud-nests-{lang}-{part}.pdf" for part in ("manual-letter", "components-a4"))


INK = art.INK
WHITE = "#FFFFFF"
PAPER = "#FFF9EC"
SOFT = "#E7F4F0"
TEAL = "#19685F"
GOLD = "#FFCC65"
BLACK = "#242424"


def paint(code):
    if art.GRAY:
        code = (
            BLACK if code in (INK, TEAL, BLACK) else WHITE if code in (WHITE, PAPER) else "#EEEEEE"
        )
    return HexColor(code)


def fill(c, color):
    c.setFillColor(paint(color))


def pen(c, width, color=INK):
    c.setStrokeColor(paint(color))
    c.setLineWidth(width)


def rect(c, x, y, w, h, r=0, bg=WHITE, border=None, sw=0.36):
    if bg:
        fill(c, bg)
    if border:
        pen(c, sw, border)
    c.roundRect(x, y, w, h, r, fill=int(bool(bg)), stroke=int(bool(border)))


def dot(c, x, y, r, bg=WHITE, border=None, sw=0.4):
    if bg:
        fill(c, bg)
    if border:
        pen(c, sw, border)
    c.circle(x, y, r, fill=int(bool(bg)), stroke=int(bool(border)))


def line(c, x, y, u, v, w=0.4, col=INK, dash=()):
    c.saveState()
    pen(c, w, col)
    c.setDash(dash)
    c.line(x, y, u, v)
    c.restoreState()


def arrow(c, x, y, u, v, w=0.6):
    from math import atan2, cos, sin

    line(c, x, y, u, v, w)
    a = atan2(v - y, u - x)
    for d in (-0.6, 0.6):
        line(c, u, v, u - 3 * cos(a + d), v - 3 * sin(a + d), w)


def icon(c, name, i, x, y, r):
    c.saveState()
    c.translate(x, y)
    c.scale(1, -1)
    f = getattr(art, name)
    if i is None:
        f(c, 0, 0, r)
    else:
        f(c, i, 0, 0, r)
    c.restoreState()


def text(c, x, y, s, sz=4, font="Lato", col=INK, align="left"):
    face = pdfmetrics.getFont(font).face
    missing = [ch for ch in s if not face.charToGlyph.get(ord(ch))]
    if missing:
        raise ValueError(f"missing glyphs: {missing!r}")
    c.saveState()
    c.translate(x, y)
    c.scale(1, -1)
    fill(c, col)
    c.setFont(font, sz)
    {"left": c.drawString, "center": c.drawCentredString, "right": c.drawRightString}[align](
        0, 0, s
    )
    c.restoreState()


def canvas(path, w, h):
    for key, font in (("Lato", "Regular"), ("Bold", "Bold"), ("Heavy", "Black")):
        if key not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(key, str(Path("fonts") / f"Lato-{font}.ttf")))
    c = Canvas(
        str(path),
        pagesize=(w * mm, h * mm),
        invariant=1,
        pageCompression=1,
        initialFontName="Lato",
    )
    meta = strings("print")
    c.setAuthor("arpagon")
    c.setTitle(meta["title"] + " | " + Path(path).stem)
    c.setCatalogEntry("Lang", meta["locale"])
    return c


def begin(c, h):
    c.translate(0, h * mm)
    c.scale(mm, -mm)
    c.setLineJoin(1)
    c.setLineCap(1)


def cal(c, x, y, vertical=False):
    c.saveState()
    c.translate(x, y)
    if vertical:
        c.rotate(90)
    line(c, 0, 0, 50, 0, 0.24)
    for i in range(11):
        a = 1 if i % 5 == 0 else 0.48
        line(c, 5 * i, -a, 5 * i, a, 0.25)
    c.restoreState()


def guide(m, bridge=True):
    solutions = json.loads(Path("reports/solutions.json").read_text())
    return next(t["guide"] for t in solutions if t["id"] == m and t["bridge"] == bridge)


def cloud(c, x, y, r):
    for u, v, k in [(-0.53, 0.08, 0.36), (-0.06, -0.12, 0.5), (0.48, 0.1, 0.33)]:
        dot(c, x + u * r, y + v * r, k * r, WHITE)
    rect(c, x - 0.58 * r, y + 0.08 * r, 1.16 * r, 0.34 * r, 0.12 * r, WHITE)


def trellis(c, f):
    boards, _, lessons = catalog()
    b = boards[f]
    tint = art.WORLDS[b.world]
    g = guide(f - 4 + 26) if b.lesson else None
    rect(c, -4, -4, 368, 368, 0, ("#FFF0E8", "#FFF3DA", "#EEE9FF", "#E3F7FA")[b.world])
    for k in range(12):
        cloud(c, 20 + k * 28, 10 + (k % 3) * 3, 9 + k % 4)
        cloud(c, 20 + k * 28, 346 - (k % 3) * 3, 9 + k % 4)
    for arm, ys in enumerate(Y):
        y0 = ys[0]
        rect(c, 7, y0 - 23, 346, 140, 18, WHITE, INK, 0.55)
        rect(c, 10, y0 - 20, 340, 134, 16, PAPER)
        # continuous straight tracks and one non-crossing diagonal per row gap
        for j, hop in enumerate(b.links[arm]):
            for row, mask in enumerate(hop):
                for v in range(3):
                    if not (mask >> v & 1):
                        continue
                    special = j == 2 and (row, v) == b.bridges[arm]
                    a, h, x, z = X[j], ys[row], X[j + 1], ys[v]
                    if special:
                        line(c, a, h, x, z, 1.45, INK, (2.6, 3.0))
                    else:
                        line(c, a, h, x, z, 2.2, TEAL)
                        line(c, a, h, x, z, 0.65, WHITE)
        for row, y in enumerate(ys):
            arrow(c, 17, y, 29, y, 1)
            line(c, X[-1], y, NEST, y, 1.3, INK)
            dot(c, NEST, y, 12, WHITE, INK, 0.6)
            icon(c, "friend", arm * 3 + row, NEST, y, 9.3)
            for j, x in enumerate(X):
                selected = g and g[arm][j] == row
                dot(c, x, y, 15.1, tint, INK, 0.55)
                dot(c, x, y, 13.3, WHITE, INK, 0.32)
                icon(c, "role", b.roles[arm][j][row], x, y, 9)
                if selected:
                    dot(c, x - 10, y - 10, 4, WHITE, INK, 0.4)
                    dot(c, x - 10, y - 10, 2.6, INK)
                if b.lesson and (
                    (j == 2 and lessons[b.world].stars[arm] == row)
                    or (j == 5 and lessons[b.world].end[arm] == row)
                ):
                    icon(c, "star", None, x + 11, y - 10, 5)
        # mirrored visual keys away from seams; lesson face also carries an open-book cue
        rail = 166 if arm == 0 else 194
        for x in (24, 336):
            icon(c, "world", b.world, x, rail, 9)
            if b.lesson:
                u = x + 18 if x < 180 else x - 18
                for v in (-1, 1):
                    rect(c, u + 3.3 * v - 3.3, rail - 4.5, 6.6, 9, 1, WHITE, INK, 0.46)
                    dot(c, u + 3.3 * v, rail, 1.35, INK)
        for x in (95, 265):
            cloud(c, x, rail, 11)
            for side in (-1, 1):
                for i in range(3):
                    dot(c, x + side * (16 + i * 7), rail, 1.3 - i * 0.27, INK)


def mission(c, b, t):
    icon(c, "world", b.world, 42, 11, 7.8)
    # each strip shows all six columns and the actual destination
    for arm in (0, 1):
        y = 27 + arm * 19
        rect(c, 6, y - 8.4, 72, 16.8, 6, WHITE, INK, 0.38)
        for j in range(6):
            for row in range(3):
                x, h = 12 + j * 8.8, y + (row - 1) * 5
                marked = (j == 2 and t.stars[arm] == row) or (j == 5 and t.end[arm] == row)
                if marked:
                    icon(c, "star", None, x, h, 3.15)
                else:
                    dot(c, x, h, 0.82, INK)
        arrow(c, 60, y, 64, y, 0.4)
        icon(c, "friend", 3 * arm + t.end[arm], 70.5, y, 5.7)


def card(c, i, side="f"):
    if side != "f":
        raise ValueError("blank card backs only")
    rect(c, 0, 0, 84, 63, 0, PAPER)
    rect(c, 3, 3, 78, 57, 6, None, INK, 0.52)
    if i < 26:
        cfg = setup(i)
        mission(c, cfg.board, cfg.target)
    elif i == 26:
        icon(c, "tree", None, 42, 31, 24)
        for j in range(6):
            icon(c, "friend", j, 14 + 56 * (j // 3), 16 + 15 * (j % 3), 6.4)
    else:
        for j in range(4):
            icon(c, "guardian", j, 15 + j * 18, 13, 7.2)
            icon(c, "role", j, 15 + j * 18, 25, 4.4)
            for k in range(4):
                dot(c, 10.5 + j * 18 + k * 3, 32, 1.1, INK)
        for j in range(6):
            dot(c, 12 + j * 9, 46, 3.3, WHITE, INK)
        for j in (2, 5):
            icon(c, "star", None, 12 + j * 9, 46, 3)
        arrow(c, 60, 46, 65, 46)
        icon(c, "friend", 0, 71, 46, 5)


def other(c, p):
    kind, _, num = p.id.partition("-")
    i = int(num or "0")
    w, h = p.w, p.h
    rect(c, -3, -3, w + 6, h + 6, 0, PAPER)
    if kind in ("token", "marker"):
        dot(c, 13, 13, 13, WHITE, INK, 0.35)
        # A planted seed must not disappear against the matching board symbol.
        dot(c, 13, 13, 12.0, INK)
        dot(c, 13, 13, 9.35, WHITE)
        for x, y in ((2.3, 13), (13, 2.3), (23.7, 13), (13, 23.7)):
            dot(c, x, y, 0.71, WHITE)
        if kind == "marker":
            icon(c, "tree", None, 13, 13, 8.8)
        elif i < 48:
            icon(c, "role", i % 4, 13, 13, 8.9)
        else:
            # A removable paper center is optional. Four small stars survive the cut.
            dot(c, 13, 13, 12.2, WHITE, INK, 0.3)
            for dx, dy in ((0, -9.7), (0, 9.7), (-9.7, 0), (9.7, 0)):
                icon(c, "star", None, 13 + dx, 13 + dy, 2.35)
            rect(c, 6, 6, 14, 14, 0, None, INK, 0.29)
            icon(c, "star", None, 13, 13, 5.8)
    elif kind == "figure":
        for v in (0, 1):
            c.saveState()
            if v:
                c.translate(22, 86)
                c.rotate(180)
            # bottom-up after folding: top of each character faces the center fold
            c.translate(22, 54)
            c.rotate(180)
            icon(c, "guardian" if i < 4 else "friend", i if i < 4 else i - 4, 11, 27, 7)
            c.restoreState()
        for y in (11, 43, 75):
            line(c, 0, y, 22, y, 0.31, INK, (1, 1))
        for y in (5, 81):
            line(c, 6, y, 16, y, 0.5)
    elif kind == "ability":
        rect(c, 3, 3, 42, 42, 7, WHITE, INK, 0.5)
        icon(c, "guardian", i, 24, 18, 13)
        icon(c, "role", i, 24, 37, 6)
    elif kind == "tower":
        icon(c, "tree", None, 44, 49, 39.5)
        # two opposite slots; actual width follows measured core thickness
        y = 0 if i == 0 else 98
        line(c, 44, y, 44, 49, 0.3, INK, (2, 0.85))
        for u in (-0.5, 0.5):
            line(c, 44 + u, y, 44 + u, 49, 0.19)
    elif kind == "track":
        for j in range(4):
            x = 18 + 38 * j
            dot(c, x, 17, 13.5, WHITE, INK)
            if j == 0:
                icon(c, "role", 2, x, 17, 7)
            else:
                for k in range(j):
                    icon(c, "star", None, x + 6 * (k - (j - 1) / 2), 17, 3.3)
            if j < 3:
                arrow(c, x + 15, 17, x + 23, 17)


def draw_piece(c, p):
    c.saveState()
    c.translate(p.x, p.y)
    w, h = p.w, p.h
    path = c.beginPath()
    bleed = 3 if p.id.startswith("panel-") else 0
    path.rect(-bleed, -bleed, w + 2 * bleed, h + 2 * bleed)
    c.clipPath(path, stroke=0)
    if bleed:
        _, face, q = p.id.split("-")
        c.translate(-180 * (int(q) % 2), -180 * (int(q) // 2))
        trellis(c, int(face))
    elif p.id.startswith("card-"):
        _, i, side = p.id.split("-")
        card(c, int(i), side)
    else:
        other(c, p)
    c.restoreState()


def grid(c, block, pieces):
    x, y = block["x"], block["y"]
    w, h = block["cell"]
    cols = block["columns"]
    rows = len(block["ids"]) // cols
    right, bottom = x + cols * w, y + rows * h
    rect(c, x - 3, y - 3, right - x + 6, bottom - y + 6, bg=PAPER)
    for name in block["ids"]:
        if name:
            draw_piece(c, pieces[name])
    # Put shared trim marks on the perimeter only. Interior art must survive
    # both possible cut orders. The manual also gives distances from trim.
    for sw, color in ((0.55, WHITE), (0.21, INK)):
        for i in range(cols + 1):
            u = x + i * w
            for v, sign in ((y, -1), (bottom, 1)):
                line(c, u, v + sign * 0.8, u, v + sign * 2.65, sw, color)
        for j in range(rows + 1):
            v = y + j * h
            for u, sign in ((x, -1), (right, 1)):
                line(c, u + sign * 0.8, v, u + sign * 2.65, v, sw, color)


def stickers(path):
    pieces = {p.id: p for p in layout.pack()}
    labels = strings("print")
    c = canvas(path, 210, 297)
    for sheet in layout.manifest()["sheets"]:
        begin(c, 297)
        for block in sheet["blocks"]:
            grid(c, block, pieces)
        title = labels[sheet["kind"]]
        key = sheet["id"]
        if sheet["world"] is not None:
            world = labels["worlds"][sheet["world"]]
            title = labels["group"].format(world=world, kind=title)
        if sheet["kind"] == "board":
            q = int(sheet["blocks"][0]["ids"][0].rsplit("-", 1)[1])
            for i in range(4):
                rect(
                    c,
                    16 + 10 * (i % 2),
                    218 + 10 * (i // 2),
                    9,
                    9,
                    1,
                    INK if i == q else WHITE,
                    INK,
                )
            text(c, 42, 225, labels["corners"][q], 5, "Heavy")
            text(c, 42, 234, labels["blank"], 3.7)
            cal(c, 15, 253)
            cal(c, 192, 216, True)
            text(c, 15, 262, "50 mm   /   100 %", 3, "Bold")
        text(c, 13, 281, key, 3.1, "Heavy")
        text(c, 105, 281, title, 3, "Bold", align="center")
        text(c, 190, 281, labels["up"], 3, "Bold", align="right")
        arrow(c, 195, 281, 195, 277.8, 0.36)
        c.showPage()
    c.save()
    return [
        vars(p)
        if hasattr(p, "__dict__")
        else {k: getattr(p, k) for k in ("page", "id", "x", "y", "w", "h")}
        for p in pieces.values()
    ]


def render(root="dist", lang="en", gray=False):
    from hashlib import sha256
    from .manual import manual

    for row in Path("fonts/SHA256SUMS").read_text().splitlines():
        digest, name = row.split()
        if sha256(Path(name).read_bytes()).hexdigest() != digest:
            raise ValueError("font checksum mismatch")
    illustrations.approved.cache_clear()
    root = Path(root)
    root.mkdir(exist_ok=True, parents=True)
    previous = LANG, art.GRAY
    select_language(lang)
    art.GRAY = gray
    book, sheets = filenames(lang)
    try:
        stickers(root / sheets)
        manual(root / book)
    finally:
        select_language(previous[0])
        art.GRAY = previous[1]
    return root / book, root / sheets
