"""Build the soundtrack: a soft synthesized pad + arpeggio bed, with SFX placed on the animation cues."""
import wave, numpy as np, os
SR = 44100; DUR = 82.0
N = int(SR * DUR); t = np.arange(N) / SR
here = os.path.dirname(os.path.abspath(__file__))

def hz(n): return 440 * 2 ** ((n - 69) / 12)   # MIDI -> Hz
# Am - F - C - G, 4 s per chord
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]
bass = [45, 41, 48, 43]
pad = np.zeros(N); arp = np.zeros(N)
CH = 4.0
for i in range(int(np.ceil(DUR / CH))):
    s0 = i * CH; ch = chords[i % 4]
    a, b = int(s0 * SR), min(N, int((s0 + CH + 1.0) * SR))
    tt = np.arange(b - a) / SR
    env = np.minimum(1, tt / 1.2) * np.clip((CH + 1.0 - tt) / 1.4, 0, 1)
    for n in ch + [bass[i % 4]]:
        f = hz(n); amp = 0.5 if n < 50 else 0.28
        pad[a:b] += amp * env * (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*f*1.003*tt) + 0.12*np.sin(4*np.pi*f*tt))
    # gentle arpeggio: 8 notes per chord
    seq = [ch[0]+12, ch[1]+12, ch[2]+12, ch[1]+12, ch[0]+24, ch[2]+12, ch[1]+12, ch[2]+12]
    for j, n in enumerate(seq):
        c = int((s0 + j * CH / 8) * SR); L = min(int(1.4 * SR), N - c)
        if L <= 0: continue
        tt2 = np.arange(L) / SR
        arp[c:c+L] += np.exp(-tt2 * 3.2) * (np.sin(2*np.pi*hz(n)*tt2) + 0.25*np.sin(4*np.pi*hz(n)*tt2)) * np.minimum(1, tt2 / 0.005)
music = pad / np.abs(pad).max() * 0.11 + arp / np.abs(arp).max() * 0.05
# simple echo for space
d = int(0.32 * SR); echo = np.zeros(N); echo[d:] = music[:-d] * 0.3; music = music + echo
# duck the bed slightly during the dark hook and swell on the end card
gain = np.ones(N)
fade = lambda a, b, g0, g1: np.interp(t, [a, b], [g0, g1])
gain *= np.where(t < 6, 1, np.where(t < 10.5, 0.55, 1))
gain *= np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1)
gain *= np.where(t > 77, 1.35, 1)
music *= gain

def load(name):
    with wave.open(os.path.join(here, 'assets/sfx', name + '.wav')) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).mean(axis=1)
cues = [  # (time, sfx, gain)
    (0.2, 'whoosh', .5), (2.2, 'pop', .6), (3.0, 'pop', .6), (3.8, 'pop', .6), (4.6, 'pop', .6),
    (5.3, 'riser', .45), (6.6, 'impact', .55), (8.8, 'stamp', .55), (9.1, 'whoosh', .4),
    (10.4, 'whoosh', .45), (10.9, 'pop', .5), (12.3, 'swish', .45), (12.6, 'swish', .45), (12.9, 'swish', .45), (13.2, 'swish', .45),
    (13.7, 'cash', .5), (14.15, 'tick', .7), (15.05, 'tick', .7), (15.95, 'tick', .7),
    (17.6, 'whoosh', .45), (18.9, 'lock', .7), (19.0, 'impact', .3),
    (21.2, 'whoosh', .45), (24.2, 'ding', .35), (28.2, 'ding', .35), (32.2, 'ding', .35), (36.2, 'ding', .35),
    (40.3, 'whoosh', .45), (40.7, 'pop', .5), (42.1, 'pop', .5), (42.5, 'pop', .5), (42.9, 'pop', .5),
    (45.3, 'whoosh', .4), (46.0, 'tick', .6), (46.35, 'tick', .6), (46.7, 'tick', .6), (47.05, 'tick', .6), (47.4, 'tick', .6), (47.9, 'pop', .5),
    (50.3, 'whoosh', .4), (51.65, 'stamp', .8),
    (54.4, 'whoosh', .45), (55.3, 'pop', .5), (57.05, 'swish', .45), (60.05, 'swish', .45), (63.05, 'swish', .45),
    (66.0, 'whoosh', .4), (66.85, 'impact', .45),
    (68.7, 'whoosh', .45), (69.6, 'clock', .35), (69.3, 'pop', .4), (71.75, 'pop', .5), (72.3, 'swish', .4),
    (74.0, 'ding', .4), (74.8, 'ding', .4), (75.6, 'ding', .4),
    (77.1, 'riser', .4), (77.8, 'whoosh', .5), (79.2, 'pop', .6), (79.6, 'swish', .4),
]
sfx = np.zeros(N)
for at, name, g in cues:
    x = load(name) * g; a = int(at * SR); b = min(N, a + len(x)); sfx[a:b] += x[:b - a]
mix = music + sfx * 0.85
mix = np.tanh(mix * 1.1) * 0.89            # soft limiter
st = np.stack([mix, mix], axis=1)
os.makedirs(os.path.join(here, 'renders'), exist_ok=True)
with wave.open(os.path.join(here, 'renders/audio.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('peak', float(np.abs(mix).max()))
