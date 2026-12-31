"""Optional film build. Run from the repository root; never called by the print build."""

from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap

import effects
import picture
import spot
import tutorial
from stage import CACHE, OUT, prepare, pen, replay, place_paths

KINDS = {"spot": 25, "tutorial": 233}
LANGS = {"en": "eng", "es": "spa", "pt": "por"}


def timeline(data, kind, lang):
    deck = data[kind]
    if kind == "spot":
        cuts = spot.CUTS[lang]
        titles = [0, 9, cuts[5], 25]
    else:
        cuts = tutorial.cuts(lang)
        titles = [cuts[k] for k in tutorial.CHAPTERS] + [233]
    spans = list(zip(cuts, cuts[1:]))
    chapters = [
        (a, b, text)
        for (a, b), text in zip(zip(titles, titles[1:]), deck["chapters"], strict=True)
    ]
    cues = []
    noises = effects.events(kind, lang)
    for (a, b), text in zip(spans, deck["cues"], strict=True):
        for t, gesture, _, _ in noises:
            if a <= t < b:
                text = data["effects"][{"wood": 0, "paper": 1, "spring": 2}[gesture]] + " " + text
                break
        cues.append((a, b, text))
    return chapters, cues


def timestamp(t):
    seconds, ms = divmod(round(t * 1000), 1000)
    return f"00:{seconds // 60:02}:{seconds % 60:02}.{ms:03}"


def webvtt(rows):
    body = ["WEBVTT"]
    for start, end, text in rows:
        body.append(f"{timestamp(start)} --> {timestamp(end)}\n" + textwrap.fill(text, 44))
    return "\n\n".join(body) + "\n"


def alternatives(data, kind, lang):
    chapters, cues = timeline(data, kind, lang)
    lines = [data["name"] + " · " + data[kind]["title"], data["notice"], data[kind]["description"]]
    for a, b, title in chapters:
        lines.append(f"{timestamp(a)}  {title}")
        lines.extend(f"{timestamp(t)}  {text}" for t, _, text in cues if a <= t < b)
    return {
        "vtt": webvtt(cues),
        "chapters.vtt": webvtt(chapters),
        "txt": "\n\n".join(lines) + "\n",
    }


def poster(data, kind):
    if kind == "spot":
        f = spot.plate(data, 1)
        place_paths(f, replay()[2], 3, 72, 306, (0,), False)
        return f
    return tutorial.closeup(data, 13, replay(), 2, 0)


def stem(kind, lang):
    return f"cloud-nests-{lang}-{kind}"


def extras(data, kind, lang, refresh=False):
    base = stem(kind, lang)
    poster(data, kind).save(OUT / f"{base}.png")
    for ext, body in alternatives(data, kind, lang).items():
        (OUT / f"{base}.{ext}").write_text(body, encoding="utf-8")
    if refresh:
        for ext in ("png", "vtt", "chapters.vtt", "txt"):
            directory = Path("media/posters") if ext == "png" else Path("media/text") / lang
            directory.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(OUT / f"{base}.{ext}", directory / f"{base}.{ext}")


def finish(data, kind, lang, video):
    base = stem(kind, lang)
    metadata = CACHE / (base + ".ffmeta")
    rows = [";FFMETADATA1", "title=" + data["name"] + " · " + data[kind]["title"]]
    for a, b, title in timeline(data, kind, lang)[0]:
        rows.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={round(a * 1000)}",
                f"END={round(b * 1000)}",
                "title=" + title,
            ]
        )
    metadata.write_text("\n".join(rows) + "\n", encoding="utf-8")
    audio = CACHE / (base + ".wav")
    gain = effects.sound(audio, kind, lang, KINDS[kind])
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-i",
            str(video),
            "-i",
            str(audio),
            "-f",
            "ffmetadata",
            "-i",
            str(metadata),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_metadata",
            "2",
            "-map_chapters",
            "2",
            "-metadata:s:v:0",
            "language=" + LANGS[lang],
            "-metadata:s:a:0",
            "language=" + LANGS[lang],
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-af",
            f"volume={gain}dB",
            "-movflags",
            "+faststart",
            str(OUT / (base + ".mp4")),
        ],
        check=True,
    )


def sources():
    patterns = [
        "media/*.py",
        "media/*.html",
        "media/package*.json",
        "src/coop/*.py",
        "fonts/*.ttf",
        "locales/*/film.json",
        "locales/*/print.json",
        "spec/garden.json",
        "reports/solutions.json",
        "pyproject.toml",
        "uv.lock",
    ]
    return sorted(p for pattern in patterns for p in Path(".").glob(pattern))


def checksums(paths, dest):
    dest.write_text(
        "".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.as_posix()}\n" for p in paths),
        encoding="utf-8",
    )


def build(lang, kind, refresh):
    prepare(lang)
    data = pen.strings("film")
    extras(data, kind, lang, refresh)
    target = CACHE / f"{kind}-{lang}.mp4"
    if kind == "spot":
        spot.render(data, lang, target)
    else:
        shots = tutorial.shots(data, lang)
        picture.encode(target, shots, KINDS[kind])
    finish(data, kind, lang, target)


if __name__ == "__main__":
    options = set(sys.argv[1:])
    assert options <= {"--refresh", *LANGS, *KINDS}
    for lang in LANGS:
        if not options.intersection(LANGS) or lang in options:
            for kind in KINDS:
                if not options.intersection(KINDS) or kind in options:
                    build(lang, kind, "--refresh" in options)
    checksums(sources(), OUT / "sources.sha256")
    checksums(
        sorted(
            path for lang in LANGS for kind in KINDS for path in OUT.glob(stem(kind, lang) + ".*")
        ),
        OUT / "films.sha256",
    )
