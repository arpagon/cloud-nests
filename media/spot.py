"""A phone-sized HyperFrames composition. The CSS clock runs entirely offline."""

import os
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw
from coop.schema import X, Y
from stage import (
    CACHE,
    INK,
    WHITE,
    GOLD,
    TEAL,
    MINT,
    PAPER,
    PALETTE,
    board,
    chip,
    label,
    icon,
    put,
    replay,
)

# The phone edit holds the longer return instruction a little longer in Portuguese.
CUTS = {
    "en": [0, 3, 6, 9, 13, 17, 20, 25],
    "es": [0, 3, 6, 9, 13.5, 17, 20, 25],
    "pt": [0, 3, 6, 9, 14, 17.5, 20, 25],
}


def plate(data, i):
    pic = Image.new("RGB", (720, 1280), INK)
    d = ImageDraw.Draw(pic)
    for k in range(13):
        x = 60 * k
        d.ellipse((x - 50, 1100 + (k % 2) * 26, x + 90, 1250), fill=TEAL)
    d.rectangle((0, 1185, 720, 1280), fill=TEAL)
    label(pic, data["name"], (360, 177), 60, 570, GOLD, weight="Heavy")
    if i < 5:
        # A magnified crop, not a different three-column game.
        pic.paste(board(0, 1080).crop((0, 0, 192 * 3, 180 * 3)), (72, 306))
        d.rounded_rectangle((72, 306, 648, 846), 24, outline=INK, width=8)
        for r in [0, 1] if i == 1 else [0] if i == 2 else [1] if i == 4 else []:
            x, y = 72 + 3 * X[2], 306 + 3 * Y[0][r]
            d.ellipse((x - 56, y - 56, x + 56, y + 56), outline=TEAL, width=9)
        names = [[3, 2], [0, 1], [0], [0], [1]][i]
        for j, k in enumerate(names):
            x = 360 + (j - (len(names) - 1) / 2) * 278
            d.rounded_rectangle((x - 122, 228, x + 122, 293), 28, fill=PALETTE[k])
            icon(pic, "role", k, x - 82, 260, 45)
            label(pic, data["roles"][k], (x + 20, 260), 35, 140)
    else:
        d.ellipse((76, 282, 644, 850), fill=MINT)
        if i == 5:
            icon(pic, "tree", None, 360, 508, 440)
            for k in range(6):
                icon(pic, "friend", k, 130 + 92 * k, 730, 94)
        else:
            d.rounded_rectangle((114, 361, 354, 680), 12, fill=WHITE, outline=INK, width=5)
            icon(pic, "world", 0, 234, 475, 145)
            label(pic, data["paper"][0], (234, 602), 40, 202)
            d.rounded_rectangle((368, 355, 606, 687), 12, fill=PAPER, outline=INK, width=5)
            put(pic, board(0, 204), 488, 485)
            label(pic, "A4", (488, 634), 40, 202)
            label(pic, "PDF × 2", (360, 759), 48, 340)
    label(pic, data["spot"]["cues"][i], (360, 970), 48, 564, WHITE, 3, "Heavy")
    return pic


def render(data, lang, target):
    base = (CACHE / f"spot-{lang}").resolve()
    base.mkdir(parents=True, exist_ok=True)
    cuts = CUTS[lang]
    css, tags = [], []
    for i, (start, end) in enumerate(zip(cuts, cuts[1:])):
        plate(data, i).save(base / f"plate{i}.png")
        tags.append(
            f'<img id="shot{i}" class="clip" data-track-index="0" '
            f'data-start="{start}" data-duration="{end - start}" src="plate{i}.png">'
        )
    states = replay()
    for j, (n, land, lift) in enumerate(
        zip(
            (1, 2, 3, 6),
            (0.85, 2.2, 7.45, cuts[4] + 1.15),
            (cuts[5], cuts[5], cuts[4] - 1.3, cuts[5]),
        )
    ):
        s = states[n]
        col = len(s.paths[0]) - 1
        row = s.paths[0][-1]
        role = s.setup.board.roles[0][col][row]
        x, y = 72 + 3 * X[col] - 42, 306 + 3 * Y[0][row] - 42
        chip(role, 168).save(base / f"seed{j}.png")
        css.append(f"""#seed{j} {{left:{x}px;top:{y}px;width:84px;
          animation: jump{j} 25s both;}}
        @keyframes jump{j} {{
          0%, {(land - 0.62) * 4}% {{ opacity:0; transform:translateY(142px) scale(1.5); }}
          {(land - 0.44) * 4}% {{opacity:1;}}
          {land * 4}%, {(lift - 0.48) * 4}% {{opacity:1;transform:none;}}
          {lift * 4}%, 100% {{opacity:0;transform:translateY(-145px) scale(1.4);}}
        }}""")
        tags.append(f'<img id="seed{j}" src="seed{j}.png">')
    html = Path("media/spot.html").read_text().replace("@STYLE@", "\n".join(css))
    (base / "index.html").write_text(
        html.replace("@LAYERS@", "\n".join(tags)).replace("@LANG@", lang)
    )
    env = dict(
        os.environ, HYPERFRAMES_NO_TELEMETRY="1", DO_NOT_TRACK="1", TMPDIR=str(CACHE.resolve())
    )
    subprocess.run(
        [
            "media/node_modules/.bin/hyperframes",
            "render",
            str(base),
            "-o",
            str(target.resolve()),
            "--fps",
            "24",
            "--workers",
            "3",
            "--no-browser-gpu",
            "--no-best-effort",
            "--quiet",
        ],
        env=env,
        check=True,
    )
