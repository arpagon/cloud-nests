"""Single-sided A4 cut map. All coordinates are mm from the upper left, pages from 1."""

from collections import Counter
from dataclasses import dataclass
from itertools import groupby
import json
from pathlib import Path
from typing import NamedTuple


@dataclass(frozen=True, slots=True)
class Piece:
    id: str
    page: int
    x: float
    y: float
    w: int
    h: int


BLEED = 3
SAFE_X, SAFE_Y, SAFE_W, SAFE_H = 10, 15, 190, 267
TRIM = {
    **{f"panel-{f}-{q}": (180, 180) for f in range(4) for q in range(4)},
    **{f"card-{i}-f": (84, 63) for i in range(28)},
    **{f"token-{i}": (26, 26) for i in range(52)},
    **{f"tower-{i}": (88, 98) for i in range(2)},
    **{f"figure-{i}": (22, 86) for i in range(10)},
    **{f"ability-{i}": (48, 48) for i in range(4)},
    "track": (150, 34),
    "marker": (26, 26),
}


def mount_pairs() -> list[tuple[str, str]]:
    """No paired faces: even the decks use unprinted backing."""
    return []


def manifest() -> dict:
    """Return a fresh copy; the cut map is shared by all languages."""
    data = json.loads(Path("spec/manufacturing.json").read_text(encoding="utf-8"))
    if data["version"] != 1:
        raise ValueError("unknown manufacturing edition")
    return data


class Cut(NamedTuple):
    axis: str
    position: float
    start: float
    end: float


def replacement_plan(card: Piece) -> list[Cut]:
    """Cut one replacement without processing the rest of the deck sheet."""
    if not card.id.startswith("card-") or card.id not in TRIM:
        raise ValueError("expected a card front")
    x, y = card.x, card.y
    return [
        Cut("y", y + card.h, 0, 210),
        Cut("y", y, 0, 210),
        Cut("x", x + card.w, y, y + card.h),
        Cut("x", x, y, y + card.h),
    ]


def cut_plan(sheet: dict, required: set[str] | None = None) -> list[Cut]:
    """Full-span strokes, including perimeter trim, not curves, folds or stopped slots.

    Keep the original top and left as references until each band/block is free.
    Inside a block use multiples of the cell size from its trimmed top and left.
    """
    cuts = []
    bottom = SAFE_Y + SAFE_H
    blocks = sorted(sheet["blocks"], key=lambda b: (b["y"], b["x"]), reverse=True)
    for b in blocks:
        if b["columns"] < 1 or not b["ids"] or len(b["ids"]) % b["columns"]:
            raise ValueError("incomplete grid")
        if b["x"] < SAFE_X + BLEED or b["y"] < SAFE_Y + BLEED:
            raise ValueError("unsafe grid origin")
    for y, group in groupby(blocks, key=lambda b: b["y"]):
        band = list(group)
        height = max(b["cell"][1] * (len(b["ids"]) // b["columns"]) for b in band)
        if y + height + BLEED > bottom:
            raise ValueError("overlapping bands")
        cuts.extend([Cut("y", y + height, 0, 210), Cut("y", y, 0, 210)])
        bottom = y - BLEED
        right = SAFE_X + SAFE_W
        for block in band:
            x, cols, ids = block["x"], block["columns"], block["ids"]
            w, h = block["cell"]
            rows = len(ids) // cols
            if x + cols * w + BLEED > right:
                raise ValueError("overlapping blocks")
            cuts.extend([Cut("x", x + cols * w, y, y + height), Cut("x", x, y, y + height)])
            right = x - BLEED
            if rows * h < height:
                cuts.append(Cut("y", y + rows * h, x, x + cols * w))
            for col in range(cols - 1, 0, -1):
                cuts.append(Cut("x", x + col * w, y, y + rows * h))
            for col in range(cols):
                left = x + col * w
                for row in range(1, rows):
                    # No need to split a pair of unused slots in a column.
                    below = row * cols + col
                    pair = (ids[below - cols], ids[below])
                    if any(name and (required is None or name in required) for name in pair):
                        cuts.append(Cut("y", y + row * h, left, left + w))
    return cuts


def _expand(sheet):
    for block in sheet["blocks"]:
        w, h = block["cell"]
        for index, name in enumerate(block["ids"]):
            if name is not None:
                row, col = divmod(index, block["columns"])
                x, y = block["x"] + col * w, block["y"] + row * h
                yield Piece(name, sheet["page"], x, y, w, h)


def _sheets(method):
    sheets = manifest()["sheets"]
    if method == "dense":
        # Control: same stock, trim and slot order, but no world boundaries.
        ids = [f"card-{i}-f" for i in range(28)] + [None] * 4
        for sheet in sheets:
            if sheet["kind"] == "cards":
                sheet["blocks"][0]["ids"] = ids[:8]
                del ids[:8]
    elif method not in (None, "grouped"):
        raise ValueError(f"unknown deck plan: {method}")
    return sheets


def _validate(pieces, sheets):
    if Counter(p.id for p in pieces) != Counter(TRIM.keys()):
        raise ValueError("missing, duplicate or unexpected piece")
    if {p.page for p in pieces} != set(range(1, 24)):
        raise ValueError("wrong page range")
    for p in pieces:
        if (p.w, p.h) != TRIM[p.id]:
            raise ValueError(f"wrong trim or orientation: {p.id}")
        if not (
            SAFE_X + BLEED <= p.x <= SAFE_X + SAFE_W - BLEED - p.w
            and SAFE_Y + BLEED <= p.y <= SAFE_Y + SAFE_H - BLEED - p.h
        ):
            raise ValueError(f"unsafe bleed: {p.id}")
    backing = {
        "board": "rigid",
        "cards": "opaque",
        "chips": "rigid",
        "tree": "rigid",
        "tents": "flexible",
    }
    for page, sheet in enumerate(sheets, 1):
        if sheet["page"] != page or sheet["id"] != f"A{page:02}":
            raise ValueError("unstable sheet ID")
        if sheet["backing"] != backing.get(sheet["kind"]):
            raise ValueError(f"wrong backing on {sheet['id']}")
        cut_plan(sheet)
        actual = {p for p in pieces if p.page == page}
        if sheet["kind"] in ("board", "cards"):
            panel = sheet["kind"] == "board"
            prefix = "panel-" if panel else "card-"
            if len(sheet["blocks"]) != 1 or any(not p.id.startswith(prefix) for p in actual):
                raise ValueError("mixed stock")
            block = sheet["blocks"][0]
            if (block["columns"], len(block["ids"])) != ((1, 1) if panel else (2, 8)):
                raise ValueError("incorrect grid")
        if set(_expand(sheet)) != actual:
            raise ValueError(f"wrong piece, page or cut position on {sheet['id']}")


def validate(pieces: list[Piece], method: str | None = None) -> None:
    """Check an independently supplied inventory against the dimensioned plan."""
    _validate(pieces, _sheets(method))


def pack(method: str | None = None) -> list[Piece]:
    """Return the release plan by default; 'dense' is a comparison only."""
    sheets = _sheets(method)
    pieces = [piece for sheet in sheets for piece in _expand(sheet)]
    _validate(pieces, sheets)
    return pieces


def comparison(method: str = "grouped") -> dict:
    """Compare like-for-like builds. Save unneeded dense cards for the extension."""
    first, last = manifest()["jobs"]["flower"]
    needed = {p.id for p in pack() if first <= p.page <= last}
    sheets = _sheets(method)
    start = [s for s in sheets if any(p.id in needed for p in _expand(s))]
    extension = [s for s in sheets if s not in start]
    first_cuts = sum(len(cut_plan(s, needed)) for s in start)
    all_cuts = sum(len(cut_plan(s)) for s in sheets)
    return {
        "flower": ([s["page"] for s in start], first_cuts),
        "extension": ([s["page"] for s in extension], all_cuts - first_cuts),
        "full": ([s["page"] for s in sheets], all_cuts),
        "blanks": sum(b["ids"].count(None) for s in sheets for b in s["blocks"]),
    }
