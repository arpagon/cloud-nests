"""Seven chapters. Each cut and move is on the editing clock, not wall time."""

from math import sin, pi
from types import SimpleNamespace

from PIL import Image, ImageDraw
from coop import manual
from coop.engine import initial, choices
from coop.schema import X, Y, setup
from stage import (
    W,
    H,
    INK,
    WHITE,
    FOG,
    PALETTE,
    TEAL,
    PAPER,
    GOLD,
    MINT,
    put,
    board,
    label,
    vector,
    pen,
    icon,
    place_paths,
    replay,
    card,
    chip,
)

CHAPTERS = [0, 5, 10, 16, 21, 26, 32]


# Each entry is a cue start. Extra reading time comes from its own chapter.
def cuts(lang):
    times = list(range(0, 193, 6)) + [199, 206, 213, 220, 227, 233]
    shifts = {
        "en": {},
        "es": {
            2: 0.5,
            7: 0.5,
            9: -0.5,
            12: -0.5,
            13: 0.5,
            17: 0.5,
            19: 0.5,
            24: -0.5,
            29: 0.5,
            34: 0.5,
        },
        "pt": {
            2: 0.5,
            7: 0.5,
            9: -0.5,
            12: -0.5,
            13: 0.5,
            17: 0.5,
            19: 0.5,
            21: 0,
            24: -0.5,
            30: 0.5,
            34: 0.5,
        },
    }
    return [v + shifts[lang].get(k, 0) for k, v in enumerate(times)]


def panel(data, i):
    f = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(f)
    chapter = sum(i >= k for k in CHAPTERS)
    d.rectangle((0, 0, W, 95), fill=INK)
    d.rounded_rectangle((56, 24, 149, 73), 23, fill=GOLD)
    label(f, f"{chapter} / 7", (103, 48), 28, 80)
    label(f, data["tutorial"]["chapters"][chapter - 1], (548, 48), 42, 744, WHITE, weight="Heavy")
    label(f, data["name"], (1081, 48), 34, 295, GOLD)
    d.rectangle((0, 546, W, H), fill=INK)
    label(f, data["tutorial"]["cues"][i], (640, 626), 40, 1146, WHITE, 3)
    return f


def track(f, step):
    piece = SimpleNamespace(id="track", w=150, h=34)
    put(f, vector(150, 34, 600, lambda c: pen.other(c, piece)), 917, 414)
    x = 617 + 4 * (18 + 38 * step)
    ImageDraw.Draw(f).ellipse((x - 58, 356, x + 58, 472), outline=TEAL, width=8)
    icon(f, "tree", None, x, 320, 85)


def role_row(f, data, i):
    for j in range(4):
        x = 232 + j * 272
        d = ImageDraw.Draw(f)
        d.rounded_rectangle((x - 119, 126, x + 119, 518), 38, fill=PALETTE[j])
        icon(f, "guardian", j, x, 227, 182)
        icon(f, "role", j, x, 356, 72)
        label(f, data["roles"][j], (x, 416), 36, 205)
        if i == 8:
            for k in range(4):
                put(f, chip(j, 51), x + 52 * (k - 1.5), 474)
        else:
            seats = {6: "ABAB", 7: "ABCA", 29: "BABA"}
            label(f, seats[i][j], (x, 472), 46, 62, weight="Heavy")


def both(f, s, stars=True):
    x, y = 163, 108
    put(f, board(s.setup.board.world, 426), x + 213, y + 213)
    place_paths(f, s, 426 / 360, x, y, stars=stars)


def snowflake():
    s = initial(setup(18, 2))
    routes = pen.guide(18)
    for n in range(5):
        s = manual.move(s, n % 2, routes[n % 2][n // 2])
    assert tuple(map(len, s.paths)) == (3, 2)
    assert {(a.arm, a.row < 0) for a in choices(s)} == {(0, True), (1, False)}
    return s


def static(data, i, states):
    f = panel(data, i)
    d = ImageDraw.Draw(f)
    if i in (0, 26, 31):
        icon(f, "tree", None, 640, 311, 438)
        for k in range(6) if i == 31 else (2, 5):
            x = 232 if k < 3 else 1048
            y = 320 if i != 31 else 184 + k % 3 * 136
            icon(f, "friend", k, x, y, 214 if i != 31 else 136)
    elif i == 1:
        icon(f, "world", 0, 330, 300, 330)
        label(f, data["worlds"][0], (330, 480), 44, 475)
        for j in range(8):
            x = 586 + j % 4 * 135
            y = 132 + j // 4 * 206
            d.rounded_rectangle((x, y, x + 118, y + 168), 8, fill=WHITE, outline=INK, width=4)
            label(f, f"A{j + 1:02}", (x + 59, y + 84), 38, 109)
    elif i == 2:
        decision = manual.opening()[0]
        assert states[2] == decision
        d.rounded_rectangle((100, 120, 753, 522), 12, fill=WHITE, outline=INK, width=4)
        put(
            f,
            vector(112, 78, 545, lambda c: manual.diagram(c, decision, 7, 9, 16.7, 10.5, (0, 1))),
            425,
            320,
        )
        label(f, data["paper"][0], (970, 278), 56, 345)
        label(f, "A / B", (970, 378), 48, 325, TEAL)
    elif i == 3:
        tile = board(0, 406)
        for k in range(4):
            x, y = k % 2 * 203, k // 2 * 203
            f.paste(
                tile.crop((x, y, x + 203, y + 203)),
                (145 + x + 10 * (k % 2), 113 + y + 10 * (k // 2)),
            )
        icon(f, "world", 0, 900, 254, 216)
        label(f, "A01 + A02", (900, 395), 42, 450)
        label(f, "A03 + A04", (900, 462), 42, 450)
    elif i in (4, 27, 28):
        both(f, states[0], False)
        if i == 28:
            for j in range(4):
                for k in range(4):
                    put(f, chip(j, 86), 785 + k * 95, 179 + j * 95)
        else:
            for j in range(6):
                icon(f, "friend", j, 670 + 80 * j, 176, 84)
            track(f, int(i == 27))
    elif i == 5:
        for k in range(5):
            put(f, card(k, 192), 204 + k * 218, 218)
        for k in range(3):
            x = 258 + k * 202
            d.rounded_rectangle((x, 342, x + 180, 477), 8, fill=WHITE, outline=INK, width=4)
        put(f, vector(84, 63, 202, lambda c: pen.card(c, 26)), 987, 410)
    elif i in (6, 7, 8, 29):
        role_row(f, data, i)
    elif i in (9, 30, 32, 33, 34, 35, 36, 37):
        m = {30: 1, 32: 5, 33: 5, 34: 10, 35: 18, 36: 18}.get(i, 2)
        s = snowflake() if i == 36 else initial(setup(m, 2))
        both(f, s)
        if i == 36:
            for a in range(2):
                label(f, str(len(s.paths[a])), (943, 213 + a * 213), 94, 140)
                for k in range(len(s.paths[a])):
                    role = s.setup.board.roles[a][k][s.paths[a][k]]
                    put(f, chip(role, 60), 697 + k * 64, 213 + a * 213)
        else:
            put(f, card(m, 444), 907, 306)
            label(f, data["worlds"][s.setup.board.world], (907, 502), 34, 452)
    elif i in (16, 17, 18, 19):
        both(f, states[3])
        for a in range(2):
            x = 785 + a * 233
            d.ellipse((x - 66, 140, x + 66, 272), fill=MINT if a == 0 else FOG)
            label(f, "AB"[a], (x, 206), 62, 110)
            for k in range(2):
                put(f, chip(a + 2 * k, 88), x - 50 + 100 * k, 339)
        label(f, "?" if i != 18 else "A   →   B   →   A", (903, 450), 57, 515, TEAL)
    else:
        raise ValueError(i)
    return f


# Cues with an enlarged view and one or more changes to a single arm.
# Each state number is the index *after* a legal action in the witnessed game.
MOVES = {
    10: (0, [1]),
    11: (0, [2]),
    12: (0, []),
    13: (0, []),
    14: (0, [3]),
    15: (0, []),
    20: (1, [4]),
    21: (0, []),
    22: (0, [5]),
    23: (0, [6]),
    24: (0, [7, 8, 9]),
    25: (1, [10, 11, 12, 13, 14]),
}


def closeup(data, i, states, n, a, moving=None, p=0):
    f = panel(data, i)
    scale = 2.5
    dx, dy = 52, 96 - a * 450
    f.paste(board(0, 900).crop((0, 450 * a, 900, 450 * a + 450)), (dx, 96))
    place_paths(f, states[n], scale, dx, dy, (a,))
    d = ImageDraw.Draw(f)
    x, y = 1083, 318
    if i in (12, 13):
        for r in (0, 1):
            cx, cy = dx + X[2] * scale, dy + Y[a][r] * scale
            d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), outline=TEAL, width=7)
            icon(f, "role", r, x - 32, 218 + r * 166, 94)
            label(f, "AB"[r], (x + 63, 218 + r * 166), 53, 67)
    elif i == 15:
        assert states[n].setup.board.bridges[0] == (0, 1)
        for j, r in ((2, 0), (3, 1)):
            cx, cy = dx + X[j] * scale, dy + Y[0][r] * scale
            d.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), outline=TEAL, width=6)
        for k in range(6):
            cx, cy = x - 60 + 24 * k, y - 50 + 20 * k
            d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=INK)
    elif i == 21:
        for j in (1, 2):
            cx, cy = dx + X[j] * scale, dy + Y[a][0] * scale
            d.ellipse(
                (cx - 46, cy - 46, cx + 46, cy + 46), outline=TEAL if j == 2 else INK, width=6
            )
        label(f, "?", (x, y), 81, 148)
    else:
        focus = moving or (5 if i == 22 else n)
        ref = states[3] if focus == 5 else states[focus]
        path = ref.paths[a]
        j, r = len(path) - 1, path[-1]
        role = ref.setup.board.roles[a][j][r]
        d.rounded_rectangle((979, 152, 1188, 483), 28, fill=PALETTE[role])
        label(f, "AB"[role % 2], (x, 203), 50, 163)
        icon(f, "guardian", role, x, 312, 130)
        label(f, data["roles"][role], (x, 427), 35, 190)
        if moving is not None:
            # Lift from the state AFTER returning the tip. All other moves start unplanted.
            q = 1 - p if moving == 5 else p
            u, v = dx + X[j] * scale, dy + Y[a][r] * scale
            put(f, chip(role, 70), x + (u - x) * q, y + (v - y) * q - 96 * sin(pi * q))
    return f


def shots(data, lang):
    """Yield (image, frame count) at 24 fps. Hold text while pieces move."""
    states = replay()
    times = cuts(lang)
    n = 0
    for i, (start, stop) in enumerate(zip(times, times[1:])):
        length = round(24 * (stop - start))
        if i not in MOVES:
            yield static(data, i, states), length
            continue
        arm, moves = MOVES[i]
        for j, m in enumerate(moves):
            assert m == n + 1
            width = length // len(moves)
            for k in range(18):
                t = k / 18
                yield closeup(data, i, states, m if m == 5 else n, arm, m, t * t * (3 - 2 * t)), 1
            n = m
            yield (
                closeup(data, i, states, n, arm),
                width - 18 + (length % len(moves) if j == 0 else 0),
            )
        if not moves:
            yield closeup(data, i, states, n, arm), length
    assert n == len(states) - 1
