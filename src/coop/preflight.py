"""Audit the actual printed marks, not just the imposition manifest."""

from hashlib import sha256
from pathlib import Path
from io import BytesIO
from itertools import combinations
import numpy as np
import pymupdf as pdf
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from .layout import pack, validate, mount_pairs, manifest
from .render import filenames, strings, trellis, begin, guide, icon
from . import art, illustrations
from .schema import X, Y, setup
from .engine import initial, choices, step, outcome
from .manual import LESSONS, CHALLENGES

S = 5  # 127 dpi content check; output is vector


def raster(p):
    pix = p.get_pixmap(matrix=pdf.Matrix(S / mm, S / mm), alpha=False)
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)


def clip(a, x, y, w, h):
    return a[round(y * S) : round((y + h) * S), round(x * S) : round((x + w) * S)]


def front_grid(fig, i):
    # Detect the six-by-three map's star positions independently of card generator.
    t = setup(i).target
    for a in range(2):
        for j in range(6):
            for k in range(3):
                x = 12 + j * 8.8
                y = 27 + 19 * a + 5 * (k - 1)
                patch = clip(fig, x - 2.25, y - 2.1, 4.5, 4.2)
                # detect ink outside the dot's central 2 mm
                dark = patch.min(axis=2) < 160
                dark[6:-6, 6:-6] = False
                expected = (j == 2 and t.stars[a] == k) or (j == 5 and t.end[a] == k)
                assert (dark.sum() > 12) == expected, (i, a, j, k, dark.sum())


def check_guide(m):
    path = guide(m)
    s = initial(setup(m))
    for j in range(6):
        for arm in range(2):
            (a,) = [a for a in choices(s) if a.arm == arm and a.row == path[arm][j]]
            s = step(s, a)
    assert outcome(s) == "completed" and s.paths == tuple(map(tuple, path))


def stock_checks(d, file, gray, lang):
    manual = file == filenames(lang)[0]
    meta = strings("print", lang)
    assert d.xref_get_key(d.pdf_catalog(), "Lang") == ("string", meta["locale"])
    assert d.metadata["title"].startswith(meta["title"] + " | ")
    sheets = manifest()["sheets"]
    W, H, margin_x, margin_y, pages = (
        (215.9, 279.4, 12.95, 12.7, 16) if manual else (210, 297, 10, 15, len(sheets))
    )
    assert len(d) == pages
    fonts = set()
    words = ""
    for p in d:
        for box in (p.mediabox, p.cropbox):
            assert max(abs(a - b) for a, b in zip(box, (0, 0, W * mm, H * mm))) < 0.015
        assert not p.rotation and p.get_drawings()
        illustrations.audit_images(p, manual, gray)
        for ref, ext, _, name, *_ in p.get_fonts():
            if ref not in fonts:
                assert "Lato" in name and ext == "ttf" and d.extract_font(ref)[3]
                fonts.add(ref)
        txt = p.get_text()
        assert "\ufffd" not in txt and "\x00" not in txt and txt.strip()
        words += txt
        a = raster(p)
        check_text(p, lang, W, H, margin_x, margin_y, a)
        if not manual:
            sheet = sheets[p.number]
            assert meta[sheet["kind"]] in txt and sheet["id"] in txt and meta["up"] in txt
            assert all(
                block[1] / mm > (205 if sheet["kind"] == "board" else 276)
                for block in p.get_text("blocks")
            )
            if sheet["kind"] == "board":
                assert meta["blank"] in txt
                assert meta["corners"][int(sheet["blocks"][0]["ids"][0][-1])] in txt
            check_ticks(p, sheet)
        if gray:
            assert np.abs(a[:, :, 0].astype(int) - a[:, :, 2]).max() <= 1
        off = a.min(axis=2) < 252
        off[
            int(margin_y * S) : round((H - margin_y) * S) + 1,
            int(margin_x * S) : round((W - margin_x) * S) + 1,
        ] = False
        assert not off.any(), (file, p.number + 1, np.where(off)[0][:5])
        if not p.number or (not manual and sheet["kind"] == "board"):
            bars = []
            for path in p.get_drawings():
                for item in path["items"]:
                    if item[0] == "l":
                        ab = item[1] - item[2]
                        if abs(abs(ab) / mm - 50) < 0.001:
                            bars.append("h" if abs(ab.x) > abs(ab.y) else "v")
            assert {"h", "v"} <= set(bars)
        yield p.number + 1, a
    if manual:
        assert meta["title"] in words
        copy = strings("manual", lang)
        for key, count in (("lessons", 11), ("challenges", 7)):
            assert len(copy[key]) == count
            for title, *_ in copy[key]:
                assert title in words, title


def check_ticks(page, sheet):
    lines = set()
    for path in page.get_drawings():
        for item in path["items"]:
            if item[0] == "l":
                u, v = item[1:]
                lines.add(tuple(round(x / mm, 2) for x in (*u, *v)))
    for block in sheet["blocks"]:
        x, y = block["x"], block["y"]
        w, h = block["cell"]
        cols = block["columns"]
        rows = len(block["ids"]) // cols
        for i in range(cols + 1):
            u = x + i * w
            for v, sign in ((y, -1), (y + rows * h, 1)):
                assert (u, v + sign * 0.8, u, v + sign * 2.65) in lines, (sheet["id"], i)
        for j in range(rows + 1):
            v = y + j * h
            for u, sign in ((x, -1), (x + cols * w, 1)):
                assert (u + sign * 0.8, v, u + sign * 2.65, v) in lines, (sheet["id"], j)


def check_text(page, lang, width, height, mx, my, pixels):
    # The glyph origins and bboxes catch text placed *completely* outside the
    # media box too, which cannot be detected from rendered margins alone.
    rects = []
    for run in page.get_texttrace():
        assert all(gid != 0 and cp != 0xFFFD for cp, gid, *_ in run["chars"])
        x0, y0, x1, y1 = (v / mm for v in run["bbox"])
        assert mx - 0.5 <= x0 < x1 <= width - mx + 0.5 and my - 1 <= y0 < y1 <= height - my + 1, (
            lang,
            page.number + 1,
            run["bbox"],
        )
        # Compare fill to the median printed background of each text run.
        patch = clip(pixels, x0, y0, x1 - x0, y1 - y0)
        background = np.median(patch, axis=(0, 1)) / 255
        rgb = np.array([background, run["color"]])
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        luminance = linear @ np.array([0.2126, 0.7152, 0.0722]) + 0.05
        assert max(luminance) / min(luminance) >= 4.5, (lang, page.number + 1, run["bbox"])
        # Different baselines may share ascender whitespace but not actual words.
        for left, top, right, bottom in rects:
            dx = min(x1, right) - max(x0, left)
            dy = min(y1, bottom) - max(y0, top)
            assert dx <= 0.25 or dy < 0.55 * min(y1 - y0, bottom - top), (
                lang,
                page.number + 1,
                run["bbox"],
            )
        rects.append((x0, y0, x1, y1))


def reference(f):
    bio = BytesIO()
    c = Canvas(bio, pagesize=(360 * mm, 360 * mm))
    begin(c, 360)
    trellis(c, f)
    c.showPage()
    c.save()
    with pdf.open(stream=bio.getvalue(), filetype="pdf") as d:
        return raster(d[0])[: 360 * S, : 360 * S]


def silhouettes():
    # Protanopia / deuteranopia / tritanopia approximation at full severity,
    # Machado et al. 2009. Also require distinct monochrome masks independently.
    matrices = [
        [[0.152, 1.053, -0.205], [0.115, 0.786, 0.099], [-0.004, -0.048, 1.052]],
        [[0.367, 0.861, -0.228], [0.280, 0.673, 0.047], [-0.012, 0.043, 0.969]],
        [[1.256, -0.077, -0.179], [-0.078, 0.931, 0.148], [0.005, 0.691, 0.304]],
    ]
    for fn, n, r in [("role", 4, 3), ("friend", 6, 5), ("world", 4, 5), ("guardian", 4, 7)]:
        bio = BytesIO()
        c = Canvas(bio, pagesize=(20 * mm, 20 * mm))
        for i in range(n):
            begin(c, 20)
            icon(c, fn, i, 10, 10, r)
            c.showPage()
        c.save()
        with pdf.open(stream=bio.getvalue(), filetype="pdf") as d:
            z = np.stack([raster(p)[:100, :100] for p in d]) / 255
            lin = np.where(z < 0.04045, z / 12.92, ((z + 0.055) / 1.055) ** 2.4)
            for mat in [np.eye(3), *matrices]:
                lum = np.clip(lin @ np.transpose(mat), 0, 1) @ np.array([0.2126, 0.7152, 0.0722])
                mask = lum < 0.25
                assert all(a.sum() > 25 for a in mask)
                assert min(np.count_nonzero(a != b) for a, b in combinations(mask, 2)) > 20


def run_set(out, gray, lang):
    art.GRAY = gray
    silhouettes()
    pieces = pack()
    validate(pieces)
    assert not mount_pairs() and len(pieces) == 114
    book, sheets = filenames(lang)
    fronts = set()
    joins = []
    hashes = []
    for file in (book, sheets):
        hashes.append(sha256((out / file).read_bytes()).hexdigest())
        with pdf.open(out / file) as d:
            for num, a in stock_checks(d, file, gray, lang):
                if file != sheets:
                    continue
                for piece in (p for p in pieces if p.page == num):
                    img = clip(a, piece.x, piece.y, piece.w, piece.h)
                    assert (img.min(axis=-1) < 150).sum() > 50, piece.id
                    if piece.id.startswith("panel-"):
                        _, f, q = piece.id.split("-")
                        f, q = int(f), int(q)
                        if not q:
                            whole = np.zeros((S * 360, S * 360, 3), dtype=np.uint8)
                        clip(whole, 180 * (q % 2), 180 * (q // 2), 180, 180)[:] = img
                        if q == 3:
                            ideal = reference(f)
                            error = np.abs(whole.astype("int16") - ideal)
                            cross = np.concatenate(
                                [
                                    error[:, 178 * S : 182 * S].ravel(),
                                    error[178 * S : 182 * S].ravel(),
                                ]
                            )
                            joins.append(float(cross.mean()))
                            assert cross.mean() < 3 and error.mean() < 2, (
                                f,
                                error.mean(),
                                cross.mean(),
                            )
                            for y in sum(Y, ()):
                                for x in X:
                                    mark = clip(whole, x - 9, y - 9, 18, 18)
                                    assert (mark.min(axis=-1) < 150).sum() > 100
                    elif piece.id.startswith("card-"):
                        _, i, side = piece.id.split("-")
                        assert side == "f"
                        fronts.add(sha256(img.tobytes()).hexdigest())
                        if int(i) < 26:
                            front_grid(img, int(i))
    assert len(fronts) == 28 and len(joins) == 4
    return hashes, round(max(joins), 4)


def check(root="dist", lang="en", gray=False):
    if not __debug__:
        raise RuntimeError("assertions required")
    assert len(LESSONS) == 11 and len(CHALLENGES) == 7
    for m in range(30):
        check_guide(m)
    previous = art.GRAY
    try:
        return run_set(Path(root), gray, lang)
    finally:
        art.GRAY = previous
