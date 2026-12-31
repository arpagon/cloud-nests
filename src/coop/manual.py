"""Letter family guide. All diagrams use the same boards and witnesses as play."""

from pathlib import Path

from reportlab.pdfbase.pdfmetrics import stringWidth

from . import layout, render
from .engine import choices, initial, outcome, owner, step
from .illustrations import place
from .render import (
    INK,
    PAPER,
    SOFT,
    TEAL,
    WHITE,
    arrow,
    begin,
    cal,
    canvas,
    dot,
    guide,
    icon,
    line,
    mission,
    rect,
    text,
)
from .schema import setup

W, H = 215.9, 279.4
PAGE_COUNT = 16
LESSONS = (
    "match",
    "arrows",
    "handoff",
    "two-tips",
    "prune",
    "bridge",
    "stop",
    "stock",
    "two-stops",
    "balance",
    "independent",
)
CHALLENGES = ("secret", "mirror", "detective", "reverse", "retell", "pause", "rain")
OPENING = 2  # Regular Flower, frog and cat.


def label(c, x, y, s, width, size=4, font="Bold", color=INK, align="left"):
    if stringWidth(s, font, size) > width:
        raise ValueError(f"Label too wide on page {c.getPageNumber()}: {s}")
    text(c, x, y, s, size, font, color, align)


def lines(s, width, size, font="Lato"):
    result = []
    current = ""
    for word in s.split():
        candidate = f"{current} {word}".strip()
        if stringWidth(candidate, font, size) > width:
            if stringWidth(word, font, size) > width:
                raise ValueError(f"Unbreakable word: {word}")
            result.append(current)
            current = word
        else:
            current = candidate
    return [*result, current]


def paragraph(c, s, x, y, w, bottom, size=4.1, font="Lato"):
    for row in lines(s, w, size, font):
        if y > bottom:
            raise ValueError(f"Paragraph too tall on page {c.getPageNumber()}: {s}")
        text(c, x, y, row, size, font)
        y += size * 1.4


def notes(c, entries, y=54, bottom=250, size=4.1, worlds=None):
    """Distribute slack between blocks; never silently shrink type or drop content."""
    x = 39 if worlds else 16
    width = 198 - x
    lead = size * 1.4
    rows = [lines(body, width, size) for _, body in entries]
    space = bottom - y - sum(7 + (len(r) - 1) * lead for r in rows)
    gap = min(17, space / (len(entries) - 1))
    if gap < 8:
        raise ValueError(f"Blocks too tall on page {c.getPageNumber()}: gap {gap:.1f}")
    for i, ((title, _), body) in enumerate(zip(entries, rows, strict=True)):
        if worlds:
            icon(c, "world", worlds[i], 25, y + 4, 8)
        label(c, x, y, title, width, 5.1, "Bold", TEAL)
        y += 7
        for row in body:
            text(c, x, y, row, size)
            y += lead
        y += gap - lead


def head(c, data, key):
    begin(c, H)
    section, title = data["headers"][key]
    n = c.getPageNumber()
    c.bookmarkPage(key)
    c.addOutlineEntry(title, key)
    label(c, 16, 21, f"{data['name'].upper()}    /    {section.upper()}", 162, 3.45, "Bold", TEAL)
    label(c, 16, 35, title, 162, 8.5)
    line(c, 16, 41, 199, 41, 0.56)
    icon(c, "role", (n - 1) % 4, 191, 27, 7.5)


def end(c, data):
    line(c, 16, 256, 199, 256, 0.3)
    label(c, 16, 263, data["footer"], 160, 3.1, "Bold", TEAL)
    text(c, 199, 263, f"{c.getPageNumber():02}", 3.5, "Bold", align="right")
    c.showPage()


def cover(c, d):
    begin(c, H)
    c.bookmarkPage("cover")
    c.addOutlineEntry(d["name"], "cover")
    rect(c, 16, 16, 183, 156, 12, PAPER, INK, 0.7)
    label(c, 107.5, 30, d["tagline"], 170, 3.8, "Bold", TEAL, "center")
    label(c, 107.5, 52, d["name"], 170, 17, align="center")
    if not place(c, "tree"):
        icon(c, "tree", None, 107.5, 104, 43)
    for j in range(4):
        if not place(c, f"guardian-{j}"):
            icon(c, "guardian", j, 44 if j < 2 else 171, 80 + 48 * (j % 2), 17)
    label(c, 107.5, 161, d["audience"], 171, 4.25, align="center")
    paragraph(c, d["story"], 17, 185, 180, 205, 4.55, "Bold")
    cal(c, 20, 238)
    cal(c, 197, 202, True)
    text(c, 20, 230, "50 mm", 3.7, "Bold")
    paragraph(c, d["scale"], 82, 216, 107, 250, 3.8)
    end(c, d)


def move(s, arm, row):
    (action,) = (a for a in choices(s) if a.arm == arm and a.row == row)
    return step(s, action)


def opening():
    """Return the decision, both legal continuations and the actual pruning action."""
    s = initial(setup(OPENING, n=2))
    decision = move(move(s, 0, 0), 0, 0)
    forks = [a for a in choices(decision) if a.arm == 0 and a.row >= 0]
    sun, drop = (step(decision, a) for a in forks)
    (prune,) = (a for a in choices(sun) if a.row < 0)
    if step(sun, prune) != decision:
        raise ValueError("Invalid pruning example")
    return decision, sun, drop, prune


def solved(m):
    """Replay in column order, including the balance constraint on Snowflake."""
    s = initial(setup(m))
    for pair in zip(*guide(m), strict=True):
        for arm, row in enumerate(pair):
            s = move(s, arm, row)
    if outcome(s) != "completed":
        raise ValueError(f"Incomplete guide: {m}")
    return s


def diagram(c, s, x, top, dx, dy, forks=()):
    """Each garden shows its own links. A double rim marks a planted seed."""
    cfg = s.setup
    b, t = cfg.board, cfg.target
    r = dy * 0.355
    for a, path in enumerate(s.paths):
        y = top + a * dy * 3.7
        for j, masks in enumerate(b.links[a]):
            for row, mask in enumerate(masks):
                for to in range(3):
                    if not mask & (1 << to):
                        continue
                    bridge = j == 2 and (row, to) == b.bridges[a]
                    planted = path[j : j + 2] == (row, to)
                    option = a == 0 and j == 1 and forks and row == path[-1]
                    stroke = 1.35 if planted else 0.85 if option else 0.24
                    line(
                        c,
                        x + j * dx,
                        y + row * dy,
                        x + (j + 1) * dx,
                        y + to * dy,
                        stroke,
                        INK,
                        (1, 0.75) if bridge else (),
                    )
        for j, roles in enumerate(b.roles[a]):
            u = x + j * dx
            for row, role in enumerate(roles):
                v = y + row * dy
                on = j < len(path) and path[j] == row
                dot(c, u, v, r, WHITE, INK, 0.85 if on else 0.21)
                if on:
                    dot(c, u, v, r - 0.9, WHITE, INK, 0.23)
                icon(c, "role", role, u, v, r * 0.63)
                if (j == 2 and t.stars[a] == row) or (j == 5 and t.end[a] == row):
                    icon(c, "star", None, u + r * 0.86, v - r * 0.8, r * 0.8)
                if a == 0 and j == 2 and row in forks:
                    badge(c, u + 5.2, v + (4.1 if row else -4.1), owner(cfg, role))
        u = x + dx * 5
        v = y + dy * t.end[a]
        arrow(c, u + r + 0.6, v, u + r + 4.7, v, 0.4)
        icon(c, "friend", 3 * a + t.end[a], u + r + 10.4, v, 4.8)


def badge(c, x, y, seat):
    dot(c, x, y, 2.7, INK)
    text(c, x, y + 1.1, "AB"[seat], 3.15, "Bold", WHITE, "center")


def first_move(c, d):
    head(c, d, "start")
    decision, sun, drop, prune = opening()
    for j, name in enumerate(d["powers"]):
        x = 17 + 46 * j
        badge(c, x + 2, 53, owner(decision.setup, j))
        icon(c, "role", j, x + 12, 53, 5.5)
        label(c, x + 20, 54.5, name, 24, 4.4)
    paragraph(c, d["first"], 16, 68, 182, 85, 4)
    rect(c, 16, 90, 118, 77, 4, SOFT)
    for top in (99, 137.85):
        for row in range(3):
            y = top + row * 10.5
            arrow(c, 19, y, 24, y, 0.4)
    diagram(c, decision, 30, 99, 16.7, 10.5, (sun.paths[0][-1], drop.paths[0][-1]))
    rect(c, 138, 90, 61, 77, 4, PAPER)
    label(c, 168.5, 100, d["prune"], 57, 4.3, align="center")
    # First show what is planted. Only the rightmost seed can return.
    for k, state in enumerate((sun, step(sun, prune))):
        y = 116 + k * 32
        path = state.paths[0]
        line(c, 150, y, 150 + 18 * (len(path) - 1), y, 1.25)
        for j, row in enumerate(path):
            x = 150 + 18 * j
            role = state.setup.board.roles[0][j][row]
            dot(c, x, y, 6.5, WHITE, INK, 0.95)
            icon(c, "role", role, x, y, 4.6)
    for sign in (-1, 1):
        line(c, 165, 130 - sign * 3, 171, 130 + sign * 3, 0.85)
    arrow(c, 186, 125, 186, 137)
    badge(c, 186, 148, owner(sun.setup, prune.role))
    notes(c, d["opening"], y=178, size=4)
    end(c, d)


def workshop(c, d):
    head(c, d, "materials")
    notes(c, d["materials"], size=4.05)
    end(c, d)

    head(c, d, "cuts")
    # Row-major panels and the 2 x 4 deck grid at quarter scale.
    for i in range(4):
        x, y = 21 + i % 2 * 27, 49 + i // 2 * 27
        rect(c, x, y, 26, 26, 1, SOFT, INK)
        text(c, x + 13, y + 15, str(i + 1), 6, "Bold", align="center")
        arrow(c, x + 21, y + 9, x + 21, y + 3, 0.4)
    sheets = layout.manifest()["sheets"]
    for j in range(4):
        panels = [s["page"] for s in sheets if s["kind"] == "board" and s["world"] == j]
        pages = f"{min(panels)}–{max(panels)}"
        y = 55 + 13.5 * j
        icon(c, "world", j, 89, y, 5.4)
        label(c, 98, y + 1.45, pages, 19, 4)
    rect(c, 139, 47, 42, 63, 0, PAPER, INK)
    for j in range(1, 4):
        y = 47 + 15.75 * j
        line(c, 139, y, 181, y)
    line(c, 160, 47, 160, 110)
    text(c, 47.5, 110, "360 × 360 mm", 3.65, "Bold", align="center")
    for slot, name in enumerate(sheets[4]["blocks"][0]["ids"]):
        if not name:
            continue
        x, y = 149.5 + 21 * (slot % 2), 54.875 + 15.75 * (slot // 2)
        if name == "card-27-f":
            icon(c, "guardian", 0, x, y, 5.6)
        elif name == "card-26-f":
            icon(c, "tree", None, x, y, 5.6)
        else:
            icon(c, "world", 0, x, y, 5.2)
    notes(c, d["cuts"], y=122, size=4)
    end(c, d)

    head(c, d, "stands")
    for x in (20, 60):
        rect(c, x, 52, 32, 37, 1, SOFT, INK)
        icon(c, "tree", None, x + 16, 70, 14)
        line(c, x + 16, 52 if x == 20 else 89, x + 16, 70.5, 0.75)
    arrow(c, 99, 70, 112, 70)
    line(c, 120, 70, 146, 70, 1)
    line(c, 133, 57, 133, 83, 1)
    line(c, 161, 86, 174, 53, 0.8)
    line(c, 174, 53, 187, 86, 0.8)
    line(c, 161, 86, 187, 86, 0.8)
    rect(c, 153, 90, 43, 5, 0, WHITE, INK, 0.23)
    for fold in (11, 43, 75):
        line(c, 153 + fold / 2, 90, 153 + fold / 2, 95, 0.28, INK, (0.8, 0.6))
    for x, s in zip((56, 133, 174), d["views"], strict=True):
        label(c, x, 102, s, 40, 3.6, align="center")
    notes(c, d["stands"], y=113, bottom=224, size=4)
    rect(c, 16, 230, 183, 21, 3, SOFT)
    label(c, 20, 238, d["origins"], 174, 3.85, "Bold", TEAL)
    for x, width, sheet in zip((20, 108, 161), (86, 51, 34), sheets[5:8], strict=True):
        blocks = sorted(sheet["blocks"], key=lambda b: (b["y"], b["x"]), reverse=True)
        coords = "   •   ".join(f"{b['x']}/{b['y']}" for b in blocks)
        label(c, x, 246, f"{sheet['id']}   {coords}", width, 3.8)
    end(c, d)


def rules(c, d):
    head(c, d, "setup")
    for j, (title, body) in enumerate(d["islands"]):
        y = 56 + 23 * j
        icon(c, "world", j, 29, y, 9.5)
        label(c, 46, y - 2, title, 152, 4.7)
        label(c, 46, y + 5, body, 152, 4.05, "Lato")
    notes(c, d["setup"], y=145, size=4)
    end(c, d)

    head(c, d, "map")
    c.saveState()
    c.translate(17, 48)
    rect(c, 0, 0, 84, 63, 4, PAPER, INK)
    cfg = setup(10)
    mission(c, cfg.board, cfg.target)
    c.restoreState()
    paragraph(c, d["example"], 108, 57, 89, 110)
    notes(c, d["map"], y=122, size=4)
    end(c, d)

    head(c, d, "together")
    notes(c, d["together"], size=4.25)
    end(c, d)


def practice(c, d):
    for key, first, last, islands in (
        ("basics", 0, 6, [0] * 6),
        ("advanced", 6, len(LESSONS), [1, 1, 2, 3, 0]),
    ):
        head(c, d, key)
        rect(c, 16, 47, 183, 24, 4, SOFT)
        paragraph(c, d[key], 21, 54, 173, 67, 4, "Bold")
        entries = [
            (f"{i + 1}   {title}", body)
            for i, (title, body) in enumerate(d["lessons"][first:last], first)
        ]
        notes(c, entries, y=82, size=4, worlds=islands)
        end(c, d)
    head(c, d, "charts")
    paragraph(c, d["legend"], 16, 51, 182, 63, 4)
    for i, title in enumerate(d["charts"]):
        x, y = 16 + 94 * (i % 2), 69 + 93 * (i // 2)
        rect(c, x, y, 89, 89, 4, SOFT if i in (0, 3) else PAPER)
        icon(c, "world", i, x + 9, y + 9, 6)
        label(c, x + 19, y + 10, title, 68, 4.4)
        diagram(c, solved(26 + i), x + 9, y + 22, 12.25, 10.25)
    end(c, d)

    head(c, d, "challenges")
    paragraph(c, d["optional"], 16, 51, 182, 63, 4)
    notes(c, d["challenges"], y=74, size=4)
    end(c, d)

    head(c, d, "faq")
    notes(c, d["faq"], size=4.15)
    end(c, d)


def answer(c, m, x, y):
    state = solved(m)
    t = state.setup.target
    rect(c, x, y, 88, 36, 3, PAPER, INK, 0.32)
    icon(c, "world", state.setup.board.world, x + 8, y + 18, 6)
    for a, path in enumerate(state.paths):
        cy = y + 10 + 16 * a
        for j, row in enumerate(path):
            cx = x + 18 + j * 9.4
            for r in range(3):
                dot(c, cx, cy + 4.2 * (r - 1), 0.5, INK)
            if j:
                line(c, cx - 9.4, cy + (path[j - 1] - 1) * 4.2, cx, cy + (row - 1) * 4.2, 0.64)
        for j, row in enumerate(path):
            cx, h = x + 18 + j * 9.4, cy + (row - 1) * 4.2
            if j == 5 or (j == 2 and t.stars[a] >= 0):
                icon(c, "star", None, cx, h, 2.8)
            else:
                dot(c, cx, h, 1.46, INK)
        icon(c, "friend", 3 * a + t.end[a], x + 78, cy, 5.7)


def manual(path):
    d = render.strings("manual", render.LANG)
    c = canvas(Path(path), W, H)
    for draw in (cover, first_move, workshop, rules, practice):
        draw(c, d)
    for key, first, last in (("early", 0, 10), ("moon", 10, 18), ("snow", 18, 26)):
        head(c, d, key)
        paragraph(c, d["solutions"], 16, 51, 182, 63, 3.9)
        for m in range(first, last):
            i = m - first
            y = 67 + 37.5 * (i // 2) if first == 0 else 75 + 45 * (i // 2)
            answer(c, m, 16 + 94 * (i % 2), y)
        end(c, d)
    c.save()
