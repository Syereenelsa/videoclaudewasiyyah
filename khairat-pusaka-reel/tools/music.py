"""Synthesise the music bed and the phone-ring SFX for the Khairat Pusaka reel.

120 BPM (one beat = 0.5 s, one bar = 2 s), 50 s long.
  bars 0-10  (0-22 s)  tense, minor: Am F Dm E, kick + pulse bass + pad
  bar  11    (22-24 s) build: snare roll + noise riser, no kick
  bars 12-21 (24-44 s) drop, bright: C G Am F, four-on-the-floor, clap, plucks
  bars 22-24 (44-50 s) CTA: same groove, thinner, ends on a final hit at 48 s

Run: python3 tools/music.py   (writes assets/music.wav and assets/sfx/ring.wav)
"""
import os
import wave

import numpy as np

SR = 44100
BPM = 120
BEAT = 60 / BPM
BAR = 4 * BEAT
LEN = 50.0
N = int(LEN * SR)
rng = np.random.default_rng(7)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def t_arr(dur):
    return np.arange(int(dur * SR)) / SR


def place(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def lowpass_fft(sig, cutoff, slope=2.0):
    spec = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    spec *= 1 / (1 + (f / cutoff) ** (2 * slope))
    return np.fft.irfft(spec, len(sig))


def highpass_fft(sig, cutoff, slope=2.0):
    spec = np.fft.rfft(sig)
    f = np.fft.rfftfreq(len(sig), 1 / SR)
    spec *= 1 - 1 / (1 + (f / max(cutoff, 1)) ** (2 * slope))
    return np.fft.irfft(spec, len(sig))


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def saw(freq, dur, harmonics=18, bright=1.0):
    t = t_arr(dur)
    out = np.zeros_like(t)
    for k in range(1, harmonics + 1):
        if freq * k > 16000:
            break
        out += np.sin(2 * np.pi * freq * k * t) / k * np.exp(-(k - 1) / (6 * bright))
    return out


def env_adsr(n, a=0.005, d=0.1, s=0.6, r=0.05):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(na, 1)
    e[:na] = np.linspace(0, 1, na)
    e[na:na + nd] = np.linspace(1, s, len(e[na:na + nd]))
    if nr and n > nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


# ---------------- instruments ----------------
def kick(gain=1.0):
    t = t_arr(0.45)
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 7)
    click = rng.standard_normal(len(t)) * np.exp(-t * 400) * 0.25
    return (body + click) * gain


def clap():
    t = t_arr(0.3)
    n = rng.standard_normal(len(t))
    e = np.zeros_like(t)
    for off in (0, 0.011, 0.022):
        m = t >= off
        e[m] += np.exp(-(t[m] - off) * 60)
    e += np.exp(-t * 18) * 0.5
    return highpass_fft(lowpass_fft(n * e, 6000), 900) * 0.55


def hat(open_=False):
    t = t_arr(0.25 if open_ else 0.06)
    n = rng.standard_normal(len(t)) * np.exp(-t * (14 if open_ else 70))
    return highpass_fft(n, 7500) * (0.22 if open_ else 0.16)


def snare(g=1.0):
    t = t_arr(0.18)
    n = highpass_fft(rng.standard_normal(len(t)), 1800) * np.exp(-t * 30)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 35) * 0.5
    return (n * 0.6 + tone) * g


def bass_note(note, dur):
    s = saw(midi(note), dur, harmonics=10, bright=0.7)
    s += np.sin(2 * np.pi * midi(note) * t_arr(dur)) * 0.8
    return s * env_adsr(len(s), 0.004, 0.08, 0.7, 0.03) * 0.30


def pluck(note, dur=0.35):
    t = t_arr(dur)
    f = midi(note)
    s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t)
         + 0.15 * np.sin(2 * np.pi * 3 * f * t))
    return s * np.exp(-t * 11) * env_adsr(len(t), 0.002, 0.0, 1.0, 0.02) * 0.13


def pad_chord(notes, dur, bright=0.5):
    out = np.zeros(int(dur * SR))
    for n in notes:
        for det in (-0.08, 0.08):
            out += saw(midi(n + det), dur, harmonics=12, bright=bright)
    out /= len(notes) * 2
    return out * env_adsr(len(out), 0.25, 0.3, 0.8, 0.35) * 0.20


# ---------------- arrangement ----------------
mus = np.zeros(N)
pad = np.zeros(N)
bass = np.zeros(N)
side = np.ones(N)  # sidechain gain curve


def duck(at, depth=0.55, rel=0.22):
    i = int(at * SR)
    n = int(rel * SR)
    j = min(N, i + n)
    curve = 1 - depth * (1 - np.linspace(0, 1, j - i)) ** 2
    side[i:j] = np.minimum(side[i:j], curve)


# tense part: Am F Dm E (each one bar), bars 0..10
tense = [(57, [57, 60, 64]), (53, [53, 57, 60]), (50, [50, 53, 57]), (52, [52, 56, 59])]
for b in range(0, 11):
    t0 = b * BAR
    root, ch = tense[b % 4]
    place(pad, pad_chord([n + 12 for n in ch], BAR + 0.3, bright=0.35), t0)
    for k in range(8):
        if b == 0 and k < 4:
            continue  # bass enters on beat 3 of bar 0
        place(bass, bass_note(root - 12, BEAT / 2 - 0.02), t0 + k * BEAT / 2, 0.8 if k % 2 else 1.0)
    for q in range(4):
        tt = t0 + q * BEAT
        if b == 0 and q < 2:
            continue
        place(mus, kick(0.9), tt)
        duck(tt, 0.5)
        place(mus, hat(), tt + BEAT / 2)
    if b >= 2:
        place(mus, snare(0.45), t0 + BEAT)
        place(mus, snare(0.45), t0 + 3 * BEAT)

# build: bar 11 (22-24 s): snare roll, riser, pad holds E
t0 = 11 * BAR
place(pad, pad_chord([64, 68, 71], BAR, bright=0.6), t0)
steps = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
for i in range(16):
    tt = t0 + i * BEAT / 4
    place(mus, snare(0.25 + 0.5 * i / 15), tt)
rt = t_arr(BAR)
noise = rng.standard_normal(len(rt))
# rising band of noise: crossfade 6 progressively brighter copies
riser = np.zeros(len(rt))
cuts = [400, 900, 1800, 3500, 7000, 12000]
seg = len(rt) // len(cuts)
for k, c in enumerate(cuts):
    filt = lowpass_fft(noise, c)
    w = np.clip(1 - np.abs((np.arange(len(rt)) - (k + 0.5) * seg) / seg), 0, 1)
    riser += filt * w
riser *= np.linspace(0.05, 0.6, len(rt)) ** 1.5
tone = np.sin(2 * np.pi * np.cumsum(200 + 600 * (rt / BAR) ** 2) / SR) * 0.08 * (rt / BAR)
place(mus, riser * 0.5 + tone, t0)

# drop: bars 12..24 (24-50 s): C G Am F, brighter, plucks
bright = [(48, [60, 64, 67], [72, 67, 64, 67, 76, 67, 64, 67]),
          (43, [59, 62, 67], [71, 67, 62, 67, 74, 67, 62, 67]),
          (45, [57, 60, 64], [69, 64, 60, 64, 72, 64, 60, 64]),
          (41, [57, 60, 65], [69, 65, 60, 65, 72, 65, 60, 65])]
for b in range(12, 25):
    t0 = b * BAR
    root, ch, arp = bright[(b - 12) % 4]
    last = b == 24
    place(pad, pad_chord([n + 12 for n in ch], BAR + 0.3, bright=0.7), t0, 0.8)
    for k in range(8):
        place(bass, bass_note(root, BEAT / 2 - 0.02), t0 + k * BEAT / 2, 1.0 if k % 2 == 0 else 0.75)
    for q in range(4):
        tt = t0 + q * BEAT
        place(mus, kick(1.0), tt)
        duck(tt, 0.6)
        place(mus, hat(open_=True), tt + BEAT / 2)
        place(mus, hat(), tt + BEAT / 4)
        place(mus, hat(), tt + 3 * BEAT / 4)
        if q in (1, 3):
            place(mus, clap(), tt)
    if b >= 13 and b < 22:  # plucks after the first drop bar, thinned for the CTA
        for k, n in enumerate(arp + arp):
            place(mus, pluck(n + 12), t0 + k * BEAT / 4)
    elif b >= 22:
        for k, n in enumerate(arp):
            place(mus, pluck(n + 12), t0 + k * BEAT / 2, 0.8)

# crash-like noise burst on the drop (24 s)
ct = t_arr(1.6)
crash = highpass_fft(rng.standard_normal(len(ct)), 5000) * np.exp(-ct * 2.5) * 0.25
place(mus, crash, 24.0)
place(mus, kick(1.3), 24.0)

mix = mus + (pad + bass) * side
# fade the last 2 seconds
fade = int(2.0 * SR)
mix[-fade:] *= np.linspace(1, 0, fade) ** 1.5
# gentle start
mix[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89


def write_wav(path, sig):
    stereo = np.stack([sig, sig], axis=1)
    data = (np.clip(stereo, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


write_wav(os.path.join(ROOT, "assets", "music_raw.wav"), mix)

# ---------------- phone ring SFX (two short trills) ----------------
rt = t_arr(1.0)
ring = np.zeros(len(rt))
for start in (0.0, 0.45):
    seg_t = t_arr(0.36)
    trill = (np.sin(2 * np.pi * 1320 * seg_t) + np.sin(2 * np.pi * 1660 * seg_t)) * 0.5
    trill *= (np.sign(np.sin(2 * np.pi * 22 * seg_t)) + 1) / 2  # 22 Hz warble
    trill *= env_adsr(len(seg_t), 0.005, 0.0, 1.0, 0.04)
    place(ring, trill, start)
ring = lowpass_fft(ring, 5000) * 0.6
write_wav(os.path.join(ROOT, "assets", "sfx", "ring.wav"), ring)
print("ok")
