"""Nidos de nube — local prototype drawings, in a y-up millimetre canvas.

Each drawing owns a 200-unit square centred at (0, 0). A drawing's radius
scales that square, not the caller's line widths or subsequent objects.
"""

from contextlib import contextmanager
from functools import cache
from math import cos, pi, sin

from reportlab.lib.colors import HexColor

GRAY = False
INK = "#302B48"
PALETTE = GOLD, BLUE, GREEN, CORAL = ("#FFC438", "#58BFF1", "#72CD85", "#FF8166")
WORLDS = PINK, PERSIMMON, LILAC, ICE = ("#FF90AE", "#FF9751", "#AE96F1", "#70D9E4")
PURPLE = "#AE83F6"
WHITE = "#FFFFFF"
CREAM = "#FFF4D8"
BUTTER = "#FFE999"
PEACH = "#FFD6AF"
BLUSH = "#FFAC99"
ROSE = "#FFDEDE"
MINT = "#CBF2D8"
PINE = "#359384"
FOG = "#DDF5FF"
SLATE = "#65739D"
CINNAMON = "#C87B57"
BARK = "#94515B"
HONEY = "#F6AE67"


@cache
def _paint(hex_code, gray):
    if gray:
        if hex_code == INK:
            hex_code = "#242424"
        elif hex_code in (WHITE, CREAM, ROSE, MINT, FOG, PEACH, BUTTER):
            hex_code = WHITE
        elif hex_code in (BARK, SLATE, PINE, CINNAMON):
            hex_code = "#D5D5D5"
        else:
            hex_code = "#EDEDED"
    return HexColor(hex_code)


@contextmanager
def _frame(c, x, y, r):
    c.saveState()
    try:
        c.translate(x, y)
        c.scale(r / 100, r / 100)
        c.setLineCap(1)
        c.setLineJoin(1)
        c.setDash()
        yield _Pen(c, r)
    finally:
        c.restoreState()


class _Pen:
    def __init__(self, c, radius):
        self.c = c
        self.r = radius

    def _style(self, fill, width, stroke):
        if width:
            self.c.setStrokeColor(_paint(INK if GRAY else stroke, GRAY))
            # Keep fine lines printable at token size, light at centrepiece size.
            self.c.setLineWidth(max(0.20, min(0.88, width * self.r / 100)) * 100 / self.r)
        if fill:
            self.c.setFillColor(_paint(fill, GRAY))
        return dict(stroke=int(bool(width)), fill=int(bool(fill)))

    def path(self, fill, width, start, *segments, stroke=INK):
        """Pairs are line ends; sextets are two controls and a cubic end."""
        p = self.c.beginPath()
        p.moveTo(*start)
        for segment in segments:
            if len(segment) == 2:
                p.lineTo(*segment)
            else:
                p.curveTo(*segment)
        if fill:
            p.close()
        self.c.drawPath(p, **self._style(fill, width, stroke))

    def oval(self, fill, width, x, y, rx, ry=None, stroke=INK):
        ry = rx if ry is None else ry
        self.c.ellipse(x - rx, y - ry, x + rx, y + ry, **self._style(fill, width, stroke))

    def line(self, width, start, *segments, stroke=INK):
        self.path(None, width, start, *segments, stroke=stroke)

    def dot(self, x, y, r, color=INK):
        self.oval(color, 0, x, y, r)


def _polar(angle, distance):
    return sin(angle) * distance, cos(angle) * distance


def star(c, x, y, r):
    with _frame(c, x, y, r) as p:
        tips = [_polar(i * pi / 5, 93 if i % 2 == 0 else 47) for i in range(10)]
        p.path(PURPLE, 12, *tips)
        p.path(WHITE, 0, (-47, 17), (-20, 20), (-30, 7))


def role(c, i, x, y, r):
    with _frame(c, x, y, r) as p:
        if i == 0:  # Eight little paddles, with open paper between the rays.
            for k in range(8):
                a = k * pi / 4
                p.line(16, _polar(a, 72), _polar(a, 91))
            p.oval(GOLD, 12, 0, 0, 47)
        elif i == 1:
            p.path(BLUE, 12, (3, 93), (11, 64, 69, 16, 69, -23),
                   (69, -111, -69, -111, -69, -23), (-69, 17, -18, 59, 3, 93))
            p.path(WHITE, 0, (-35, 0), (-61, -26, -44, -60, -21, -56),
                   (-8, -48, -41, -39, -35, 0))
        elif i == 2:
            p.path(GREEN, 12, (78, 83), (32, 59, -94, 64, -59, -48),
                   (40, -106, 83, -8, 78, 83))
            p.line(12, (-83, -85), (-51, -36, 3, 11, 38, 37))
            p.line(10, (-31, -27), (11, -29))
        elif i == 3:  # A single unbroken gust curling back on itself.
            p.path(CORAL, 9, (-92, -30), (-30, -50, 54, -49, 54, 16),
                   (54, 71, -24, 68, -24, 24), (-24, 3, 3, 1, 11, 25),
                   (29, -22, -49, -38, -55, 19), (-64, 102, 88, 117, 88, 14),
                   (88, -79, -35, -95, -92, -30))
        else:
            raise IndexError(i)


def _eye(p, x, y, r):
    p.oval(INK, 0, x, y, r, r * 1.13)
    p.dot(x - 0.27 * r, y + 0.39 * r, r * 0.31, WHITE)


def _cheeks(p, dx, y, r):
    for side in (-1, 1):
        p.oval(BLUSH, 0, side * dx, y, r, r * 0.55)


def _nose(p, y):
    p.path(INK, 0, (0, y - 6), (-28, y + 14, 28, y + 14, 0, y - 6))
    p.line(4, (-14, y - 9), (-12, y - 16, -3, y - 15, 0, y - 6),
           (3, y - 15, 12, y - 16, 14, y - 9))


def _owl(p):
    p.path(CINNAMON, 7, (-76, 76), (-33, 48), (0, 60, 32, 57, 76, 77),
           (69, 36), (111, -18, 71, -79, 0, -79), (-71, -79, -111, -18, -69, 36))
    for s in (-1, 1):
        p.oval(CREAM, 5, 36 * s, -3, 39, 44)
        _eye(p, 34 * s, 0, 20)
        p.line(4, (s * 17, -54), (s * 11, -61), (s * 5, -54))
    p.path(GOLD, 5, (0, -13), (15, -22), (0, -40), (-15, -22))


def _bunny(p):
    p.path(WHITE, 7, (-51, 15), (-96, 114, -22, 123, -13, 28), (12, 28),
           (22, 125, 115, 92, 67, 51), (52, 61), (50, 14),
           (103, -27, 65, -83, 0, -83), (-64, -83, -102, -27, -51, 15))
    p.path(PINK, 0, (-40, 25), (-71, 96, -37, 91, -26, 27))
    p.path(PINK, 0, (25, 27), (33, 61, 37, 72, 45, 67), (38, 24))
    p.line(4, (52, 61), (46, 69))
    _cheeks(p, 46, -39, 12)
    for s in (-1, 1):
        _eye(p, 32 * s, -18, 9)
    _nose(p, -33)


def _frog(p):
    p.path(GREEN, 7, (-79, 12), (-98, 73, -36, 92, -15, 49), (15, 49),
           (36, 92, 98, 73, 79, 12), (122, -40, 65, -72, 0, -72),
           (-65, -72, -122, -40, -79, 12))
    for s in (-1, 1):
        p.oval(WHITE, 5, s * 47, 36, 23)
        _eye(p, s * 44, 33, 12)
        p.dot(9 * s, 3, 3.3)
    _cheeks(p, 62, -7, 16)
    p.path(INK, 4, (-44, -17), (0, -27, 31, -21, 44, -17), (27, -56, -25, -57, -44, -17))
    p.oval(BLUSH, 0, 0, -36, 16, 5)


def _fox(p):
    p.path(PERSIMMON, 7, (-94, -17), (-72, 17), (-78, 87), (-29, 52),
           (-6, 56, 5, 56, 29, 52), (78, 87), (72, 17), (94, -17),
           (62, -19, 34, -65, 0, -79), (-34, -65, -62, -19, -94, -17))
    for s in (-1, 1):
        p.path(INK, 0, (s * 64, 60), (s * 62, 28), (s * 42, 43))
    p.path(CREAM, 0, (-84, -14), (-44, -5, -24, -20, 0, -40),
           (24, -20, 44, -5, 84, -14), (49, -26, 29, -62, 0, -75),
           (-29, -62, -49, -26, -84, -14))
    for s in (-1, 1):
        p.line(4, (s * 84, -14), (s * 44, -5, s * 24, -20, 0, -40))
        p.line(7, (s * 22, -3), (s * 30, 12, s * 41, 12, s * 47, -2))
    p.oval(INK, 0, 0, -42, 14, 10)


def _penguin(p):
    p.path(SLATE, 7, (-17, 71), (-42, 93), (-15, 90), (1, 79), (24, 93), (19, 70),
           (64, 64, 75, 20, 77, -15), (82, -104, -82, -104, -77, -15),
           (-75, 20, -64, 64, -17, 71))
    p.path(WHITE, 5, (0, 15), (28, 64, 64, 24, 61, -25),
           (56, -78, -56, -78, -61, -25), (-64, 24, -28, 64, 0, 15))
    for s in (-1, 1):
        _eye(p, s * 30, -8, 10)
    _cheeks(p, 40, -28, 10)
    p.path(GOLD, 5, (-18, -24), (-9, -12, 9, -12, 18, -24), (0, -39))


def _cat(p):
    p.path(BUTTER, 7, (-73, 3), (-68, 72), (-26, 43), (0, 50, 17, 47, 26, 43),
           (68, 72), (73, 3), (100, -99, -100, -99, -73, 3))
    for s in (-1, 1):
        p.path(BLUSH, 0, (s * 58, 51), (s * 59, 25), (s * 40, 38))
        p.line(5, (s * 54, -25), (s * 93, -16))
        p.line(5, (s * 52, -38), (s * 90, -46))
        p.line(7, (s * 18, 41), (s * 15, 25))
        _eye(p, s * 32, -11, 10)
    p.line(8, (0, 42), (0, 19))
    _nose(p, -26)


def friend(c, i, x, y, r):
    with _frame(c, x, y, r) as p:
        (_owl, _bunny, _frog, _fox, _penguin, _cat)[i](p)


def _cap(p, i):
    # Each crown has a different profile, even without its enamel badge.
    if i == 0:
        p.path(GOLD, 4, (-66, 21), (-90, 66, -59, 88, -30, 75),
               (-18, 102, 17, 102, 30, 75), (59, 88, 90, 66, 66, 21))
        p.path(BUTTER, 4, (-70, 33), (-106, 21, -85, 7, -63, 10),
               (0, 16, 53, 12, 63, 10), (85, 7, 106, 21, 70, 33))
    elif i == 1:
        p.path(BLUE, 4, (-66, 14), (-67, 77, 5, 103, 45, 92),
               (38, 62, 74, 56, 66, 14), (23, 24, -48, 25, -66, 14))
        p.oval(FOG, 3, 55, 73, 12)
        p.oval(FOG, 3, -64, 57, 8)
    elif i == 2:
        p.path(GREEN, 4, (-71, 10), (-67, 54, -64, 98, 14, 93),
               (45, 91, 68, 86, 79, 94), (82, 71, 70, 19, 57, 9),
               (42, 13, 5, 30, -71, 10))
        p.line(3, (42, 57), (61, 66, 72, 80, 78, 92))
        p.line(3, (54, 65), (52, 78))
    else:
        p.path(CORAL, 4, (-66, 16), (-91, 67, -37, 99, 15, 86),
               (50, 77, 66, 78, 78, 91), (81, 76, 73, 64, 63, 55),
               (71, 53, 81, 54, 89, 59), (81, 33, 69, 27, 62, 16))
        p.line(3, (44, 49), (55, 51, 57, 52, 63, 55))
    p.oval(WHITE, 3.5, 0, 50, 36)


def guardian(c, i, x, y, r):
    with _frame(c, x, y, r) as p:
        cloth = PALETTE[i]
        face = (PEACH, HONEY, CINNAMON, CREAM)[i]
        for s in (-1, 1):
            p.oval(BARK, 4, s * 23, -84, 16, 11)
            # Leaf-shaped ears and a different mitten salute for each sprite.
            p.path(PINE, 4, (s * 43, -24), (s * 83, -23),
                   (s * 75, -3, s * 64, -2, s * 50, 0))
            up = i in ((1, 3) if s < 0 else (2, 3))
            hx, hy = (73 * s, -42) if up else (58 * s, -67)
            p.path(cloth, 4, (s * 27, -36), (s * 43, -35, hx, hy + 11, hx, hy + 8),
                   (hx, hy - 7), (s * 55, hy - 11, s * 37, -61, s * 25, -55))
            p.oval(face, 4, hx, hy, 11)
        p.path(cloth, 4, (-30, -32), (-37, -50, -49, -62, -46, -74),
               (-21, -86, 21, -86, 46, -74), (49, -62, 37, -50, 30, -32))
        p.path(CREAM, 3, (-18, -56), (18, -56), (19, -80, -19, -80, -18, -56))
        p.line(2.6, (-4, -54), (-15, -44))
        p.path(GREEN, 2.6, (-5, -54), (-5, -40, 12, -44, 13, -43), (10, -52, 6, -54, -5, -54))
        p.oval(face, 4, 0, -2, 62, 43)
        _cheeks(p, 41, -17, 10)
        for s in (-1, 1):
            if i == 3 and s == 1:
                p.line(4, (17, -9), (20, -2, 30, -2, 33, -9))
            elif i == 0:
                p.line(4, (s * 17, -9), (s * 19, 1, s * 30, 1, s * 33, -9))
            else:
                _eye(p, s * 26, -6, 7)
        if i in (0, 3):
            p.path(INK, 2, (-10, -16), (10, -16), (9, -32, -9, -32, -10, -16))
        else:
            p.line(3.5, (-8, -18), (-5, -24, 5, -24, 8, -18))
        _cap(p, i)
    # Draw in mm again so the fine-line floor applies to the badge itself.
    role(c, i, x, y + 0.50 * r, 0.31 * r)


def _flower(p, x, y, r, color, w, angle=0):
    # A continuous scalloped contour rather than five intersecting circles.
    def pt(k, d):
        a = angle + k * 2 * pi / 5
        return x + sin(a) * r * d, y + cos(a) * r * d

    lobes = [(*pt(k - 0.55, 1.34), *pt(k + 0.55, 1.34), *pt(k + 0.5, 0.55))
             for k in range(5)]
    p.path(color, w, pt(-0.5, 0.55), *lobes)
    p.oval(GOLD, w * 0.85, x, y, r * 0.30)


def world(c, i, x, y, r):
    with _frame(c, x, y, r) as p:
        accent = WORLDS[i]
        p.path(HONEY, 6, (-88, -45), (-60, -77), (-33, -73), (-13, -94),
               (37, -86), (50, -69), (69, -68), (88, -45))
        p.line(5, (-32, -73), (-42, -55))
        p.oval(MINT, 6, 0, -43, 91, 15)
        if i == 0:
            p.line(7, (0, -42), (0, 7))
            for s in (-1, 1):
                p.path(GREEN, 5, (0, -39), (4 * s, -17, 39 * s, -9, 53 * s, -10),
                       (43 * s, -35, 32 * s, -40, 0, -39))
            _flower(p, 0, 38, 56, accent, 6)
        elif i == 1:
            p.path(CREAM, 7, (-20, 19), (-21, -16, -52, -42, 0, -42),
                   (52, -42, 21, -16, 20, 19))
            p.path(accent, 7, (-71, 17), (-61, 114, 61, 114, 71, 17),
                   (77, -13, -77, -13, -71, 17))
            for xx, yy, rr in ((-32, 31, 11), (2, 58, 13), (33, 26, 9)):
                p.oval(WHITE, 4, xx, yy, rr)
        elif i == 2:
            p.path(accent, 7, (19, 91), (-20, 66, -11, 6, 61, 13),
                   (43, -57, -67, -41, -65, 31), (-64, 69, -27, 105, 19, 91))
        else:
            for k in range(6):
                a = pi * k / 3
                dx, dy = sin(a), cos(a)
                p.line(8, (0, 30), (dx * 62, 30 + dy * 62))
                for s in (-1, 1):
                    p.line(7, (dx * 35, 30 + dy * 35),
                           (dx * 51 + s * dy * 19, 30 + dy * 51 - s * dx * 19))
            p.oval(accent, 6, 0, 30, 15)


def _grove(p):
    # The grove rests on a cloud. Leave the space under each bough open.
    p.path(FOG, 1.8, (-51, -91), (-88, -95, -77, -70, -62, -73),
           (-59, -61, -47, -63, -43, -69), (-27, -57, 30, -53, 44, -70),
           (53, -60, 67, -61, 68, -71), (85, -69, 90, -89, 64, -89),
           (55, -97, 42, -97, 32, -91), (15, -100, -5, -98, -13, -94),
           (-28, -99, -47, -98, -51, -91))
    p.path(WHITE, 0, (-68, -83), (-64, -70, -55, -80, -54, -75),
           (-51, -66, -46, -64, -37, -77), (27, -75), (49, -82, 58, -52, 66, -75),
           (70, -77, 76, -71, 79, -81), (58, -90, -32, -96, -68, -83))
    p.oval(MINT, 0, 1, -80, 56, 8)
    p.path(HONEY, 2.1, (-45, -79), (-18, -67, -13, -45, -22, -27),
           (-34, -19, -73, -25, -75, 11), (-65, 15),
           (-62, -6, -48, -8, -34, -7), (-45, 1, -48, 10, -48, 21), (-39, 23),
           (-39, 7, -29, 2, -13, -4), (-5, 9, -17, 24, -18, 30), (5, 36),
           (15, 28, 13, 6, 10, -4), (28, -3, 38, 10, 39, 23), (49, 19),
           (48, 7, 44, 1, 38, -6), (60, -7, 64, 0, 69, 16), (77, 15),
           (77, -22, 57, -18, 34, -22), (9, -27, 17, -64, 46, -79),
           (21, -84, -24, -84, -45, -79))
    p.path(CINNAMON, 0, (9, -7), (37, 1, 33, 15, 46, 15),
           (42, -4, 25, -8, 27, -13), (35, -19, 63, -13, 69, -4),
           (57, -25, 31, -14, 21, -27), (9, -38, 19, -65, 40, -79),
           (23, -81), (6, -70, 5, -53, 7, -40), (11, -19, -8, -18, 9, -7))
    p.line(1.3, (-62, -8), (-48, -20, -31, -11, -18, -21),
           (-11, -26, -11, -31, -10, -35), stroke=BARK)
    p.line(1.2, (-14, -13), (-3, -7, -1, 1, -2, 12), stroke=BARK)
    p.line(1.2, (-27, -73), (-21, -68, -17, -61, -15, -54), stroke=BARK)
    # Round attic window above a little turquoise plank door.
    p.oval(BARK, 1.5, 0, -29, 9)
    p.oval(BUTTER, 1.1, 0, -29, 6.5)
    p.line(1.2, (-6, -29), (6, -29))
    p.line(1.2, (0, -23), (0, -35))
    p.path(PINE, 1.9, (-12, -81), (-12, -59), (-12, -41, 12, -41, 12, -59), (12, -81))
    for x in (-6, 0, 6):
        p.line(1, (x, -80), (x, -49 if x else -46))
    p.oval(GOLD, 1.2, 6, -67, 2.8)
    p.oval(CREAM, 1.6, 0, -82, 17, 3)
    for s in (-1, 1):
        p.path(PINE, 1.6, (s * 29, -79), (s * 25, -72, s * 31, -60, s * 39, -58),
               (s * 40, -65, s * 39, -70, s * 36, -74),
               (s * 41, -68, s * 51, -68, s * 56, -69), (s * 50, -78, s * 41, -83, s * 29, -79))
        _flower(p, s * 28, -75, 8, PINK if s == 1 else BUTTER, 1.2, -s * 0.24)


def _nest(p):
    for x, y, color in ((-48, 5, ICE), (-39, 1, FOG), (-55, 0, CREAM)):
        p.oval(color, 1.5, x, y, 5, 7)
        p.dot(x - 1.3, y + 2, 1, SLATE)
        p.dot(x + 1.2, y + 0.4, 0.7, SLATE)
    p.path(GOLD, 1.7, (-65, 1), (-49, -1, -36, 0, -29, 2),
           (-29, -14, -59, -17, -65, 1))
    p.line(1.3, (-61, -4), (-49, -7, -39, -5, -31, -3))
    p.line(1.2, (-53, -1), (-46, -7))
    p.line(1.2, (-44, 0), (-39, -5))


def _sprig(p, x, y, angle):
    a = angle * pi / 180

    def point(u, v):
        return x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)

    p.path(GREEN, 1.1, (x, y), (*point(-7, 4), *point(-4, 10), *point(0, 12)),
           (*point(4, 7), *point(6, 4), x, y))


def _canopy(p):
    p.path(MINT, 2.1, (-76, 4), (-101, 3, -103, 41, -77, 46),
           (-83, 66, -61, 84, -40, 74), (-35, 99, 4, 107, 19, 82),
           (34, 96, 60, 88, 62, 67), (82, 69, 95, 52, 87, 36),
           (111, 16, 86, -7, 68, 3), (59, -3, 46, 0, 42, 11),
           (32, 3, 16, 4, 8, 16), (-1, 7, -17, 6, -27, 18),
           (-34, 12, -51, 12, -58, 19), (-61, 7, -68, 4, -76, 4))
    p.path(WHITE, 0, (-91, 23), (-91, 39, -79, 41, -68, 41),
           (-79, 62, -58, 78, -37, 67), (-29, 98, 6, 99, 17, 73),
           (35, 90, 57, 80, 55, 59), (87, 68, 86, 36, 77, 31),
           (93, 29, 90, 6, 73, 11), (62, 13, 61, 19, 61, 23),
           (54, 17, 38, 16, 34, 24), (28, 17, 13, 18, 6, 26),
           (-11, 16, -24, 27, -26, 34), (-41, 25, -56, 29, -62, 35),
           (-63, 17, -84, 11, -91, 23))
    # A garland that dips, doubles back and breaks into small clusters.
    p.line(1.6, (-77, 21), (-65, 66, -22, 82, 16, 52),
           (38, 31, 64, 33, 68, 49), stroke=PINE)
    p.line(1.5, (-48, 44), (-28, 20, 9, 41, 18, 58), (26, 74, 39, 76, 46, 66), stroke=PINE)
    for x, y, angle in ((-76, 28, 51), (-57, 52, -41), (-28, 63, 26), (-4, 56, -14),
                        (8, 41, -64), (35, 40, 52), (51, 39, -45), (62, 39, 21),
                        (-33, 36, -34), (-16, 34, 37), (22, 65, 10), (34, 67, -28)):
        _sprig(p, x, y, angle)
    for x, y, r, color in ((-76, 27, 10, BUTTER), (-53, 49, 15, PINK), (-32, 33, 9, LILAC),
                          (-17, 65, 17, CORAL), (3, 41, 12, PINK), (31, 65, 12, BUTTER),
                          (46, 35, 16, PINK), (70, 49, 8, LILAC), (76, 21, 9, BUTTER)):
        _flower(p, x, y, r, color, 1.55, x / 22)
    for x, y, r in ((-63, 60, 2.2), (-58, 65, 1.3), (-47, 29, 2), (-37, 54, 1.8),
                    (-8, 29, 2.3), (12, 69, 2.5), (17, 75, 1.5), (25, 27, 2),
                    (30, 22, 1.2), (46, 56, 2.3), (66, 24, 1.8)):
        p.oval(GOLD, 0.9, x, y, r)


def tree(c, x, y, r):
    with _frame(c, x, y, r) as p:
        for dx, dy, color in ((-73, -28, ICE), (-47, -43, PINK), (47, -39, GOLD), (77, -25, LILAC)):
            p.line(1.2, (dx, 20), (dx, dy))
            p.path(color, 1.5, (dx, dy), (dx - 20, dy - 24, dx + 20, dy - 24, dx, dy))
            p.dot(dx - 2, dy - 10, 1.7, WHITE)
            p.oval(CREAM, 1.1, dx, dy + 2, 2.6)
        _grove(p)
        _nest(p)
        _canopy(p)
