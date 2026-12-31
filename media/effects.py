"""Original mono Foley from seeded filtered noise and damped impacts. No samples."""

import json
import re
import subprocess
import wave

import numpy as np

import spot
import tutorial

RATE = 48000


def events(kind, lang):
    """Time, gesture, length, gain."""
    if kind == "spot":
        cuts = spot.CUTS[lang]
        return [(t, "wood", 0.25, 1) for t in (0.85, 2.2, 7.45, cuts[4] + 1.15)] + [
            (cuts[4] - 1.72, "spring", 0.36, 0.67),
            (20, "paper", 0.56, 0.74),
        ]
    times = tutorial.cuts(lang)
    out = [(times[i], "paper", 0.6, 0.72) for i in (2, 5, 9, 30, 32, 34, 35)]
    for i, (_, moves) in tutorial.MOVES.items():
        for k, m in enumerate(moves):
            at = times[i] + k * (times[i + 1] - times[i]) / len(moves)
            out.append((at + 0.69, "spring" if m == 5 else "wood", 0.3, 1))
    return out


def effect(rng, gesture, duration):
    t = np.arange(round(duration * RATE)) / RATE
    noise = rng.normal(size=len(t))
    s = t / duration
    if gesture in ("wood", "answer", "spring"):
        freq = {"wood": 395, "answer": 232, "spring": 525}[gesture]
        if gesture == "spring":
            phase = 2 * np.pi * (freq * t - 350 * t * s + 2 * np.sin(19 * t))
        else:
            phase = 2 * np.pi * (freq * t + 0.55 * (1 - np.exp(-190 * t)))
        x = (np.sin(phase) + 0.46 * np.sin(2.67 * phase) + 0.14 * noise) * np.exp(-7 * s)
    else:
        smooth = np.convolve(noise, np.ones(25 if gesture == "air" else 5), mode="same")
        x = smooth * np.sin(np.pi * s) ** 1.4
        if gesture == "paper":
            x *= 0.2 + np.cos(53 * t + 2 * np.sin(81 * t)) ** 6
        if gesture == "water":
            x += np.sin(2 * np.pi * (580 + 90 * np.sin(12 * t)) * t) * np.sin(np.pi * s) ** 3
    x *= np.minimum(1, t * 600) * np.minimum(1, (duration - t) * 250)
    return x / max(abs(x))


def levels(path):
    result = subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-hide_banner",
            "-i",
            str(path),
            "-map",
            "0:a:0",
            "-af",
            "loudnorm=I=-19:TP=-2:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    stats = json.loads(re.search(r'\{\s*"input_i".*?\}', result.stderr, re.S)[0])
    return float(stats["input_i"]), float(stats["input_tp"])


def sound(path, kind, lang, seconds):
    rng = np.random.default_rng(1703)
    samples = np.zeros(RATE * seconds)
    for at, gesture, duration, gain in events(kind, lang):
        x = effect(rng, gesture, duration)
        n = round(at * RATE)
        samples[n : n + len(x)] += gain * x
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        output.writeframes(np.rint(26000 * samples).astype("<i2").tobytes())
    loud, peak = levels(path)
    return min(-19 - loud, -3 - peak)
