"""Soft explainer music bed: marimba plucks, light kick/shaker, warm bass and pad, 100 BPM.

Length and the "lift" point (brand reveal) come from tools/timing.json written by build.py.
Writes assets/music_raw.wav; normalise with:
  ffmpeg -i assets/music_raw.wav -af loudnorm=I=-18:TP=-2:LRA=11 assets/music.wav
"""
import json
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
tm = json.load(open(os.path.join(HERE, "timing.json")))
LEN, LIFT = tm["total"], tm["brand"]
SR = 44100
BEAT = 60 / 100
BAR = 4 * BEAT
N = int(LEN * SR)
rng = np.random.default_rng(3)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def place(buf, sig, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * g


def hp(sig, c):
    s = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    s *= 1 - 1 / (1 + (f / c) ** 4)
    return np.fft.irfft(s, len(sig))


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


def marimba(n, d=0.6):
    t = t_arr(d)
    f = midi(n)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 30)
    a = int(0.003 * SR)
    s[:a] *= np.linspace(0, 1, a)
    return s * 0.16


def bass(n, d):
    t = t_arr(d)
    s = np.sin(2 * np.pi * midi(n) * t) + 0.2 * np.sin(2 * np.pi * 2 * midi(n) * t)
    e = np.minimum(1, t / 0.01) * np.exp(-t * 1.6)
    e[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
    return s * e * 0.22


def pad(notes, d):
    t = t_arr(d)
    s = sum(np.sin(2 * np.pi * midi(n) * t + k) + 0.3 * np.sin(2 * np.pi * 2 * midi(n) * t) for k, n in enumerate(notes))
    e = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return s * e * 0.03


def kick():
    t = t_arr(0.3)
    f = 50 + 70 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) * 0.45


def shaker():
    t = t_arr(0.07)
    return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 60) * 0.05


def click():
    t = t_arr(0.05)
    return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 120) * 0.12


# C G Am F, arpeggio patterns per chord
prog = [(48, [60, 64, 67], [72, 67, 76, 67, 74, 67, 76, 79]),
        (43, [59, 62, 67], [71, 67, 74, 67, 72, 67, 74, 79]),
        (45, [57, 60, 64], [69, 64, 72, 64, 71, 64, 72, 76]),
        (41, [57, 60, 65], [69, 65, 72, 65, 74, 65, 72, 77])]
mus = np.zeros(N)
bars = int(np.ceil(LEN / BAR))
for b in range(bars):
    t0 = b * BAR
    root, ch, arp = prog[b % 4]
    lifted = t0 >= LIFT - 0.01
    place(mus, pad(ch, BAR + 0.2), t0)
    place(mus, bass(root - 12, BAR / 2 - 0.02), t0)
    place(mus, bass(root - 12 + (7 if b % 2 else 0), BAR / 2 - 0.02), t0 + BAR / 2, 0.8)
    for k, n in enumerate(arp):
        if not lifted and k % 2 == 1 and b < 2:
            continue  # sparser intro
        place(mus, marimba(n), t0 + k * BEAT / 2, 1.0 if k % 2 == 0 else 0.7)
    if lifted:  # brighter after the brand reveal: a counter-melody an octave up
        for k, n in enumerate(arp[::2]):
            place(mus, marimba(n + 12, 0.4), t0 + k * BEAT + BEAT / 4, 0.35)
    if b >= 1:
        for q in range(4):
            if q in (0, 2):
                place(mus, kick(), t0 + q * BEAT, 1.0 if lifted else 0.75)
            if q in (1, 3):
                place(mus, click(), t0 + q * BEAT, 1.0)
        for e in range(8):
            place(mus, shaker(), t0 + e * BEAT / 2, 1.0 if e % 2 else 0.6)

fade = int(2.5 * SR)
mus[-fade:] *= np.linspace(1, 0, fade) ** 1.5
mus /= np.max(np.abs(mus)) + 1e-9
mus *= 0.85
st = (np.clip(np.stack([mus, mus], 1), -1, 1) * 32767).astype(np.int16)
with wave.open(os.path.join(ROOT, "assets", "music_raw.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(st.tobytes())
print("music", LEN, "s, lift at", LIFT)
