"""Decode the release files, check captions and compare frame samples with the artwork."""

import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

import build
import effects
import spot
import tutorial
from stage import OUT, prepare, pen, replay, place_paths


def compare(video, lang, kind, data, cues):
    # Decode the entire picture once; compare one frame from every caption,
    # plus the exact frame at each chapter boundary and both silent pauses.
    samples = {}
    for start, end, _ in cues:
        n = round((start + end) * 12)
        samples[n] = None
    chapters = build.timeline(data, kind, lang)[0]
    for start, _, _ in chapters:
        samples[round(24 * start)] = None
    states = replay()
    if kind == "tutorial":
        frame = 0
        for pic, hold in tutorial.shots(data, lang):
            for n in samples:
                if frame <= n < frame + hold:
                    samples[n] = pic
            frame += hold
    else:
        # Verify the visible landing, removal and alternative on the phone crop.
        cuts = spot.CUTS[lang]
        for t in (2.6, cuts[4] - 0.85, cuts[4] + 1.7):
            samples[round(24 * t)] = None
        for n in samples:
            t = n / 24
            i = sum(t >= c for c in cuts) - 1
            image = spot.plate(data, i)
            if i < 5:
                s = (
                    0
                    if t < 0.85
                    else 1
                    if t < 2.2
                    else 2
                    if t < 7.45
                    else 3
                    if t < cuts[4] - 1.3
                    else 2
                    if t < cuts[4] + 1.15
                    else 6
                )
                place_paths(image, states[s], 3, 72, 306, (0,), False)
            samples[n] = image

    shape = (320, 180) if kind != "spot" else (180, 320)
    select = "+".join(f"eq(n\\,{n})" for n in samples)
    decoded = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-i",
            str(video),
            "-vf",
            f"select='{select}',scale={shape[0]}:{shape[1]}:flags=area",
            "-an",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    frames = np.frombuffer(decoded, dtype=np.uint8).reshape((len(samples), shape[1], shape[0], 3))
    for actual, (n, image) in zip(frames, sorted(samples.items()), strict=True):
        # Seek from the nearest keyframe and compare against linear decoding.
        # Use the integer frame number, not a rounded WebVTT millisecond.
        seek = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-ss",
                f"{n / 24:.6f}",
                "-threads",
                "2",
                "-i",
                str(video),
                "-an",
                "-vf",
                f"scale={shape[0]}:{shape[1]}:flags=area",
                "-frames:v",
                "1",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ]
        )
        assert seek == actual.tobytes(), (video, n)
        ref = np.asarray(image.resize(shape, Image.Resampling.BOX), dtype=np.int16)
        diff = np.abs(ref - actual)
        assert diff.mean() < 6, (video, n, diff.mean())
        if kind == "spot" and 3 <= n / 24 < cuts[5]:
            # Test ring pixels separately so a static ad cannot pass on an average.
            for x, y in ((54, 109), (92, 109), (130, 109), (130, 144)):
                area = diff[y - 10 : y + 10, x - 10 : x + 10]
                assert area.mean() < 15, (video, n, x, y, area.mean())


def check(lang, kind):
    prepare(lang)
    data = pen.strings("film")
    assert data["name"] == pen.strings("print")["title"]
    assert data["worlds"] == pen.strings("print")["worlds"]
    assert data["roles"] == pen.strings("manual")["powers"]
    assert replay()[-1].paths == ((0, 0, 1, 1, 1, 2), (0, 0, 0, 1, 1, 2))
    base = build.stem(kind, lang)
    video = OUT / (base + ".mp4")
    chapters, cues = build.timeline(data, kind, lang)
    for rows in (chapters, cues):
        prev = 0
        for a, b, label in rows:
            assert prev <= a < b and label and "-->" not in label
            prev = b
        assert prev == build.KINDS[kind]
    for ext, text in build.alternatives(data, kind, lang).items():
        name = f"{base}.{ext}"
        assert (
            (OUT / name).read_text() == text == (Path("media/text") / lang / name).read_text()
        ), name
    assert (OUT / (base + ".png")).read_bytes() == (
        Path("media/posters") / (base + ".png")
    ).read_bytes()
    assert np.array_equal(
        np.asarray(Image.open(OUT / (base + ".png"))), np.asarray(build.poster(data, kind))
    )
    meta = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-of",
                "json",
                str(video),
            ]
        )
    )
    v, a = meta["streams"][:2]
    seconds = build.KINDS[kind]
    assert v["codec_name"] == "h264" and a["codec_name"] == "aac" and v["pix_fmt"] == "yuv420p"
    assert (v["width"], v["height"]) == ((720, 1280) if kind == "spot" else (1280, 720))
    assert v["avg_frame_rate"] == "24/1" and int(v["nb_frames"]) == seconds * 24
    assert v["tags"]["language"] == a["tags"]["language"] == build.LANGS[lang]
    assert float(v["duration"]) == seconds and abs(float(a["duration"]) - seconds) < 0.025
    for item, (start, end, title) in zip(meta["chapters"], chapters, strict=True):
        assert float(item["start_time"]) == start and float(item["end_time"]) == end
        assert item["tags"]["title"] == title
    compare(video, lang, kind, data, cues)
    loud, peak = effects.levels(video)
    assert -27 < loud < -15 and -8 < peak < -1, (video, loud, peak)
    print(base, len(cues), len(chapters), loud, "LUFS", peak, "dBTP", flush=True)


if __name__ == "__main__":
    for lang in build.LANGS:
        for kind in build.KINDS:
            check(lang, kind)
