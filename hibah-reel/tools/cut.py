#!/usr/bin/env python3
"""Tighten the talking-head source: drop pauses, clean the voice, map word times.

Inputs : assets/source.mp4 (original phone recording), tools/words_raw.json
         (faster-whisper medium, Malay, word timestamps).
Outputs: assets/aroll.mp4 (H.264, silent), assets/voice.wav (cleaned voice),
         tools/words_edit.json (corrected words on the edited timeline),
         tools/pieces.json (cut list).
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(PROJ, "assets", "source.mp4")

GAP = 0.30      # a silence longer than this is cut
PRE, POST = 0.07, 0.13

# Whisper mistakes, fixed by word index (checked against the script and a re-run).
FIX = {
    2: "ingat", 37: "aset", 51: "meninggal", 72: "pelaksanaan", 73: None,
    86: "asasnya", 143: "pusaka", 144: "bersih", 178: "pusaka.", 179: None,
    193: "pusaka", 194: None, 225: "persetujuan", 226: None, 252: "magik.",
    258: "dipenuhi,", 261: "pemilikan", 263: "penyerahan", 264: "harta,",
    267: "dipertikaikan.", 279: "merancang", 313: "harta", 318: "checklist", 319: None,
    336: "bincangkan", 106: "waris-waris", 107: None, 337: "jenis-jenis", 338: None,
}

raw = json.load(open(os.path.join(HERE, "words_raw.json")))
words = []
i = 0
for seg in raw:
    for w in seg["words"]:
        txt = FIX.get(i, w["w"])
        if i in FIX and FIX[i] is None:
            words[-1]["e"] = w["e"]          # merged into the previous word
        else:
            words.append({"text": txt, "s": w["s"], "e": w["e"], "i": i})
        i += 1

# group into kept pieces
groups, cur = [], [words[0]]
for w in words[1:]:
    if w["s"] - cur[-1]["e"] > GAP:
        groups.append(cur); cur = [w]
    else:
        cur.append(w)
groups.append(cur)

pieces = []
for gi, g in enumerate(groups):
    s0 = max(0.0, g[0]["s"] - PRE)
    s1 = g[-1]["e"] + POST
    if gi + 1 < len(groups):
        s1 = min(s1, groups[gi + 1][0]["s"] - PRE - 0.01)
    if pieces:
        s0 = max(s0, pieces[-1]["s1"] + 0.01)
    pieces.append({"i": gi, "s0": round(s0, 3), "s1": round(s1, 3)})

# snap to frames (30 fps) and build the output timeline
FPS = 30
t = 0.0
for p in pieces:
    p["s0"] = round(round(p["s0"] * FPS) / FPS, 4)
    p["s1"] = round(round(p["s1"] * FPS) / FPS, 4)
    p["out0"] = round(t, 4)
    p["od"] = round(p["s1"] - p["s0"], 4)
    t += p["od"]
D = round(t, 4)

def remap(x):
    for p in pieces:
        if p["s0"] - 0.2 <= x <= p["s1"] + 0.2:
            return round(p["out0"] + min(max(x, p["s0"]), p["s1"]) - p["s0"], 3)
    raise ValueError(x)

out = [{"text": w["text"], "start": remap(w["s"]), "end": remap(w["e"]), "src": w["s"], "i": w["i"]} for w in words]
json.dump(out, open(os.path.join(HERE, "words_edit.json"), "w"), ensure_ascii=False, indent=0)
json.dump({"duration": D, "pieces": pieces}, open(os.path.join(HERE, "pieces.json"), "w"), indent=0)
print(f"{len(pieces)} pieces, {D:.2f}s (from {words[-1]['e']:.1f}s)")

# audio: one aselect pass (cheap); video: each piece encoded with an exact frame count, then joined
sel = "+".join(f"between(t,{p['s0']},{p['s1']-0.001:.4f})" for p in pieces)
af = (f"aselect='{sel}',asetpts=N/SR/TB,highpass=f=80,afftdn=nf=-28:tn=1,equalizer=f=250:t=q:w=1.2:g=-2.5,"
      "equalizer=f=3200:t=q:w=1.4:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2,"
      "loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vn", "-af", af, "-c:a", "pcm_s16le",
                os.path.join(PROJ, "assets", "voice.wav")], check=True)

import tempfile
from concurrent.futures import ThreadPoolExecutor
tmp = tempfile.mkdtemp(prefix="cut_", dir=HERE)
def enc(p):
    nf = round(p["od"] * FPS)
    out = os.path.join(tmp, f"p{p['i']:03d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["s0"]), "-i", SRC, "-an", "-vf", "fps=30",
                    "-frames:v", str(nf), "-c:v", "libx264", "-preset", "medium", "-threads", "2", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-g", "30", "-video_track_timescale", "15360", out], check=True)
    return out
with ThreadPoolExecutor(2) as ex:
    outs = list(ex.map(enc, pieces))
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{o}'\n" for o in outs))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                "-movflags", "+faststart", os.path.join(PROJ, "assets", "aroll.mp4")], check=True)
import shutil; shutil.rmtree(tmp)
print("wrote assets/aroll.mp4, assets/voice.wav")
