"""A4 sticker imposition. All coordinates are page-relative mm, origin at top left."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from typing import NamedTuple


@dataclass(frozen=True, slots=True)
class Piece:
    id: str
    page: int
    x: int
    y: int
    w: int
    h: int


BLEED, GUTTER = 3, 4
SAFE_X, SAFE_Y, SAFE_W, SAFE_H = 10, 15, 190, 267
# Charge one gutter on the right and bottom; refund it at the sheet edges.
PAD = 2 * BLEED + GUTTER
BIN_W, BIN_H = SAFE_W + GUTTER, SAFE_H + GUTTER
TRIM = {
    **{f'panel-{f}-{q}': (180, 180) for f in range(8) for q in range(4)},
    **{f'card-{i}-{side}': (84, 63) for i in range(28) for side in 'fb'},
    **{f'token-{i}': (26, 26) for i in range(52)},
    **{f'tower-{i}': (88, 98) for i in range(2)},
    **{f'figure-{i}': (22, 86) for i in range(10)},
    **{f'ability-{i}': (48, 48) for i in range(4)},
    'track': (150, 34),
    'marker': (26, 26),
}


def mount_pairs() -> list[tuple[str, str]]:
    """Front/back IDs per shared core. Flip left/right about the vertical axis."""
    return [
        (f'panel-{f}-{q}', f'panel-{f + 4}-{q ^ 1}')
        for f in range(4) for q in range(4)
    ] + [(f'card-{i}-f', f'card-{i}-b') for i in range(28)]


def _piece(name, page, x, y):
    # Internal origins refer to the bleed box within the printable area.
    return Piece(name, page, SAFE_X + BLEED + x, SAFE_Y + BLEED + y, *TRIM[name])


def _fixed():
    for i in range(32):
        yield _piece(f'panel-{i // 4}-{i % 4}', i + 1, 2, 0)
        if i < 28:
            for col, side in enumerate('fb'):
                yield _piece(f'card-{i}-{side}', i + 1, 3 + 94 * col, 190)
        else:
            for j in range(10):
                yield _piece(f'token-{10 * (i - 28) + j}', i + 1,
                             7 + 36 * (j % 5), 190 + 36 * (j // 5))


class _Space(NamedTuple):
    page: int
    x: int
    y: int
    w: int
    h: int


def _shelf(items):
    """First-fit decreasing height. Never refill the space above a short item."""
    shelves = []
    bottoms = []
    for name, w, h in items:
        for i, slot in enumerate(shelves):
            if w <= slot.w and h <= slot.h:
                break
        else:
            page = next((j for j, y in enumerate(bottoms) if y + h <= BIN_H), len(bottoms))
            if page == len(bottoms):
                bottoms.append(0)
            slot = _Space(33 + page, 0, bottoms[page], BIN_W, h)
            bottoms[page] += h
            i = len(shelves)
            shelves.append(slot)
        yield _piece(name, slot.page, slot.x, slot.y)
        shelves[i] = slot._replace(x=slot.x + w, w=slot.w - w)


def _bssf(items):
    """Best short side, then long side. Split into two disjoint, reachable spaces."""
    free = []
    page = 32
    for name, w, h in items:
        fits = [(min(s.w - w, s.h - h), max(s.w - w, s.h - h), s)
                for s in free if w <= s.w and h <= s.h]
        if fits:
            slot = min(fits)[2]
            free.remove(slot)
        else:
            page += 1
            slot = _Space(page, 0, 0, BIN_W, BIN_H)
        p, x, y, width, height = slot
        yield _piece(name, p, x, y)
        dx, dy = width - w, height - h
        # Extend the greater residual across the full parent rectangle.
        if dx:
            free.append(_Space(p, x + w, y, dx, height if dx > dy else h))
        if dy:
            free.append(_Space(p, x, y + h, width if dy >= dx else w, dy))


def hand_cuts(sheet: list[Piece]) -> list[tuple[str, float]]:
    """Full-span rough cuts on one sheet, top/left subtree first, in page mm."""
    if len(sheet) < 2:
        return []
    # Any clear split works: restricting a slicing tree to a subset preserves it.
    for axis, size in [('y', 'h'), ('x', 'w')]:
        order = sorted(sheet, key=lambda piece: getattr(piece, axis))
        end = 0
        for i, piece in enumerate(order[:-1], 1):
            end = max(end, getattr(piece, axis) + getattr(piece, size))
            start = getattr(order[i], axis)
            if start - end >= PAD:
                return [(axis, (end + start) / 2)] + hand_cuts(order[:i]) + hand_cuts(order[i:])
    raise ValueError(f'no clear guillotine cut on sheet {sheet[0].page}')


def _sheets(pieces):
    sheets = defaultdict(list)
    for piece in pieces:
        sheets[piece.page].append(piece)
    return sheets


def validate(pieces: list[Piece]) -> None:
    """Fail closed before scoring: complete stock, placement, clearances and slicing."""
    if Counter(p.id for p in pieces) != Counter(TRIM.keys()):
        raise ValueError('missing, duplicate or unexpected piece')
    by_id = {p.id: p for p in pieces}
    for p in pieces:
        if (p.w, p.h) != TRIM[p.id]:
            raise ValueError(f'wrong trim or orientation: {p.id}')
        if not (SAFE_X + BLEED <= p.x <= SAFE_X + SAFE_W - BLEED - p.w and
                SAFE_Y + BLEED <= p.y <= SAFE_Y + SAFE_H - BLEED - p.h):
            raise ValueError(f'unsafe bleed: {p.id}')
        if p.page == 1 and p.y + p.h + BLEED > 274:
            raise ValueError('occupied calibration band')
    for front, back in mount_pairs():
        a, b = by_id[front], by_id[back]
        if front.startswith('card-') and a.page != b.page:
            raise ValueError(f'split card: {front}')
        if front.startswith('panel-') and (a.x, a.y) != (210 - b.x - b.w, b.y):
            raise ValueError(f'misaligned reverse: {front}')
    if any(by_id[p.id].page != p.page for p in _fixed()):
        raise ValueError('wrong board or strip page')
    sheets = _sheets(pieces)
    if set(sheets) != set(range(1, len(sheets) + 1)):
        raise ValueError('non-consecutive pages')
    for sheet in sheets.values():
        for a, b in combinations(sheet, 2):
            if max(b.x - a.x - a.w, a.x - b.x - b.w,
                   b.y - a.y - a.h, a.y - b.y - b.h) < PAD:
                raise ValueError(f'overlap or insufficient gutter: {a.id}, {b.id}')
        hand_cuts(sheet)


_METHODS = {'shelf': _shelf, 'bssf': _bssf}


def _candidate(method):
    pieces = list(_fixed())
    used = {p.id for p in pieces}
    items = [(name, w + PAD, h + PAD) for name, (w, h) in TRIM.items() if name not in used]
    items.sort(key=lambda item: (-item[2], -item[1]))
    pieces.extend(_METHODS[method](items))
    pieces.sort(key=lambda p: (p.page, p.y, p.x))
    validate(pieces)
    return pieces


def _score(pieces):
    sheets = _sheets(pieces)
    settings = sum(len(set(hand_cuts(sheet))) for sheet in sheets.values())
    waste = len(sheets) * SAFE_W * SAFE_H - sum(
        (p.w + 2 * BLEED) * (p.h + 2 * BLEED) for p in pieces
    )
    return len(sheets), settings, waste


def pack(method: str | None = None) -> list[Piece]:
    """Return the preferred validated imposition, or request 'shelf' or 'bssf'."""
    if method is not None:
        return _candidate(method)
    return min((_candidate(name) for name in _METHODS), key=_score)


def comparison() -> str:
    """Reproduce the measured rows in reports/packing.md."""
    rows = ['| Method | A4 sheets | Rough cuts | Settings | Unused safe mm² |',
            '|---|---:|---:|---:|---:|']
    for name in _METHODS:
        pieces = pack(name)
        pages, settings, waste = _score(pieces)
        rows.append(f'| {name} | {pages} | {len(pieces) - pages} | {settings} | {waste} |')
    return '\n'.join(rows)


if __name__ == '__main__':
    print(comparison())
