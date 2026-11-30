"""Synthesise a calm, hopeful music bed for the infographic (no samples, no copyright).

92 BPM, 4/4. Progression (one chord per bar): Dmaj9 - Bm7 - Gmaj7 - A(add4).
Layers: warm pad, soft bell arpeggio (8ths), sub bass, light shaker from bar 9.
Usage: python3 music.py OUT.wav DURATION_SECONDS
"""
import sys
import wave

import numpy as np

SR = 44100
BPM = 92.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT

out_path = sys.argv[1]
DUR = float(sys.argv[2])
N = int(DUR * SR) + SR
t = np.arange(N) / SR


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# MIDI notes per chord: pad voicing, arpeggio notes, bass root
CHORDS = [
    ([50, 57, 61, 64, 66], [62, 66, 69, 73, 76, 73, 69, 66], 38),  # Dmaj9
    ([47, 54, 57, 62, 66], [59, 62, 66, 69, 74, 69, 66, 62], 35),  # Bm7
    ([43, 50, 54, 59, 62], [55, 59, 62, 66, 71, 66, 62, 59], 31),  # Gmaj7
    ([45, 52, 57, 62, 64], [57, 61, 64, 69, 74, 69, 64, 61], 33),  # A(add4)
]

rng = np.random.default_rng(7)
mix = np.zeros((N, 2))


def add(sig, start, gain, pan=0.0):
    i = int(start * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    mix[i : i + len(sig), 0] += sig * gain * l
    mix[i : i + len(sig), 1] += sig * gain * r


def pad_note(f, dur):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for det in (-0.12, 0.0, 0.12):  # slight detune for width
        ff = f * 2 ** (det / 12)
        s += np.sin(2 * np.pi * ff * tt) + 0.35 * np.sin(4 * np.pi * ff * tt) + 0.12 * np.sin(6 * np.pi * ff * tt)
    att, rel = 0.9, 1.2
    env = np.minimum(1, tt / att) * np.minimum(1, np.maximum(0, (dur - tt)) / rel)
    return s * env / 3


def bell(f, dur=1.6):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.28 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6)
         + 0.08 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 9))
    env = np.exp(-tt * 3.2) * np.minimum(1, tt / 0.004)
    return s * env


def bass(f, dur):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)
    env = np.minimum(1, tt / 0.03) * np.exp(-tt * 0.6) * np.minimum(1, np.maximum(0, dur - tt) / 0.2)
    return s * env


def shaker():
    n = int(0.09 * SR)
    tt = np.arange(n) / SR
    s = rng.standard_normal(n)
    s = np.diff(np.concatenate([[0], s]))  # crude highpass
    return s * np.exp(-tt * 55)


nbars = int(np.ceil(DUR / BAR)) + 1
for b in range(nbars):
    t0 = b * BAR
    padv, arp, root = CHORDS[b % 4]
    for k, m in enumerate(padv):
        add(pad_note(hz(m), BAR + 1.0), t0, 0.055, pan=(k - 2) * 0.25)
    if b >= 1:  # arpeggio enters at bar 2
        for k, m in enumerate(arp):
            g = 0.10 if k % 2 == 0 else 0.07
            add(bell(hz(m)), t0 + k * BEAT / 2, g, pan=0.35 if k % 2 else -0.35)
    if b >= 3:
        add(bass(hz(root), BAR * 0.95), t0, 0.16)
    if b >= 8:
        for k in range(8):
            add(shaker(), t0 + k * BEAT / 2 + (0.012 if k % 2 else 0), 0.035 if k % 2 else 0.02, pan=0.5)

# simple stereo reverb: a few feedback delays
wet = np.zeros_like(mix)
for d, g in ((0.031, 0.5), (0.047, 0.45), (0.071, 0.4), (0.113, 0.33), (0.167, 0.26)):
    k = int(d * SR)
    for ch in range(2):
        buf = np.copy(mix[:, ch])
        y = np.zeros(N)
        for rep in range(1, 6):
            sh = k * rep
            if sh >= N:
                break
            y[sh:] += buf[: N - sh] * (g ** rep)
        wet[:, 1 - ch if rep % 2 else ch] += y
mix = mix + 0.18 * wet

mix = mix[: int(DUR * SR)]
tt = np.arange(len(mix)) / SR
fade = np.minimum(1, tt / 2.0) * np.minimum(1, (DUR - tt) / 3.0)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.85

with wave.open(out_path, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote", out_path, DUR, "s")
