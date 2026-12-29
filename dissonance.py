"""Sethares' sensory dissonance model and the stimuli for the listening test.

Run: python3 dissonance.py
Writes stimuli/*.wav and predictions.csv

Model from Sethares (2005), ported from the calculator at
https://www.aykutcaglayan.net/dissonance_curve.html
"""
import csv
import wave
from array import array
from math import exp, pi, sin, sqrt
from pathlib import Path

BASE = 261.63  # C4 in Hz
AMPS = [1 / n for n in range(1, 7)]
STRETCH = {"harmonic": 1.0, "inharmonic": 1.1}  # partial n is at BASE * n ** stretch

RATE = 44100
SECONDS = 2
FADE = 0.02  # seconds, avoids clicks
RMS = 0.1  # same RMS for all sounds. Not exactly equal loudness, so adjust by ear if needed


def partials(timbre, ratio=1.0):
    return [(BASE * ratio * n ** STRETCH[timbre], a) for n, a in enumerate(AMPS, 1)]


def dissonance(tones):
    """Sum the roughness of every pair of (frequency, amplitude) partials."""
    tones = sorted(tones)
    total = 0
    for i, (f1, a1) in enumerate(tones):
        for f2, a2 in tones[i + 1:]:
            x = 0.24 / (0.0207 * f1 + 18.96) * (f2 - f1)
            total += min(a1, a2) * 5 * (exp(-3.51 * x) - exp(-5.75 * x))
    return total


def intervals(timbre):
    """The 13 equal-tempered intervals, plus stretched ones for the inharmonic timbre."""
    result = {f"{s:02d}": 2 ** (s / 12) for s in range(13)}
    if timbre == "inharmonic":
        stretched = {"fourth": 4 / 3, "fifth": 3 / 2, "octave": 2}
        result |= {f"stretched_{k}": r ** STRETCH[timbre] for k, r in stretched.items()}
    return result


def write_wav(path, tones):
    n = RATE * SECONDS
    x = [sum(a * sin(2 * pi * f * t / RATE) for f, a in tones) for t in range(n)]
    gain = RMS / sqrt(sum(v * v for v in x) / n)
    fade = FADE * RATE
    x = [v * gain * min(1, t / fade, (n - 1 - t) / fade) for t, v in enumerate(x)]
    assert max(map(abs, x)) < 1, "clipping, lower RMS"
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, RATE, n, "NONE", ""))
        w.writeframes(array("h", (round(v * 32767) for v in x)).tobytes())


def check():
    """Compare the octave with values from the online calculator."""
    for timbre, expected in {"harmonic": 0.0348, "inharmonic": 0.7118}.items():
        assert round(dissonance(partials(timbre) + partials(timbre, 2)), 4) == expected


def main():
    check()
    out = Path(__file__).parent
    (out / "stimuli").mkdir(exist_ok=True)
    with open(out / "predictions.csv", "w", newline="") as f:
        rows = csv.writer(f)
        rows.writerow(["file", "timbre", "interval", "ratio", "dissonance"])
        for timbre in STRETCH:
            for name, ratio in intervals(timbre).items():
                tones = partials(timbre) + partials(timbre, ratio)
                file = f"{timbre}_{name}.wav"
                write_wav(out / "stimuli" / file, tones)
                rows.writerow([file, timbre, name, f"{ratio:.4f}", f"{dissonance(tones):.4f}"])


if __name__ == "__main__":
    main()
