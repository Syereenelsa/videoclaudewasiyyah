"""Build the soundtrack: a soft synthesized pad + arpeggio bed, with SFX placed on the animation cues."""
import wave, numpy as np, os, subprocess
import re, json
SR = 44100
here = os.path.dirname(os.path.abspath(__file__))
_sync = os.path.join(here, 'vo_sync.js')
VO = json.loads(re.search(r"window.VO = (\{.*\});", open(_sync).read()).group(1).replace('dur:', '"dur":').replace('offset:', '"offset":').replace('warp:', '"warp":')) if os.path.exists(_sync) else None
OLD_DUR = float(re.search(r'const DUR = (\d+\.?\d*)', open(os.path.join(here, 'index.html')).read()).group(1))
DUR = VO['dur'] if VO else OLD_DUR
def remap(old):   # timeline time -> video time
    if not VO: return old
    w = np.array(VO['warp']); return float(np.interp(old, w[:, 1], w[:, 0]))
N = int(SR * DUR); t = np.arange(N) / SR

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
gain *= np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1)
_last = float(re.findall(r"\[(\d+\.?\d*), \d+\.?\d*, '", open(os.path.join(here, 'index.html')).read())[-1])
gain *= np.where(t > remap(_last), 1.35, 1)
music *= gain

def load(name):
    with wave.open(os.path.join(here, 'assets/sfx', name + '.wav')) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()).mean(axis=1)
# word-reveal timing mirrors index.html: span = min(n*0.26, (end-start)*0.62)
html = open(os.path.join(here, 'index.html'), encoding='utf-8').read()
LINES = [(float(x), float(y), t) for x, y, t in re.findall(r"\[(\d+\.?\d*), (\d+\.?\d*), '([^']*)'\]", html)]
def wt(i, k):
    a, b, txt = LINES[i]; n = len(txt.split()); span = min(n*0.26, (b-a)*0.62)
    return a + k * (span/(n-1) if n > 1 else 0)
cues = []
if not VO:
    for i, (a, b, txt) in enumerate(LINES):      # soft typing ticks on every word
        for k in range(len(txt.split())): cues.append((wt(i, k), 'tick', .10))
Ls = lambda i: LINES[i][0]; Le = lambda i: LINES[i][1]
cues += [  # Hari 26 — (timeline time, sfx, gain)
    (0.2, 'whoosh', .35), (wt(0, 2), 'pop', .35), (wt(0, 2) + 0.15, 'pop', .35), (wt(0, 2) + 0.3, 'pop', .35),
    (wt(0, 6), 'swish', .3), (wt(0, 12), 'pop', .35), (wt(0, 13), 'pop', .35), (wt(0, 14), 'pop', .35),
    (wt(1, 7) + 0.48, 'stamp', .6),
    (Ls(2) + 0.1, 'whoosh', .3), (wt(2, 3), 'ding', .4),
    (wt(3, 2), 'swish', .3), (wt(3, 5), 'swish', .3), (wt(3, 9), 'swish', .3),
    (wt(4, 3), 'whoosh', .35), (wt(4, 7), 'pop', .35),
    (wt(5, 2), 'pop', .4), (wt(5, 4), 'ding', .35),
    (Ls(6), 'pop', .35), (wt(6, 4), 'tick', .4), (wt(6, 4) + 0.15, 'tick', .4), (wt(6, 7), 'tick', .4),
    (wt(7, 4) + 0.48, 'stamp', .55),
    (wt(8, 2), 'riser', .25), (wt(8, 6), 'impact', .3),
    (Ls(9) + 0.1, 'pop', .4),
    (Ls(10) + 0.1, 'pop', .35), (wt(10, 1), 'ding', .35),
    (Ls(11), 'ding', .4), (wt(11, 4), 'pop', .35), (wt(11, 4) + 0.2, 'pop', .35), (wt(11, 4) + 0.4, 'pop', .35), (wt(11, 10), 'swish', .3),
    (Ls(12), 'ding', .4), (wt(12, 2), 'whoosh', .3), (wt(12, 2) + 0.5, 'cash', .35), (wt(12, 5), 'swish', .3),
    (Ls(13), 'ding', .4), (wt(13, 3), 'pop', .4), (wt(13, 7), 'pop', .3), (wt(13, 7) + 0.3, 'pop', .3),
    (wt(14, 6), 'swish', .3), (wt(14, 7), 'impact', .3),
    (wt(15, 3), 'swish', .3), (wt(15, 9) + 0.48, 'stamp', .55), (wt(15, 10), 'ding', .4),
    (Ls(16) + 0.4, 'swish', .4), (Ls(16) + 1.0, 'pop', .6),
]
sfx = np.zeros(N)
for at, name, g in cues:
    x = load(name) * g; a = int(remap(at) * SR); b = min(N, a + len(x)); sfx[a:b] += x[:b - a]
if VO:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(here, 'assets/vo.wav'), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    v = np.frombuffer(raw, dtype=np.float32).copy()
    voice = np.zeros(N); a = int(VO['offset'] * SR); b = min(N, a + len(v)); voice[a:b] = v[:b - a]
    voice *= min(0.1 / np.sqrt((v ** 2).mean()), 0.95 / np.abs(v).max())   # normalise speech without clipping
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same')
    duck = 1 - 0.6 * np.clip(env / (env.max() * 0.25), 0, 1)  # music down ~8 dB under speech
    mix = voice + music * duck * 0.9 + sfx * 0.55
else:
    mix = music + sfx * 0.85
mix = np.tanh(mix * 1.1) * 0.89            # soft limiter
st = np.stack([mix, mix], axis=1)
os.makedirs(os.path.join(here, 'renders'), exist_ok=True)
with wave.open(os.path.join(here, 'renders/audio.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('peak', float(np.abs(mix).max()))
